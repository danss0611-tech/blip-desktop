"""Entradas: como ele chega a cada abertura do app (plano `2026-12-13-entradas-e-primeira-vez`).

Num PC de escritório o Blip abre todo dia com o Windows: a mesma cena toda vez cansa. Aqui
mora só o **sorteio** de qual entrada sai (as cenas ficam em `cenas_entrada.py`), com o
histórico que vai no `config.json` (campo `entradas`). As regras ("Como não ficar chato"):

1. Nunca a mesma entrada duas aberturas seguidas (normais incluídas: são 4 variações).
2. A normal é a base (uns 60–70%): curta e discreta, para a especial ser notícia.
3. Sem padrão previsível: a chance de especial sobe a cada normal seguida e volta à base
   depois de uma especial.
4. Especial não volta cedo: fora das 3 últimas e do intervalo mínimo em dias dela; a que
   ainda não saiu pesa mais, e quanto mais tempo sem sair, mais pesa.
5. Combina com o momento: período do dia, agitação, monitores e itens que a pessoa já tem.
6. Cabe no dia: no máximo 2 especiais por dia; reabriu em menos de 30 min, entrada rápida.
7. Quieto (tela cheia, reunião, "Não incomodar", Sossegar, silenciado): só aparece, e isso
   não entra no histórico.

O sorteio é próprio, semeado do estado do rng compartilhado sem gastá-lo (como `fase.py` e
`piscada.py`): diretor, cenas e falas seguem a mesma sequência de números.

Python puro.
"""
from __future__ import annotations

import math
import random
from dataclasses import dataclass, field

AGITACOES = frozenset(("calmo", "normal", "agitado"))
PERIODOS = ("manha", "tarde", "noite", "madrugada")


@dataclass(frozen=True)
class Entrada:
    id: str
    tipo: str                                   # "normal" | "especial" | "ocasiao"
    periodos: frozenset = frozenset()           # {"manha", "tarde", "noite", "madrugada"}; vazio = qualquer
    agitacoes: frozenset = AGITACOES            # em quais agitações pode sair
    peso: float = 1.0
    intervalo_dias: int = 0                     # mínimo entre duas vezes (especiais)
    precisa: frozenset = frozenset()            # {"2_monitores", "item:skate", ...}
    nao_depois: frozenset = frozenset()         # não sai logo depois destas (além dela mesma)


@dataclass
class Contexto:
    agora: float                                # relógio de parede (s): sobrevive a fechar o app
    hora: int
    dia: int                                    # ordinal da data
    agitacao: str = "normal"
    quieto: bool = False                        # tela cheia, reunião, Não incomodar, Sossegar, silenciado
    monitores: int = 1
    liberados: frozenset = field(default_factory=frozenset)   # itens que a pessoa já tem
    versao_nova: bool = False                   # voltou de uma atualização
    dias_fora: int = 0                          # dias sem abrir (Task 13)
    aniversario: bool = False                   # aniversário da primeira vez (Task 13)


