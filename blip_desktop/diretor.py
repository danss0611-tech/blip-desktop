"""Diretor de eventos (porte do diretor.cpp do aparelho).

Escolhe o que o Blip faz sozinho: categorias com intervalos próprios (micro,
atos, pensamentos), pesos, anti-repetição (fora dos últimos 6 e de grupo
diferente do último da categoria; senão, só "não repetir o último"), cota de
atos por hora, eventos raros com bilhete diário, e foco e orçamento de movimento
(`movimento.py`): com tecla ou mouse nos últimos segundos só sai micro no lugar, e o que
desloca tem teto por hora. O `vies` do contexto (a fase, `fase.py`) multiplica o peso do que
pode sair; nunca solta o que está barrado nem mexe em quando e quanto. Só decide; quem executa
é `cenas.py`. Quem chama garante que o Blip está livre.
"""
from __future__ import annotations

import random
from collections import deque
from dataclasses import dataclass, field
from enum import Enum, auto
from typing import Mapping

from .movimento import Orcamento, em_foco


class Evento(Enum):
    # micro (6–20 s)
    OLHAR_EM_VOLTA = auto()
    PISCADELA = auto()
    ANTENA_TREME = auto()
    BOCEJO = auto()
    ESPREGUICAR = auto()
    COCAR = auto()
    TIQUE = auto()
    OLHAR_ITEM = auto()         # olha o item do inventário parado perto dele (só com um perto)
    PENSAR = auto()             # olha para cima com a cara de pensando, sem balão
    SUSPIRAR = auto()
    EMBALAR = auto()            # balança a cabeça devagar, quieto (sem a nota do cantarolar)
    AJEITAR_CHAPEU = auto()     # a mão na aba e o chapéu assenta (só com chapéu na cabeça)
    LUSTRAR = auto()            # esfrega o visor com a mão e o olho brilha
    PASSEAR = auto()
    VOO_CURTO = auto()          # pulinho de hélice até outro ponto do chão
    # atos (30–120 s, contam na cota)
    ACENAR = auto()
    DANCAR = auto()
    ASSOBIAR = auto()
    CANTAROLAR = auto()
    TRAMAR = auto()
    BOLA = auto()
    CAFE = auto()
    LIVRO = auto()
    VASSOURA = auto()
    LUPA = auto()
    AVIAO = auto()
    SENTAR_JANELA = auto()
    CACAR_CURSOR = auto()
    ESPIAR_BORDA = auto()
    ESCONDER_BARRA = auto()
    PASSEIO_VOANDO = auto()
    OUTRA_TELA = auto()         # vai para o monitor do lado (só com mais de um monitor)
    SKATE = auto()              # só com um skate do inventário parado no chão
    PISTA = auto()              # a pista cai do céu na 2ª entrega do skate (fora do sorteio)
    PIPA = auto()               # só quando entregam a pipa (fora do sorteio)
    GUARDAR = auto()            # recolhe um item esquecido no chão (fora do sorteio)
    AVIAO_REDE = auto()         # joga o aviãozinho de papel para outro PC (fora do sorteio)
    BUSCAR_CHAPEU = auto()      # vai até o chapéu caído e veste de novo (fora do sorteio)
    CHAPEU_NOVO = auto()        # ganhou um chapéu: cai do céu na cabeça (fora do sorteio)
    TROCAR_CHAPEU = auto()      # troca de chapéu sozinho (raro, só com 2+ chapéus) ou no dia que virou
    # pensamento solto (150–420 s, balão sem voz)
    PENSAMENTO = auto()
    # reação ao PC (app em uso, hora, sinais): não sai do catálogo, é pedida por `ocasioes`
    OCASIAO = auto()
    # sair para se atualizar: fora do catálogo, pedida pelo comportamento
    ATUALIZAR = auto()
    # entradas da abertura do app (cenas_entrada.py): fora do catálogo, pedidas pelo `abrir`
    ENTRADA_SUBIR = auto()
    ENTRADA_ACORDAR = auto()
    ENTRADA_ESPIAR = auto()
    ENTRADA_DESCER = auto()
    ENTRADA_RAPIDA = auto()
    ENTRADA_PRIMEIRA = auto()   # o fim da primeira vez: sai da caixa e acorda
    ENTRADA_FININHO = auto()
    ENTRADA_TROPECAO = auto()
    ENTRADA_AQUECIMENTO = auto()
    ENTRADA_VARRENDO = auto()
    ENTRADA_PERICIA = auto()
    ENTRADA_LENDO = auto()
    ENTRADA_COBERTOR = auto()
    ENTRADA_NOITE = auto()
    ENTRADA_PONTO = auto()
    ENTRADA_SKATE = auto()
    ENTRADA_PIPA = auto()
    ENTRADA_BALAO = auto()
    ENTRADA_AVIAO = auto()


