"""Os objetos: os soltos na tela (o registro, o arrasto do mouse, o que ficou esquecido no
chão, o que do inventário está fora dele) e o da mão dele.

Python puro (sem Qt). O `Comportamento` guarda um `Objetos` e anda pelo registro dele no
passo dos adereços (física, falas, correio, susto e sumiço ficam lá). O que vem de fora
(área, lado, linha da pipa, posição dele, ocioso) chega por parâmetro.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Callable

from . import chapeus as _chapeus
from . import correio
from .aderecos import BombaTinta, CaixaPapelao, Carta, Chapeu


@dataclass
class Solto:
    obj: object                              # um _Pegavel (aderecos)
    alfa: float = 1.0
    sumindo: bool = False
    do_menu: bool = False                    # veio do inventário: o dono pega, arrasta e guarda
    passou: bool = False                     # skate cruzando o Blip: já levou o susto desta passagem
    parado_s: float = 0.0                    # há quanto tempo está esquecido no chão
    ja_andou: bool = False                   # skate: já deu a volta antes de ser guardado
    fica: bool = False                       # não é do inventário, mas o dono arrasta (a pista)
    sem_carta_ate: float = 0.0               # acabou de sair de uma carta: não volta para dentro já
    do_chapeu: bool = False                  # o chapéu que estava na cabeça dele: vai buscar logo
    lancado: bool = False                    # a pessoa jogou e ele ainda não parou nem acertou o Blip
    sem_bateu_ate: float = 0.0               # bateu nele: o "livro_bateu" do mesmo impacto não vale


ADERECO_S = 0.2             # o da mão aparece (e some encolhendo) nesse tempo


def _volta(x: float) -> float:
    """Sai de 0, passa um pouco de 1 e volta (pop de mola)."""
    c = 1.70158
    x -= 1.0
    return 1 + (c + 1) * x ** 3 + c * x ** 2


_SO_NO_CHAO = ("solto", "inclina", "deitado")    # do desenho solto: na mão não valem


def nome_menu(obj) -> str:
    """Nome do objeto no inventário (o chapéu é "chapeu:<id>")."""
    return _chapeus.menu_de(obj.modelo) if isinstance(obj, Chapeu) else obj.nome


@dataclass
class NaMao:
    nome: str
    qual: str                                # "esq" | "dir" | "ambas"
    desloc: tuple[float, float]
    estado: dict
    f: float = 0.0                           # 0..1: aparecendo / sumindo
    sumindo: bool = False
    obj: object | None = None                # o item da pessoa (pegar_do_chao); None: o do bolso


@dataclass
class Arrasto:
    ident: int
    x0: float
    y0: float
    arrastando: bool


class Objetos:
    def __init__(self) -> None:
        self.soltos: dict[int, Solto] = {}
        self.ultimo_id = 0
        self.arrasto: Arrasto | None = None          # o solto na mão do mouse (ou só apertado)
        self.reservados: set[str] = set()            # itens do menu fora da tela, mas em uso (skate nos pés)
        self.mao: NaMao | None = None                # o adereço na mão dele

    # ------------------------------------------------------------ mão
    def segurar(self, nome: str, qual: str = "dir", desloc=(0.0, 0.0), ja: bool = False,
                **estado) -> dict:
        """Põe um adereço na mão (aparece com um pop). Devolve o estado dele,
        que a cena pode mexer (página, vapor...)."""
        est = {"t": 0.0, **estado}
        self.mao = NaMao(nome, qual, (float(desloc[0]), float(desloc[1])), est, 1.0 if ja else 0.0)
        est["escala"] = 1.0 if ja else 0.0
        return est

    def pegar_do_chao(self, ident: int, qual: str = "dir") -> dict | None:
        """O item da pessoa sai da tela e vai para a mão dele, a mesma instância (o livro
        continua aberto, o papel com o texto). Os avisos pendentes dele não valem mais; o nome
        fica reservado (o inventário não dá outro). Devolve o estado da mão, ou None se não dá
        (não é do inventário, está sumindo ou na mão do mouse)."""
        s = self.soltos.get(ident)
        if s is None or s.sumindo or not s.do_menu or s.obj.pego:
            return None
        self.tirar(ident)
        o = s.obj
        o.avisos()
        self.reservados.add(nome_menu(o))
        desenho = {k: v for k, v in o.estado_desenho().items() if k not in _SO_NO_CHAO}
        est = self.segurar(o.nome, qual, **{"angulo": o.angulo, **desenho})
        self.mao.obj = o
        return est

    def real_na_mao(self):
        """O item da pessoa que está na mão dele (None: mão vazia ou o do bolso)."""
        return None if self.mao is None else self.mao.obj

    def largar_no_chao(self, x: float, y: float) -> int | None:
        """O item da pessoa na mão volta à tela em (x, y), solto do inventário (cai e assenta
        sozinho). Devolve o id novo, ou None se a mão não tem item da pessoa."""
        o = self.real_na_mao()
        if o is None:
            return None
        self.mao = None
        self.reservados.discard(nome_menu(o))
        o.pego = False
        o.x, o.y = float(x), float(y)
        o.vx = o.vy = 0.0
        ident = self.soltar(o)
        self.soltos[ident].do_menu = True
        return ident

    def guardar(self) -> None:
        """O adereço da mão some encolhendo."""
        if self.mao is not None:
            self.mao.sumindo = True

    def largar(self) -> None:
        """Tira da mão na hora (jogou, chutou)."""
        self.mao = None

    def passo_mao(self, dt: float) -> None:
        """O da mão aparece com um pop e some encolhendo."""
        m = self.mao
        if m is None:
            return
        m.estado["t"] = m.estado.get("t", 0.0) + dt
        if m.sumindo:
            m.f -= dt / ADERECO_S
            if m.f <= 0:
                self.mao = None
                if m.obj is not None:                # o da pessoa encolheu: voltou ao inventário
                    self.reservados.discard(nome_menu(m.obj))
            else:
                m.estado["escala"] = m.f * m.f
        else:
            m.f = min(1.0, m.f + dt / ADERECO_S)
            m.estado["escala"] = _volta(m.f)

    # ------------------------------------------------------------ registro
    def soltar(self, obj) -> int:
        self.ultimo_id += 1
        self.soltos[self.ultimo_id] = Solto(obj)
        return self.ultimo_id

    def solto(self, ident: int):
        s = self.soltos.get(ident)
        return None if s is None else s.obj

    def recolher(self, ident: int) -> None:
        self.soltos.pop(ident, None)

    def sumir(self, ident: int) -> None:
        s = self.soltos.get(ident)
        if s is not None:
            s.sumindo = True

    def tirar(self, ident: int) -> Solto | None:
        """Tira o solto do registro; se era o do arrasto, o arrasto acaba junto."""
        s = self.soltos.pop(ident, None)
        self.soltar_arrasto(ident)
        return s

    def soltar_arrasto(self, ident: int) -> None:
        """O arrasto acaba se era deste solto."""
        if self.arrasto is not None and self.arrasto.ident == ident:
            self.arrasto = None

    # ------------------------------------------------------------ inventário
    def nomes_fora(self) -> set[str]:
        """Objetos do inventário fora dele: na tela, reservados (em uso fora da tela) e dentro
        de uma carta ou caixa na tela. O chapéu na cabeça dele o `Comportamento` junta."""
        fora = {nome_menu(s.obj) for s in self.soltos.values() if s.do_menu and not s.sumindo}
        fora |= self.reservados
        for s in self.soltos.values():
            if isinstance(s.obj, (Carta, CaixaPapelao)) and not s.sumindo:
                fora |= correio.menus_dentro(s.obj.conteudo)
        return fora

    def perto(self, nome: str | None, x: float, alcance: float) -> int | None:
        """O item do inventário `nome` (None: qualquer um) mais perto de `x`, parado (no chão),
        sem estar na mão do mouse nem sumindo, a até `alcance`."""
        cands = [(abs(s.obj.x - x), i) for i, s in self.soltos.items()
                 if s.do_menu and not s.sumindo and nome in (None, s.obj.nome) and s.obj.em_repouso
                 and abs(s.obj.x - x) <= alcance]
        return min(cands)[1] if cands else None

    # ------------------------------------------------------------ esquecidos
    @staticmethod
    def esquecido(ident: int, s: Solto, chao: float, preso: Callable[[int], bool]) -> bool:
        """Conta para o recolhimento: do inventário, parado no chão (abaixo de `chao`), sem
        ninguém usando (`preso`: linha da pipa, pipa dele) e sem nada que a pessoa fez
        (guardar recria o item vazio)."""
        o = s.obj
        return (s.do_menu and not s.sumindo and not o.pego and o.em_repouso and not o.guarda_algo
                and not isinstance(o, BombaTinta) and not preso(ident) and o.y >= chao)

    def contar_esquecidos(self, dt: float, chao: float, preso: Callable[[int], bool]) -> None:
        for ident, s in self.soltos.items():
            s.parado_s = s.parado_s + dt if self.esquecido(ident, s, chao, preso) else 0.0

    def item_esquecido(self, minimo_s: float, x: float, perto: float, ausente: bool) -> int | None:
        """O item há mais tempo esquecido, se já passou de `minimo_s`. O que está a até `perto`
        de `x` só conta com a pessoa `ausente`."""
        cands = [(s.parado_s, i) for i, s in self.soltos.items()
                 if s.parado_s >= minimo_s and (ausente or abs(s.obj.x - x) > perto)]
        return max(cands)[1] if cands else None

    def ainda_esquecido(self, ident: int) -> bool:
        s = self.soltos.get(ident)
        return s is not None and s.parado_s > 0.0

    def zerar_esquecido(self, ident: int) -> None:
        s = self.soltos.get(ident)
        if s is not None:
            s.parado_s = 0.0