# A tabela cresce a cada cena pronta (as especiais entram na Task em que a cena delas fica).
NORMAIS = (
    Entrada("subir", "normal"),                 # sobe pela borda de baixo
    Entrada("acordar", "normal", nao_depois=frozenset({"primeira_vez"})),   # já está no lugar, dormindo
    Entrada("espiar", "normal"),                # espia da borda lateral e entra
    Entrada("descer", "normal"),                # desce de hélice do alto
)
ESPECIAIS = (
    Entrada("fininho", "especial", peso=1.2, intervalo_dias=3),          # na ponta dos pés: a do "calmo"
    Entrada("tropecao", "especial", agitacoes=frozenset({"normal", "agitado"}), intervalo_dias=4),
    Entrada("aquecimento", "especial", periodos=frozenset({"manha"}), intervalo_dias=4),
    Entrada("varrendo", "especial", peso=1.2, intervalo_dias=3),
    Entrada("pericia", "especial", periodos=frozenset({"tarde"}), intervalo_dias=4),
    Entrada("lendo", "especial", intervalo_dias=4, precisa=frozenset({"item:livro"})),
    Entrada("cobertor", "especial", periodos=frozenset({"manha"}), peso=1.4, intervalo_dias=3),
    Entrada("noite", "especial", periodos=frozenset({"noite", "madrugada"}), intervalo_dias=4),
    Entrada("ponto", "especial", periodos=frozenset({"manha"}), peso=1.2, intervalo_dias=3),
    Entrada("skate", "especial", periodos=frozenset({"manha"}), agitacoes=frozenset({"normal", "agitado"}),
            intervalo_dias=5, precisa=frozenset({"item:skate"})),
    Entrada("pipa", "especial", periodos=frozenset({"manha", "tarde"}),
            agitacoes=frozenset({"normal", "agitado"}), peso=0.8, intervalo_dias=5,
            precisa=frozenset({"item:pipa"})),
    Entrada("balao", "especial", peso=0.8, intervalo_dias=5, precisa=frozenset({"item:balao"})),
    Entrada("aviao", "especial", agitacoes=frozenset({"normal", "agitado"}), intervalo_dias=6),
)
OCASIOES = (
    Entrada("caixa_versao", "ocasiao"),         # voltou de uma atualização (a fala `atualizou`)
    Entrada("caixa_correio", "ocasiao"),        # 14+ dias sem abrir: chega pelo correio
    Entrada("caixa_aniversario", "ocasiao"),    # 1 ano (e cada ano) da primeira vez
)
CORREIO_DIAS = 14
TABELA: tuple[Entrada, ...] = NORMAIS + ESPECIAIS + OCASIOES
# fora da tabela (não são sorteadas): o tipo de cada uma para o histórico
TIPOS_FORA = {"aparecer": "quieto", "rapida": "normal", "primeira_vez": "primeira"}

CHANCE_BASE = {"calmo": 0.20, "normal": 0.33, "agitado": 0.45}
CHANCE_POR_NORMAL = 0.12                        # a cada normal seguida desde a última especial
CHANCE_TETO = 0.80
NAO_VISTA = 3.0                                 # peso ×3 da especial que ainda não saiu
DIAS_PESO = 7.0                                 # ×(1 + dias desde a última vez / 7), até ×2
FORA_ULTIMAS = 3                                # fora das 3 últimas especiais
ESPECIAIS_DIA = 2
RAPIDA_S = 30 * 60                              # reabriu antes disso: entrada rápida
HIST_MAX = 8
_MISTURA = 0x1B873593                           # separa a semente desta da da fase e da piscada


def periodo(hora: int) -> str:
    """manhã 5–12h, tarde 12–18h, noite 18–23h, madrugada 23–5h."""
    h = hora % 24
    if 5 <= h < 12:
        return "manha"
    if 12 <= h < 18:
        return "tarde"
    if 18 <= h < 23:
        return "noite"
    return "madrugada"


def liberados() -> frozenset:
    """Os itens que a pessoa já tem (para as entradas com item). Gancho com a progressão
    (plano de continuidade, Task 4): até ela existir, todos os itens do inventário."""
    from .aderecos import FABRICAS
    return frozenset(FABRICAS)


def dias_fora(ultimo_dia: int, hoje: int) -> int:
    """Dias desde a última abertura (`ultimo_dia` da `Memoria`, lido antes de contar hoje);
    0 se nunca abriu."""
    return max(0, hoje - ultimo_dia) if ultimo_dia > 0 else 0


def e_aniversario(dia_instalado: int, hoje: int) -> bool:
    """Hoje faz 1 ano (ou mais, ano cheio) da primeira vez. Instalado num 29 de fevereiro,
    o aniversário dos anos sem 29 é no 28. Sem a data (0), nunca."""
    if dia_instalado <= 0 or hoje <= dia_instalado:
        return False
    from datetime import date
    d0, d = date.fromordinal(dia_instalado), date.fromordinal(hoje)
    if d.year <= d0.year:
        return False
    if (d0.month, d0.day) == (2, 29):
        bissexto = d.year % 4 == 0 and (d.year % 100 != 0 or d.year % 400 == 0)
        return (d.month, d.day) == ((2, 29) if bissexto else (2, 28))
    return (d.month, d.day) == (d0.month, d0.day)