class Categoria(Enum):
    MICRO = auto()
    ATO = auto()
    PENSAMENTO = auto()


@dataclass(frozen=True)
class Entrada:
    ev: Evento
    cat: Categoria
    grupo: str
    peso: int
    um_em_dia: int = 0          # > 0: bilhete diário de 1 em N
    uma_por_dia: bool = False
    mov: str = "fica"           # movimento (movimento.py): fica no lugar, anda ou cruza a tela


M, A, P = Categoria.MICRO, Categoria.ATO, Categoria.PENSAMENTO
E = Evento
CATALOGO: tuple[Entrada, ...] = (
    Entrada(E.OLHAR_EM_VOLTA, M, "olhar", 30),
    Entrada(E.PISCADELA, M, "rosto", 12),
    Entrada(E.ANTENA_TREME, M, "corpo", 10),
    Entrada(E.BOCEJO, M, "rosto", 8),
    Entrada(E.ESPREGUICAR, M, "corpo", 8),
    Entrada(E.COCAR, M, "gesto", 10),
    Entrada(E.TIQUE, M, "glitch", 4),
    Entrada(E.OLHAR_ITEM, M, "olhar", 5),
    Entrada(E.PENSAR, M, "rosto", 6),
    Entrada(E.SUSPIRAR, M, "rosto", 5),
    Entrada(E.EMBALAR, M, "corpo", 5),
    Entrada(E.AJEITAR_CHAPEU, M, "cuidado", 5),
    Entrada(E.LUSTRAR, M, "cuidado", 4),
    Entrada(E.PASSEAR, M, "corpo", 12, mov="anda"),
    Entrada(E.VOO_CURTO, M, "voo", 14, mov="anda"),
    Entrada(E.ACENAR, A, "gesto", 8),
    Entrada(E.DANCAR, A, "corpo", 6),
    Entrada(E.ASSOBIAR, A, "som", 6),
    Entrada(E.CANTAROLAR, A, "som", 6),
    Entrada(E.TRAMAR, A, "travessura", 8),
    Entrada(E.BOLA, A, "adereco", 10, mov="anda"),
    Entrada(E.CAFE, A, "adereco", 8),
    Entrada(E.LIVRO, A, "adereco", 8),
    Entrada(E.VASSOURA, A, "adereco", 6),
    Entrada(E.LUPA, A, "adereco", 6),
    Entrada(E.AVIAO, A, "adereco", 6),
    Entrada(E.SENTAR_JANELA, A, "tela", 8, mov="cruza"),
    Entrada(E.CACAR_CURSOR, A, "tela", 6, mov="anda"),
    Entrada(E.ESPIAR_BORDA, A, "tela", 5, mov="cruza"),
    Entrada(E.ESCONDER_BARRA, A, "tela", 5, mov="anda"),
    Entrada(E.PASSEIO_VOANDO, A, "voo", 10, mov="cruza"),
    Entrada(E.OUTRA_TELA, A, "monitor", 15, mov="cruza"),
    Entrada(E.SKATE, A, "adereco", 6, mov="anda"),
    Entrada(E.TROCAR_CHAPEU, A, "chapeu", 3, uma_por_dia=True),
    Entrada(E.PENSAMENTO, P, "pensa", 1),
)
_ENTRADA = {e.ev: e for e in CATALOGO}