def dia_instalado_aproximado(hoje: int, dias: int) -> int:
    """Para quem já usava antes de gravar o dia da primeira vez: com `dias` de convivência (a
    `Memoria` conta um por dia aberto), a primeira vez foi no máximo `dias - 1` dias atrás.
    Sem nenhum dia contado, sem data (0)."""
    return hoje - (dias - 1) if dias > 0 else 0


def _inteiro(v) -> bool:
    return isinstance(v, int) and not isinstance(v, bool)


def normalizar(d) -> dict:
    """O que vem do config.json, conferido campo a campo: o que não presta vira o padrão."""
    d = d if isinstance(d, dict) else {}
    hist = []
    h = d.get("hist")
    if isinstance(h, list):
        for x in h:
            if (isinstance(x, list) and len(x) == 2 and isinstance(x[0], str) and 0 < len(x[0]) <= 40
                    and _inteiro(x[1])):
                hist.append([x[0], x[1]])
    ultima = d.get("ultima")
    if not (isinstance(ultima, (int, float)) and not isinstance(ultima, bool)
            and math.isfinite(ultima) and ultima >= 0):
        ultima = 0.0
    vistas = d.get("vistas")
    vistas = ({k: v for k, v in vistas.items() if isinstance(k, str) and 0 < len(k) <= 40 and _inteiro(v)}
              if isinstance(vistas, dict) else {})
    hoje = d.get("hoje")
    if not (isinstance(hoje, list) and len(hoje) == 2 and all(_inteiro(v) for v in hoje)):
        hoje = [0, 0]
    esp = d.get("especiais")
    esp = [x for x in esp if isinstance(x, str) and 0 < len(x) <= 40] if isinstance(esp, list) else []
    return {"hist": hist[-HIST_MAX:], "ultima": float(ultima), "vistas": dict(vistas),
            "hoje": [hoje[0], hoje[1]], "especiais": esp[-FORA_ULTIMAS:]}