HISTORICO = 6
COTA_HORA = {"calmo": 6, "normal": 12, "agitado": 20}
RITMO_ATOS = {"calmo": 1.5, "normal": 1.0, "agitado": 0.6}
ECONOMIA_COTA = 0.5                   # na bateria (opção ligada): metade dos atos por hora
MEXENDO_S, OLHANDO_S = 15.0, 30.0    # sem tecla nem mouse: < 15 só micro; ≥ 30 tudo
INTERVALO_MICRO = {"calmo": (12.0, 40.0), "normal": (6.0, 20.0), "agitado": (5.0, 15.0)}
CLIQUE_SEGURA_S = 10.0
FOLGA_MICRO_S = 6.0                  # o micro não emenda no ato
HORA_S = 3600.0
FICHAS_MAX, FICHAS_INICIO = 2.0, 1.0  # atos espalhados pela hora (balde enche no ritmo da cota)
VIES_LIVRE_HIST = 2.0                # o que a fase puxa com ×2 ou mais escapa dos 6 últimos


def categoria(ev: Evento) -> Categoria:
    return _ENTRADA[ev].cat


def e_micro(ev: Evento | None) -> bool:
    """Micro do catálogo (o que fica fora dele, como GUARDAR ou PIPA, não é)."""
    e = _ENTRADA.get(ev)
    return e is not None and e.cat == Categoria.MICRO


def noite(hora: int) -> bool:
    return hora >= 22 or hora < 4


@dataclass(frozen=True)
class Contexto:
    agitacao: str
    pode_falar: bool
    mouse_parado_s: float
    permitidos: frozenset
    tem_janela: bool
    cursor_cacavel: bool
    dia: int
    hora: int
    economia: bool = False               # na bateria com a economia ligada: menos atos
    outra_tela: bool = False             # tem monitor do lado para onde ele pode ir
    ocioso_s: float = float("inf")       # sem tecla nem mouse no Windows (inf = não leu)
    vies: Mapping = field(default_factory=dict)   # evento ou grupo -> peso ×N (a fase, fase.py)


class Diretor:
    def __init__(self, rng: random.Random | None = None, agora: float = 0.0):
        self._rng = rng or random.Random()
        self._hist: deque[Evento] = deque(maxlen=HISTORICO)
        self._ultimo_grupo: dict[Categoria, str] = {}
        self._atos: deque[float] = deque()
        self._dia: int | None = None
        self._liberados: set[Evento] = set()
        self._usados_hoje: set[Evento] = set()
        self._fichas, self._t_fichas = FICHAS_INICIO, agora
        self.orcamento = Orcamento()            # teto de deslocamentos por hora (movimento.py)
        self._iv_ato = self._intervalo(A, "normal", 12)
        self._prox = {M: agora + self._intervalo(M, "normal", 12),
                      A: agora + self._iv_ato,
                      P: agora + self._intervalo(P, "normal", 12)}

    # ------------------------------------------------------------ regras
    def _intervalo(self, cat: Categoria, agitacao: str, hora: int) -> float:
        u = self._rng.uniform
        if cat == M:
            return u(*INTERVALO_MICRO.get(agitacao, INTERVALO_MICRO["normal"]))
        if cat == A:
            return u(30.0, 120.0) * RITMO_ATOS.get(agitacao, 1.0)
        return u(150.0, 420.0) * (0.7 if noite(hora) else 1.0)

    def _conferir_dia(self, dia: int) -> None:
        if dia == self._dia:
            return
        self._dia = dia
        self._usados_hoje.clear()
        self._liberados = {e.ev for e in CATALOGO
                           if e.um_em_dia > 0 and self._rng.randrange(e.um_em_dia) == 0}

    def _pode(self, e: Entrada, ctx: Contexto, agora: float) -> bool:
        if e.ev not in ctx.permitidos:
            return False
        if e.mov != "fica" and not self.orcamento.pode(e.mov, agora, ctx.agitacao, ctx.economia):
            return False
        if e.cat == P and not ctx.pode_falar:
            return False
        if e.um_em_dia > 0 and e.ev not in self._liberados:
            return False
        if e.uma_por_dia and e.ev in self._usados_hoje:
            return False
        if e.ev == E.SENTAR_JANELA and not ctx.tem_janela:
            return False
        if e.ev == E.CACAR_CURSOR and not ctx.cursor_cacavel:
            return False
        if e.ev == E.OUTRA_TELA and not ctx.outra_tela:
            return False
        return True

    def _escolher(self, cat: Categoria, ctx: Contexto, agora: float,
                  so_fica: bool = False) -> Evento | None:
        for tentativa in (0, 1):
            pesos: list[tuple[Evento, float]] = []
            for e in CATALOGO:
                if e.cat != cat or (so_fica and e.mov != "fica") or not self._pode(e, ctx, agora):
                    continue
                # em foco sobram poucos micros: o histórico dos 6 últimos viraria rodízio (e o
                # peso sumiria); ali vale só o grupo diferente do último. O mesmo para o que a
                # fase puxa forte (senão o viés satura em 1 a cada 7) e o bocejo da noite
                vies = ctx.vies.get(e.ev, ctx.vies.get(e.grupo, 1.0))
                livre_hist = ((e.ev == E.BOCEJO and noite(ctx.hora)) or so_fica
                              or vies >= VIES_LIVRE_HIST)
                if tentativa == 0 and ((e.ev in self._hist and not livre_hist)
                                       or e.grupo == self._ultimo_grupo.get(cat)):
                    continue
                if tentativa == 1 and self._hist and self._hist[-1] == e.ev:
                    continue
                peso = e.peso * (3 if e.ev == E.BOCEJO and noite(ctx.hora) else 1)
                peso *= vies
                pesos.append((e.ev, float(peso)))
            total = sum(p for _, p in pesos)
            if total <= 0:
                continue
            r = self._rng.random() * total
            for ev, p in pesos:
                if r < p:
                    return ev
                r -= p
            return pesos[-1][0]
        return None

    def _registrar(self, ev: Evento, agora: float) -> None:
        e = _ENTRADA[ev]
        self._hist.append(ev)
        self._ultimo_grupo[e.cat] = e.grupo
        if e.uma_por_dia or e.um_em_dia > 0:
            self._usados_hoje.add(ev)
        self.orcamento.gastar(e.mov, agora)
        if e.cat == A:
            self._atos.append(agora)

    def atos_na_hora(self, agora: float) -> int:
        while self._atos and agora - self._atos[0] >= HORA_S:
            self._atos.popleft()
        return len(self._atos)

    # ------------------------------------------------------------ uso
    def tick(self, agora: float, ctx: Contexto) -> Evento | None:
        """Chame com o Blip livre. Devolve o evento a fazer agora (ou None)."""
        self._conferir_dia(ctx.dia)
        livre = min(ctx.mouse_parado_s, ctx.ocioso_s)      # sem tecla nem mouse
        foco = em_foco(livre)
        if not foco and livre >= MEXENDO_S and agora >= self._prox[P]:
            self._prox[P] = agora + self._intervalo(P, ctx.agitacao, ctx.hora)
            ev = self._escolher(P, ctx, agora)
            if ev is not None:
                self._registrar(ev, agora)
                return ev
        meia_atencao = livre < OLHANDO_S
        cota = COTA_HORA.get(ctx.agitacao, 12)
        if ctx.economia:
            cota = max(1, round(cota * ECONOMIA_COTA))
        ritmo = cota / HORA_S * (0.5 if meia_atencao and livre >= MEXENDO_S else 1.0)
        self._fichas = min(FICHAS_MAX, self._fichas + max(0.0, agora - self._t_fichas) * ritmo)
        self._t_fichas = agora
        if (not foco and livre >= MEXENDO_S
                and agora >= self._prox[A] + (self._iv_ato if meia_atencao else 0.0)):
            self._iv_ato = self._intervalo(A, ctx.agitacao, ctx.hora)
            self._prox[A] = agora + self._iv_ato
            if self._fichas >= 1.0 and self.atos_na_hora(agora) < cota:
                ev = self._escolher(A, ctx, agora)
                if ev is not None:
                    self._registrar(ev, agora)
                    self._fichas -= 1.0
                    self._prox[M] = max(self._prox[M], agora + FOLGA_MICRO_S)
                    return ev
        if agora >= self._prox[M]:
            self._prox[M] = agora + self._intervalo(M, ctx.agitacao, ctx.hora)
            ev = self._escolher(M, ctx, agora, so_fica=foco)
            if ev is not None:
                self._registrar(ev, agora)
                return ev
        return None

    def clique(self, agora: float) -> None:
        """Clicaram nele: o próximo ato (e pensamento) espera pelo menos 10 s."""
        minimo = agora + CLIQUE_SEGURA_S
        self._prox[A] = max(self._prox[A], minimo)
        self._prox[P] = max(self._prox[P], minimo)