class Entradas:
    def __init__(self, rng: random.Random, dados=None, tabela: tuple[Entrada, ...] = TABELA):
        self._rng = random.Random(hash(rng.getstate()[1]) ^ _MISTURA)
        self._tabela = tuple(tabela)
        self._por_id = {e.id: e for e in self._tabela}
        self._d = normalizar(dados)

    # ------------------------------------------------------------ consultas
    def dados(self) -> dict:
        """Para salvar no config (uma cópia)."""
        return normalizar(self._d)

    def tipo(self, ident: str) -> str | None:
        e = self._por_id.get(ident)
        return e.tipo if e is not None else TIPOS_FORA.get(ident)

    @property
    def ultima(self) -> str | None:
        """A entrada da abertura anterior (None: nenhuma ainda)."""
        return self._d["hist"][-1][0] if self._d["hist"] else None

    # ------------------------------------------------------------ escolher
    def escolher(self, ctx: Contexto) -> str:
        """O id da entrada desta abertura; grava no histórico (menos o quieto)."""
        if ctx.quieto:
            return "aparecer"
        ident = self._decidir(ctx)
        self.registrar(ident, ctx)
        return ident

    def registrar(self, ident: str, ctx: Contexto) -> None:
        """Grava uma abertura (também a da primeira vez, que não passa pelo sorteio)."""
        d = self._d
        d["hist"] = (d["hist"] + [[ident, ctx.dia]])[-HIST_MAX:]
        d["ultima"] = float(ctx.agora)
        if self.tipo(ident) == "especial":
            d["vistas"][ident] = ctx.dia
            d["especiais"] = (d["especiais"] + [ident])[-FORA_ULTIMAS:]
            n = d["hoje"][1] if d["hoje"][0] == ctx.dia else 0
            d["hoje"] = [ctx.dia, n + 1]

    def _pode_depois(self, e: Entrada) -> bool:
        ant = self.ultima
        return ant is None or (ant != e.id and ant not in e.nao_depois)

    def _decidir(self, ctx: Contexto) -> str:
        ant = self.ultima
        # ocasião vence especial e normal, mas também não repete (se a última foi caixa, espera)
        if not (ant or "").startswith("caixa"):
            for e in self._tabela:
                if e.tipo == "ocasiao" and self._ocasiao(e.id, ctx) and self._pode_depois(e):
                    return e.id
        # reabriu há pouco (reinício, atualização, travou): rápida, sem cena; duas rápidas
        # seguidas não (a segunda vira outra normal), e especial não sai
        ultima = self._d["ultima"]
        reabriu = ultima > 0 and 0 <= ctx.agora - ultima < RAPIDA_S
        if reabriu and ant != "rapida":
            return "rapida"
        if not reabriu and self._especiais_hoje(ctx.dia) < ESPECIAIS_DIA:
            cand = self._candidatas(ctx)
            if cand and self._rng.random() < self._chance(ctx.agitacao):
                ids, pesos = zip(*cand)
                return self._rng.choices(ids, pesos)[0]
        normais = [e.id for e in self._tabela if e.tipo == "normal" and self._cabe(e, ctx)
                   and self._pode_depois(e)]
        if not normais:                                   # tabela sem normal: nunca na de verdade
            return "rapida" if ant != "rapida" else "aparecer"
        return self._rng.choice(normais)

    def _ocasiao(self, ident: str, ctx: Contexto) -> bool:
        if ident == "caixa_versao":
            return ctx.versao_nova
        if ident == "caixa_correio":
            return ctx.dias_fora >= CORREIO_DIAS
        if ident == "caixa_aniversario":                  # uma vez no dia
            return ctx.aniversario and [ident, ctx.dia] not in self._d["hist"]
        return False

    def _especiais_hoje(self, dia: int) -> int:
        h = self._d["hoje"]
        return h[1] if h[0] == dia else 0

    def _normais_seguidas(self) -> int:
        n = 0
        for ident, _ in reversed(self._d["hist"]):
            if self.tipo(ident) != "normal":
                break
            n += 1
        return n

    def _chance(self, agitacao: str) -> float:
        base = CHANCE_BASE.get(agitacao, CHANCE_BASE["normal"])
        return min(CHANCE_TETO, base + CHANCE_POR_NORMAL * self._normais_seguidas())

    def _cabe(self, e: Entrada, ctx: Contexto) -> bool:
        """Combina com o momento: período, agitação, monitores e itens."""
        if e.periodos and periodo(ctx.hora) not in e.periodos:
            return False
        if ctx.agitacao not in e.agitacoes:
            return False
        for p in e.precisa:
            if p == "2_monitores":
                if ctx.monitores < 2:
                    return False
            elif p.startswith("item:"):
                if p[5:] not in ctx.liberados:
                    return False
            else:
                return False                               # pedido que ninguém sabe atender
        return True

    def _candidatas(self, ctx: Contexto) -> list[tuple[str, float]]:
        recentes = self._d["especiais"]
        vistas = self._d["vistas"]
        saida = []
        for e in self._tabela:
            if e.tipo != "especial" or e.id in recentes or not self._cabe(e, ctx) or not self._pode_depois(e):
                continue
            ultimo = vistas.get(e.id)
            if ultimo is None:
                peso = e.peso * NAO_VISTA * 2.0
            else:
                dias = ctx.dia - ultimo
                if dias < e.intervalo_dias:
                    continue
                peso = e.peso * min(2.0, 1.0 + max(0, dias) / DIAS_PESO)
            saida.append((e.id, peso))
        return saida
