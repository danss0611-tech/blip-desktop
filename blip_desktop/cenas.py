"""Cenas: o que o Blip faz em cada evento do diretor.

Cada cena é uma função geradora que recebe o ator (o Comportamento) e rende
esperas (`segundos`, `ate_chegar`, `ate_parar_de_falar`, `ate_pousar`). A
Diretora roda uma cena por vez, quadro a quadro; cancelar fecha o gerador
(os `finally` das cenas limpam o que deixaram) e avisa o ator.
"""
from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Callable, Generator, Protocol

from .aderecos import BOLA_R, GRAVIDADE, PISTA_CAIXA, PISTA_MEIO, PISTA_TOPO, Aviao, Bola
from .mundo import MARGEM
from .animacao import TOQUE_ANTECIPA_S, Gesto
from .diretor import Evento
from .usos import BOLA_ALCANCE_L, LIVRO_ALCANCE_L
from .rosto import CAB_Y, CENTRO_X, Efeito, Humor


class Ator(Protocol):
    ocasiao: object          # a Ocasiao em curso (só na cena OCASIAO)
    animador: object
    mundo: object
    cursor: tuple[float, float] | None
    area: tuple[float, float, float, float]
    lado: float
    rng: object

    @property
    def falando(self) -> bool: ...
    def dizer(self, gatilho: str) -> bool: ...
    def expressao(self, nome: str, ms: int = 0) -> bool: ...
    def reagir(self, humor: Humor, segundos: float) -> None: ...
    def direcao_cursor(self) -> tuple[float, float] | None: ...
    def fim_de_cena(self, motivo: str) -> None: ...


@dataclass
class Espera:
    tipo: str                 # "segundos" | "chegar" | "falar" | "pousar"
    s: float = 0.0
    limite: float = 12.0      # nenhuma espera dura para sempre


def segundos(s: float) -> Espera:
    return Espera("segundos", s, s + 1.0)


def ate_chegar(limite: float = 12.0) -> Espera:
    return Espera("chegar", limite=limite)


def ate_parar_de_falar(limite: float = 12.0) -> Espera:
    return Espera("falar", limite=limite)


def ate_voar(limite: float = 10.0) -> Espera:
    return Espera("voo", limite=limite)


def ate_pousar(limite: float = 8.0) -> Espera:
    return Espera("pousar", limite=limite)


def quadro() -> Espera:
    """Espera um quadro só (para animar algo a cada quadro)."""
    return Espera("segundos", 0.0, 1.0)


Cena = Callable[[Ator], Generator[Espera, None, None]]
CENAS: dict[Evento, Cena] = {}
# clicar no meio delas é "pego no flagra"
TRAVESSURAS = frozenset({Evento.TRAMAR, Evento.CACAR_CURSOR, Evento.VASSOURA})
# precisam do chão (a bola rola, a vassoura varre, o avião pousa nele)
SO_NO_CHAO = frozenset({Evento.BOLA, Evento.VASSOURA, Evento.AVIAO, Evento.SKATE, Evento.PIPA,
                        Evento.GUARDAR, Evento.PISTA, Evento.BUSCAR_CHAPEU, Evento.CHAPEU_NOVO})


def cena(ev: Evento):
    def registrar(f: Cena) -> Cena:
        CENAS[ev] = f
        return f
    return registrar


class Diretora:
    """Roda uma cena por vez."""

    def __init__(self):
        self.ativa: Evento | None = None
        self._gen: Generator[Espera, None, None] | None = None
        self._espera: Espera | None = None
        self._ator: Ator | None = None

    def iniciar(self, evento: Evento, ator: Ator) -> bool:
        f = CENAS.get(evento)
        if f is None or self.ativa is not None:
            return False
        self.ativa, self._ator, self._espera = evento, ator, None
        self._gen = f(ator)
        self._avancar()
        return True

    def passo(self, dt: float) -> bool:
        if self._gen is None:
            return False
        e, ator = self._espera, self._ator
        if e is not None:
            e.limite -= dt
            if e.limite > 0:
                if e.tipo == "segundos":
                    e.s -= dt
                    esperando = e.s > 0
                elif e.tipo == "chegar":
                    esperando = not ator.mundo.chegou
                elif e.tipo == "falar":
                    esperando = ator.falando
                elif e.tipo == "voo":
                    esperando = ator.mundo.voando
                else:
                    esperando = ator.mundo.no_ar
                if esperando:
                    return True
        return self._avancar()

    def _avancar(self) -> bool:
        try:
            self._espera = next(self._gen)
        except StopIteration:
            self._fim("fim")
            return False
        except Exception:
            self._fim("erro")
            raise
        return True

    def cancelar(self, motivo: str) -> None:
        if self._gen is None:
            return
        gen, self._gen = self._gen, None
        gen.close()
        self._fim(motivo)

    def _fim(self, motivo: str) -> None:
        ator = self._ator
        self.ativa, self._gen, self._espera, self._ator = None, None, None, None
        if ator is not None:
            ator.fim_de_cena(motivo)


# ------------------------------------------------------------------ micro
@cena(Evento.OLHAR_EM_VOLTA)
def _olhar_em_volta(ator):
    lado = ator.rng.choice((-1.0, 1.0))
    ator.animador.olhar_para(lado, -0.3, 1.3)
    yield segundos(1.3)
    ator.animador.olhar_para(-lado * 0.8, -0.15, 1.0)
    yield segundos(1.0)


@cena(Evento.OLHAR_ITEM)
def _olhar_item(ator):
    """Olha o item parado perto dele, sem andar, sem fala e sem mexer nele. O livro aberto ele
    espia de canto: olha, disfarça e olha de novo."""
    ident = ator.item_perto()
    o = None if ident is None else ator.solto(ident)
    if o is None:
        return
    if o.nome == "livro" and o.aberto:
        ator.olhar_ponto(o.x, o.y, 0.8)
        yield segundos(0.8)
        ator.animador.olhar_para(0.0, -0.1, 0.6)
        yield segundos(0.6)
        ator.olhar_ponto(o.x, o.y, 0.5)
        yield segundos(0.5)
    else:
        ator.olhar_ponto(o.x, o.y, 1.4)
        yield segundos(1.4)


@cena(Evento.PISCADELA)
def _piscadela(ator):
    ator.reagir(Humor.PISCADELA, 0.8)
    yield segundos(0.9)


@cena(Evento.ANTENA_TREME)
def _antena_treme(ator):
    ator.animador.efeito(Efeito.TREMOR, 0.3)
    yield segundos(0.4)


@cena(Evento.BOCEJO)
def _bocejo(ator):
    ator.animador.efeito(Efeito.BOCEJO)
    yield segundos(1.7)


@cena(Evento.ESPREGUICAR)
def _espreguicar(ator):
    ator.animador.efeito(Efeito.ESTICAR)
    yield segundos(0.6)


@cena(Evento.COCAR)
def _cocar(ator):
    ator.expressao("cocando", 1400)
    yield segundos(1.5)


@cena(Evento.TIQUE)
def _tique(ator):
    ator.animador.efeito(Efeito.TREMOR, 0.12)
    yield segundos(0.2)


# micros mudos (vida no lugar): valem em foco, sem andar, sem fala e sem balão
@cena(Evento.PENSAR)
def _pensar(ator):
    lado = ator.rng.choice((-1.0, 1.0))
    ator.reagir(Humor.PENSANDO, 2.4)
    ator.animador.olhar_para(0.45 * lado, -0.9, 2.2)
    yield segundos(2.5)


@cena(Evento.SUSPIRAR)
def _suspirar(ator):
    ator.animador.efeito(Efeito.SUSPIRO)
    yield segundos(1.1)


@cena(Evento.EMBALAR)
def _embalar(ator):
    ator.animador.efeito(Efeito.EMBALO)
    yield segundos(3.3)


AJEITA_MAO = (CENTRO_X + 9.0, CAB_Y - 0.3)       # a mão direita na aba do chapéu (u do quadro)


@cena(Evento.AJEITAR_CHAPEU)
def _ajeitar_chapeu(ator):
    """A mão sobe até a aba, o chapéu dá uma ajeitada e assenta (a mola dele)."""
    lado = ator.rng.choice((-1.0, 1.0))
    ator.animador.olhar_para(0.35, -0.85, 1.4)
    ator.animador.maos_cena(None, AJEITA_MAO)
    yield segundos(0.45)
    ator.chapeu.ajeitar(lado)
    yield segundos(0.55)
    ator.animador.maos_cena(None, None)
    yield segundos(0.4)


LUSTRA_S = 1.3
LUSTRA_CENTRO = (CENTRO_X + 3.2, CAB_Y + 8.0)      # o lado direito do visor
LUSTRA_RAIO = (1.4, 0.9)
LUSTRA_HZ = 2.2


@cena(Evento.LUSTRAR)
def _lustrar(ator):
    """Esfrega o visor com a mão em roda, de olho meio fechado, e o olho brilha no fim."""
    a = ator.animador
    t0 = ator.agora
    while ator.agora - t0 < LUSTRA_S:
        ang = (ator.agora - t0) * LUSTRA_HZ * 2 * math.pi
        a.maos_cena(None, (LUSTRA_CENTRO[0] + LUSTRA_RAIO[0] * math.cos(ang),
                           LUSTRA_CENTRO[1] + LUSTRA_RAIO[1] * math.sin(ang)))
        a.olhar_para(-0.2, 0.1, 0.3)
        yield quadro()
    a.maos_cena(None, None)
    ator.reagir(Humor.BRILHO, 0.9)
    yield segundos(1.0)


@cena(Evento.PASSEAR)
def _passear(ator):
    m, lado = ator.mundo, ator.lado
    x0, larg = ator.area[0], ator.area[2]
    dist = ator.rng.uniform(1.5, 4.0) * lado
    lo, hi = x0 + lado, x0 + larg - lado
    if m.x - dist < lo:
        sentido = 1.0
    elif m.x + dist > hi:
        sentido = -1.0
    else:
        sentido = ator.rng.choice((-1.0, 1.0))
    alvo = max(lo, min(hi, m.x + sentido * dist))
    try:
        ator.animador.olhar_para(sentido, -0.1, 2.0)
        m.andar_para(alvo)
        yield ate_chegar()
        yield segundos(0.6)
    finally:
        m.parar()


# ------------------------------------------------------------------ atos
def _olhar_cursor(ator, segurar: float) -> None:
    d = ator.direcao_cursor()
    if d is not None:
        ator.animador.olhar_para(d[0], d[1], segurar)


@cena(Evento.ACENAR)
def _acenar(ator):
    _olhar_cursor(ator, 1.6)
    ator.expressao("acenando")
    yield segundos(1.5)


@cena(Evento.DANCAR)
def _dancar(ator):
    ator.expressao("dancando", 3000)
    yield segundos(3.1)


@cena(Evento.ASSOBIAR)
def _assobiar(ator):
    ator.expressao("assobiando")
    ator.animador.olhar_para(0.3, -0.9, 2.5)
    yield segundos(2.6)


@cena(Evento.CANTAROLAR)
def _cantarolar(ator):
    ator.expressao("cantarolando", 3000)
    yield segundos(3.1)


@cena(Evento.TRAMAR)
def _tramar(ator):
    ator.expressao("tramando", 8000)
    for _ in range(8):
        _olhar_cursor(ator, 1.2)
        yield segundos(1.0)




@cena(Evento.PENSAMENTO)
def _pensamento(ator):
    if ator.dizer("pensamento"):
        yield ate_parar_de_falar()


# ------------------------------------------------------------------ voo
@cena(Evento.PASSEIO_VOANDO)
def _passeio_voando(ator):
    """Decola com a hélice, cruza a tela por dois ou três pontos no ar e pousa no chão (ou no
    topo da janela ativa)."""
    a, m, lado, rng = ator.animador, ator.mundo, ator.lado, ator.rng
    ax, ay, larg, alt = ator.area
    chao = ay + alt
    lo, hi = ax + lado, ax + larg - lado
    y_alto = max(ay + 1.2 * lado, chao - 0.5 * alt)
    y_baixo = chao - 1.6 * lado
    ator.expressao("animado")
    a.pular()
    yield segundos(0.35)
    try:
        x = m.x
        for _ in range(rng.choice((2, 3, 3, 4))):
            nx = x
            for _ in range(6):                       # um pedaço bom da tela de distância
                nx = rng.uniform(lo, hi)
                if abs(nx - x) >= 0.25 * larg:
                    break
            x = nx
            m.voar_para(x, rng.uniform(min(y_alto, y_baixo), y_baixo))
            t0 = ator.agora
            while m.voando and ator.agora - t0 < 10.0:
                a.olhar_para(max(-1.0, min(1.0, m.vx / (150.0 * ator.k))), -0.2, 0.3)
                yield quadro()
        sup = ator.superficie
        if sup is not None and rng.randrange(3) == 0:
            m.voar_para(rng.uniform(sup.x0, sup.x1), sup.y)
        else:
            m.voar_para(rng.uniform(lo, hi), chao)
        yield ate_pousar(12.0)
    finally:
        m.encerrar_voo()
    ator.expressao("alivio")
    yield segundos(0.6)
    if rng.randrange(2) == 0 and ator.dizer("voo"):
        yield ate_parar_de_falar()


@cena(Evento.OUTRA_TELA)
def _outra_tela(ator):
    """Vai até a borda que dá para o monitor do lado, espia e passa: andando, se o chão de lá
    está na mesma altura; de hélice, se não (sobe ou desce ao lado da borda e atravessa)."""
    a, m, lado, rng = ator.animador, ator.mundo, ator.lado, ator.rng
    saidas = m.saidas()
    if not saidas:
        return
    qual, area, monitor = rng.choice(saidas)
    sentido = 1.0 if qual == "direita" else -1.0
    lo, hi = m.limites_x()
    borda = hi if sentido > 0 else lo
    passo = rng.uniform(1.5, 5.0) * lado
    vx, vy, vw, vh = area
    dentro = vx + passo if sentido > 0 else vx + vw - passo
    dentro = max(vx + lado, min(vx + vw - lado, dentro))
    try:
        a.olhar_para(sentido, -0.1, 2.0)
        m.andar_para(borda)
        yield ate_chegar(60.0)                       # a tela inteira andando: ~40 s
        a.olhar_para(sentido, 0.1, 1.2)               # espia o outro lado
        yield segundos(0.8)
        if m.degrau(area):
            m.atravessar(area, monitor, dentro)
            yield ate_chegar(12.0)
        else:
            a.pular()
            yield segundos(0.3)
            m.voar_para(borda, min(m.y, vy + vh) - 1.5 * lado)
            yield ate_voar(8.0)
            m.atravessar(area, monitor, dentro)
            yield ate_pousar(10.0)
        yield segundos(0.4)
    finally:
        m.parar()
        m.encerrar_voo()


@cena(Evento.VOO_CURTO)
def _voo_curto(ator):
    """Em vez de andar, liga a hélice: um arco baixo até outro ponto do chão, a 3–8 lados."""
    a, m, lado, rng = ator.animador, ator.mundo, ator.lado, ator.rng
    ax, ay, larg, alt = ator.area
    chao = ay + alt
    lo, hi = ax + lado, ax + larg - lado
    dist = rng.uniform(3.0, 8.0) * lado
    if m.x - dist < lo:
        sentido = 1.0
    elif m.x + dist > hi:
        sentido = -1.0
    else:
        sentido = rng.choice((-1.0, 1.0))
    alvo = max(lo, min(hi, m.x + sentido * dist))
    meio = (m.x + alvo) / 2
    a.pular()
    yield segundos(0.3)
    try:
        m.voar_para(meio, max(ay + 1.2 * lado, chao - rng.uniform(1.5, 3.0) * lado))
        t0 = ator.agora
        while m.voando and ator.agora - t0 < 6.0:
            a.olhar_para(sentido * 0.8, -0.1, 0.3)
            yield quadro()
        m.voar_para(alvo, chao)
        yield ate_pousar(8.0)
    finally:
        m.encerrar_voo()
    yield segundos(0.4)


# ------------------------------------------------------------------ adereços
CENA_MAX_S = 14.5         # cena de adereço: de 4 a 15 s
FALA_FOLGA_S = 6.0        # uma fala precisa de pelo menos isso para caber


def _talvez_falar(ator, gatilho: str, inicio: float):
    """1 em cada 2 vezes, a fala do adereço (se ainda couber na cena)."""
    resta = CENA_MAX_S - (ator.agora - inicio)
    if resta >= FALA_FOLGA_S and ator.rng.randrange(2) == 0 and ator.dizer(gatilho):
        yield ate_parar_de_falar(resta - 0.5)


def _sentido_livre(ator, x: float, precisa: float) -> float:
    """Para que lado tem mais chão (e pelo menos `precisa` px, se der)."""
    x0, larg = ator.area[0], ator.area[2]
    esq, dir_ = x - x0, x0 + larg - x
    if min(esq, dir_) >= precisa:
        return ator.rng.choice((-1.0, 1.0))
    return 1.0 if dir_ >= esq else -1.0


def _mao_do_lado(sentido: float) -> str:
    return "dir" if sentido > 0 else "esq"


def _segurando(sentido: float, x: float, y: float):
    """Posição de uma mão só (a do lado), para `maos_cena`."""
    p = (13.0 + sentido * (x - 13.0), y)
    return (None, p) if sentido > 0 else (p, None)


def _beber(ator, adereco: str, gatilho: str, sempre: bool = False):
    """Café (ou lanche): pega, leva à boca, curte e comenta. `sempre`: a fala não é sorteada."""
    a, inicio = ator.animador, ator.agora
    est = ator.segurar(adereco, "dir")
    a.maos_cena(None, (25.0, 20.5))
    a.olhar_para(0.5, 0.6, 1.5)
    yield segundos(1.5)
    a.maos_cena(None, (20.5, 19.0))                 # leva à "boca" e inclina
    t0 = ator.agora
    while ator.agora - t0 < 0.35:
        est["inclina"] = -0.45 * (ator.agora - t0) / 0.35
        yield quadro()
    est["vapor"] = 0.2
    ator.reagir(Humor.FELIZ, 1.5)
    yield segundos(1.3)
    est["inclina"] = 0.0
    a.maos_cena(None, (25.0, 20.5))
    est["vapor"] = 1.0
    ator.expressao("alivio")
    yield segundos(1.2)
    if sempre:
        yield from _dizer_ate_o_fim(ator, gatilho)
    else:
        yield from _talvez_falar(ator, gatilho, inicio)
    ator.guardar()
    yield segundos(0.4)


@cena(Evento.CAFE)
def _cafe(ator):
    yield from _beber(ator, "cafe", "cafe")


LIVRO_MAOS = ((6.6, 21.4), (19.4, 21.4))      # uma pega em cada lateral


@cena(Evento.LIVRO)
def _livro(ator):
    """Lê o livro que a pessoa entregou ou o dela ao alcance da mão (vira e pega, sem andar;
    devolve ao chão como achou, aberto ou fechado), ou o do bolso (fecha e guarda)."""
    entregue = ator.consumir_entregue()
    ident = entregue if entregue is not None and ator.solto(entregue) is not None else None
    if ident is None:
        entregue = None
        ident = ator.item_perto("livro", LIVRO_ALCANCE_L)
    if ident is not None:
        yield from _livro_da_pessoa(ator, ident, entregue is not None)
        return
    inicio = ator.agora
    est = ator.segurar("livro", "ambas", pagina=0.0)
    ator.animador.maos_cena(*LIVRO_MAOS)
    yield segundos(0.5)
    yield from _ler(ator, est, inicio)
    est["aberto"] = False
    yield segundos(0.3)
    ator.guardar()
    yield segundos(0.3)


def _livro_da_pessoa(ator, ident: int, entregue: bool):
    """Esse livro, a mesma instância: fechado, ele abre quieto (sem pulinho nem aviso); no fim
    volta ao estado em que achou e fica no chão."""
    a, m, inicio = ator.animador, ator.mundo, ator.agora
    o = ator.solto(ident)
    estava_aberto = o.aberto
    a.olhar_para(0.6 if o.x >= m.x else -0.6, 0.6, 0.5)      # vira para ele
    yield segundos(0.3)
    o = ator.solto(ident)
    if o is None or o.pego:
        return
    est = ator.pegar_do_chao(ident, "ambas")
    if est is None:
        return
    est["pagina"] = 0.0
    try:
        if not o.aberto:
            o.abrir_quieto(True)
            est["aberto"] = True
        a.maos_cena(*LIVRO_MAOS)
        yield segundos(0.5)
        disse = entregue and ator.dizer("livro_entregue")
        yield from _ler(ator, est, inicio, falar=not disse)
        o.abrir_quieto(estava_aberto)
        est["aberto"] = estava_aberto
        yield segundos(0.3)
        a.maos_cena(None, None)
        ator.largar_no_chao()
        yield segundos(0.4)
    finally:
        o.abrir_quieto(estava_aberto)               # cancelada no meio: também volta como achou


def _ler(ator, est: dict, inicio: float, falar: bool = True):
    """Lê o livro da mão (olhos nas linhas, vira a página); às vezes cochila. `falar`: no fim,
    a fala do livro às vezes (o cochilo sempre tem a dele)."""
    a, rng = ator.animador, ator.rng
    maos = LIVRO_MAOS
    cochila = rng.randrange(3) == 0
    for pagina in range(1 if cochila else rng.choice((1, 2))):
        for linha in range(3):
            a.olhar_para(-0.55, 0.5 + 0.12 * linha, 0.3)
            yield segundos(0.2)
            a.olhar_para(0.55, 0.5 + 0.12 * linha, 1.0)
            yield segundos(0.8)
        t0 = ator.agora
        while ator.agora - t0 < 0.45:              # vira a página
            est["pagina"] = (ator.agora - t0) / 0.45
            yield quadro()
        est["pagina"] = 0.0
    if cochila:
        ator.reagir(Humor.SONOLENTO, 3.0)
        a.olhar_para(0.0, 0.6, 3.0)
        yield segundos(1.8)
        a.maos_cena((7.4, 23.8), (18.6, 23.8))      # o livro escorrega
        yield segundos(0.5)
        ator.reagir(Humor.SURPRESO, 1.0)
        a.efeito(Efeito.SUSTO)
        a.maos_cena(*maos)
        yield segundos(0.6)
        resta = CENA_MAX_S - (ator.agora - inicio)
        if resta >= FALA_FOLGA_S and ator.dizer("livro_cochilo"):
            yield ate_parar_de_falar(resta - 0.5)
    elif falar:
        yield from _talvez_falar(ator, "livro", inicio)


@cena(Evento.VASSOURA)
def _vassoura(ator):
    a, m, lado, inicio = ator.animador, ator.mundo, ator.lado, ator.agora
    est = ator.segurar("vassoura", "dir", po=0.0, varre=0.0)
    a.maos_cena(None, (22.0, 16.2))
    yield segundos(0.5)
    sentido = _sentido_livre(ator, m.x, 3 * lado)
    try:
        m.andar_para(m.x + sentido * ator.rng.uniform(1.2, 2.4) * lado)
        a.olhar_para(sentido * 0.3, 0.7, 8.0)
        est["po"] = 1.0
        t0 = ator.agora
        while not m.chegou and ator.agora - t0 < 7.0:
            est["varre"] = 0.32 * math.sin((ator.agora - t0) * 8.0)
            yield quadro()
        est["po"], est["varre"] = 0.0, 0.0
        m.parar()
        ator.expressao("orgulhoso")
        yield segundos(1.2)
        yield from _talvez_falar(ator, "vassoura", inicio)
        ator.guardar()
        yield segundos(0.4)
    finally:
        m.parar()


OLHO_LUPA = 1.45
LUPA_FIM_S = 1.3          # guardar e a cara do fim (1,8 s) menos a folga de 0,5 s de _talvez_falar


def _olho_grande(r) -> None:
    o = r.olhos[1]                 # o direito fica atrás da lente
    o.w *= OLHO_LUPA
    o.h *= OLHO_LUPA


@cena(Evento.LUPA)
def _lupa(ator):
    a, m, lado = ator.animador, ator.mundo, ator.lado
    inicio = ator.agora - LUPA_FIM_S             # o fim vem depois da fala: o prazo dela encolhe
    x0, larg = ator.area[0], ator.area[2]
    alvo = None
    if ator.cursor is not None and x0 <= ator.cursor[0] <= x0 + larg:
        cx = ator.cursor[0]
        alvo = cx - math.copysign(0.7 * lado, cx - m.x)
    if alvo is None or abs(alvo - m.x) > 6 * lado:
        alvo = m.x + _sentido_livre(ator, m.x, 3 * lado) * ator.rng.uniform(1.0, 2.5) * lado
    try:
        if abs(alvo - m.x) > 0.3 * lado:
            m.andar_para(alvo)
            yield ate_chegar(6.0)
        m.parar()
        ator.segurar("lupa", "dir")
        a.maos_cena(None, (23.4, 21.3))
        a.ajuste = _olho_grande
        for _ in range(3):                         # o olho passeia pouco: fica na lente
            d = ator.direcao_cursor()
            if d is not None and ator.rng.randrange(2) == 0:
                a.olhar_para(d[0] * 0.3, d[1] * 0.3, 1.0)
            else:
                a.olhar_para(ator.rng.uniform(-0.3, 0.3), ator.rng.uniform(-0.2, 0.3), 1.0)
            yield segundos(0.9)
        yield from _talvez_falar(ator, "lupa", inicio)
        a.ajuste = None
        ator.guardar()
        a.maos_cena(None, None)
        yield segundos(0.3)
        ator.expressao(ator.rng.choice(("pergunta", "achei")))
        yield segundos(1.5)
    finally:
        m.parar()


@cena(Evento.AVIAO)
def _aviao(ator):
    a, m, lado, k, inicio = ator.animador, ator.mundo, ator.lado, ator.k, ator.agora
    sentido = _sentido_livre(ator, m.x, 6 * lado)
    qual = _mao_do_lado(sentido)
    a.gesto(Gesto.ESFREGAR, 1.2)                   # dobra o papel
    yield segundos(1.2)
    ator.segurar("aviao", qual, lado=sentido)
    a.maos_cena(*_segurando(sentido, 25.5, 16.0))
    a.olhar_para(sentido * 0.6, -0.3, 1.0)
    yield segundos(0.7)
    a.maos_cena(*_segurando(sentido, 21.0, 4.5))   # prepara (por cima da cabeça)...
    yield segundos(0.4)
    a.maos_cena(*_segurando(sentido, 27.5, 9.0))   # ...e joga
    yield segundos(0.12)
    gx, gy = ator.ponto_da_mao(qual)
    ator.largar()
    av = Aviao(gx, gy, sentido, k, ator.area)
    ident = ator.soltar(av)
    a.maos_cena(None, None)
    t0 = ator.agora
    while not av.pousou and ator.agora - t0 < 7.0:
        ator.olhar_ponto(av.x, av.y, 0.3)
        yield quadro()
    longe = abs(av.x - gx) > 5 * lado
    yield segundos(0.3)
    ator.expressao("comemorando" if longe else "murchou")
    yield segundos(0.8)
    yield from _talvez_falar(ator, "aviao_longe" if longe else "aviao_perto", inicio)
    ator.sumir_solto(ident)
    yield segundos(0.5)


@cena(Evento.AVIAO_REDE)
def _aviao_rede(ator):
    """O papel que o dono mandou de avião: dobra, mira a borda da tela mais perto e joga com
    força; o avião sai pela borda (e entra pela do outro PC)."""
    a, m, lado = ator.animador, ator.mundo, ator.lado
    sentido = ator.lado_do_aviao()
    qual = _mao_do_lado(sentido)
    jogou = False
    try:
        a.gesto(Gesto.ESFREGAR, 0.9)               # dobra o papel
        yield segundos(0.9)
        ator.segurar("aviao", qual, lado=sentido)
        a.maos_cena(*_segurando(sentido, 25.5, 16.0))
        a.olhar_para(sentido * 0.8, -0.4, 1.0)
        ator.expressao("tramando")
        yield segundos(0.6)
        a.maos_cena(*_segurando(sentido, 21.0, 4.5))   # prepara (por cima da cabeça)...
        yield segundos(0.35)
        a.maos_cena(*_segurando(sentido, 28.0, 8.0))   # ...e joga com vontade
        yield segundos(0.1)
        gx, gy = ator.ponto_da_mao(qual)
        ator.largar()
        jogou = True
        ident = ator.lancar_aviao_rede(gx, gy, sentido)
        a.maos_cena(None, None)
        t0 = ator.agora
        while ident is not None and ator.solto(ident) is not None and ator.agora - t0 < 6.0:
            av = ator.solto(ident)
            ator.olhar_ponto(av.x, av.y, 0.3)
            yield quadro()
        yield segundos(0.2)
        ator.expressao("acenando")
        yield segundos(1.0)
    finally:
        a.maos_cena(None, None)
        if not jogou:                              # interrompido antes de jogar: o papel vai sozinho
            ator.largar()
            ator.lancar_aviao_rede(m.x, m.y - lado, sentido)


EMBAIXADINHA = (3, 8)         # quantos toques na bola entregue (sorteado só nesse jeito)
EMBAIXADINHA_L = 1.0          # altura de cada toque, em lados
TOQUE_ALTO_L = 0.3            # a bola bate na mão a essa altura do chão, em lados


@cena(Evento.BOLA)
def _bola(ator):
    """Três jeitos, escolhidos pelo estado (sem sorteio): a bola que a pessoa entregou
    (embaixadinhas e chute), a dela parada perto (vai até ela e chuta) ou a do bolso (chuta,
    corre atrás e pega de volta). A da pessoa fica no chão no fim."""
    entregue = ator.consumir_entregue()
    if entregue is not None and ator.solto(entregue) is not None:
        yield from _bola_entregue(ator, entregue)
        return
    achada = ator.item_perto("bola", BOLA_ALCANCE_L)
    if achada is not None:
        yield from _bola_achada(ator, achada)
        return
    yield from _bola_do_bolso(ator)


def _correr_atras(ator, ident: int, inicio: float, empurroes: int, limite: float = 7.0):
    """Corre atrás da bola chutada e dá mais `empurroes` chutes (até `limite` s depois de
    `inicio`). Devolve a bola parada perto dele (ou onde parou), ou None se ela sumiu."""
    a, m, lado, k, rng = ator.animador, ator.mundo, ator.lado, ator.k, ator.rng
    r = BOLA_R * lado / 26.0
    x0, larg = ator.area[0], ator.area[2]
    perto = 0.42 * lado + r                        # bola encostada no pé
    chutes = 0
    while True:
        t0 = ator.agora
        while ator.agora - t0 < 3.5:               # corre atrás
            b = ator.solto(ident)
            if b is None:
                return None
            lado_b = 1.0 if b.x >= m.x else -1.0
            alvo = b.x - lado_b * perto
            ator.olhar_ponto(b.x, b.y, 0.3)
            if abs(b.vx) < 40 * k and (abs(alvo - m.x) < 0.12 * lado or m.chegou):
                break
            m.andar_para(alvo, rapido=True)
            yield quadro()
        m.parar()
        b = ator.solto(ident)
        if b is None:
            return None
        if chutes >= empurroes or ator.agora - inicio > limite:
            return b
        chutes += 1                                 # mais um chute
        lado_b = 1.0 if b.x >= m.x else -1.0
        espaco = (x0 + larg - b.x) if lado_b > 0 else (b.x - x0)
        chute = lado_b if espaco > 3 * lado else -lado_b
        b.chutar(chute * rng.uniform(180, 260) * k, -rng.uniform(80, 200) * k)
        a.pular()
        yield segundos(0.35)


def _bola_do_bolso(ator):
    a, m, lado, k, rng = ator.animador, ator.mundo, ator.lado, ator.k, ator.rng
    inicio = ator.agora
    r = BOLA_R * lado / 26.0
    chao = ator.area[1] + ator.area[3]
    perto = 0.42 * lado + r                        # bola encostada no pé
    sentido = _sentido_livre(ator, m.x, 6 * lado)
    try:
        ator.segurar("bola", _mao_do_lado(sentido))
        a.maos_cena(*_segurando(sentido, 21.5, 19.5))
        ator.reagir(Humor.ANIMADO, 0.8)
        a.olhar_para(sentido * 0.5, 0.5, 0.8)
        yield segundos(0.7)
        ator.largar()
        a.maos_cena(None, None)
        bola = Bola(m.x + sentido * perto, chao - r, r, k)
        bola.chutar(sentido * rng.uniform(260, 360) * k, -rng.uniform(160, 280) * k)
        ident = ator.soltar(bola)
        a.pular()
        yield segundos(0.3)
        empurroes = 2 if rng.randrange(4) == 0 else 1
        b = yield from _correr_atras(ator, ident, inicio, empurroes)
        if b is None:
            return
        lado_b = 1.0 if b.x >= m.x else -1.0
        if abs(b.x - m.x) > perto + 0.4 * lado:     # não alcançou: deixa pra lá
            ator.sumir_solto(ident)
            ator.expressao("cocando")
            yield segundos(1.5)
            return
        ator.recolher(ident)                        # pega
        ator.segurar("bola", _mao_do_lado(lado_b), ja=True)
        a.maos_cena(*_segurando(lado_b, 21.5, 19.5))
        ator.reagir(Humor.FELIZ, 1.0)
        yield segundos(0.6)
        yield from _talvez_falar(ator, "bola", inicio)
        ator.guardar()
        a.maos_cena(None, None)
        yield segundos(0.4)
    finally:
        m.parar()


def _bola_achada(ator, ident: int):
    """A bola da pessoa parada perto: anda até ela, chuta e corre atrás. Ela fica no chão."""
    a, m, lado, k, rng = ator.animador, ator.mundo, ator.lado, ator.k, ator.rng
    inicio = ator.agora
    r = BOLA_R * lado / 26.0
    perto = 0.42 * lado + r
    try:
        b = ator.solto(ident)
        lado_b = 1.0 if b.x >= m.x else -1.0
        ator.olhar_ponto(b.x, b.y, 1.0)
        ator.reagir(Humor.ANIMADO, 0.8)
        t0, andando = ator.agora, False
        while ator.agora - t0 < 4.0:                # vai até ela
            b = ator.solto(ident)
            if b is None or b.pego:
                return
            lado_b = 1.0 if b.x >= m.x else -1.0
            alvo = b.x - lado_b * perto
            if abs(alvo - m.x) < 0.12 * lado or (andando and m.chegou):
                break
            m.andar_para(alvo)
            andando = True
            yield quadro()
        m.parar()
        b = ator.solto(ident)
        if b is None or b.pego or abs(b.x - m.x) > perto + 0.4 * lado:
            return
        b.chutar(lado_b * rng.uniform(260, 360) * k, -rng.uniform(160, 280) * k)
        a.pular()
        yield segundos(0.3)
        empurroes = 2 if rng.randrange(4) == 0 else 1
        if (yield from _correr_atras(ator, ident, ator.agora, empurroes, 5.0)) is None:
            return
        yield from _bola_fica(ator, ident, inicio, "bola_chao")
    finally:
        m.parar()


def _bola_entregue(ator, ident: int):
    """A bola que a pessoa entregou: pega essa (a mesma), faz embaixadinhas, chuta pelo chão
    para o lado com mais espaço e corre atrás. Ela fica no chão."""
    a, m, lado, k, rng = ator.animador, ator.mundo, ator.lado, ator.k, ator.rng
    inicio = ator.agora
    r = BOLA_R * lado / 26.0
    x0, larg = ator.area[0], ator.area[2]
    perto = 0.42 * lado + r
    try:
        b = ator.solto(ident)
        lado_b = 1.0 if b.x >= m.x else -1.0
        if ator.pegar_do_chao(ident, _mao_do_lado(lado_b)) is None:
            return
        a.maos_cena(*_segurando(lado_b, 21.5, 19.5))
        ator.reagir(Humor.ANIMADO, 0.8)
        a.olhar_para(lado_b * 0.5, 0.5, 0.8)
        yield segundos(0.6)
        a.maos_cena(None, None)
        quantos = rng.randint(*EMBAIXADINHA)
        alvo = m.x + lado_b * perto
        ident = ator.largar_no_chao(alvo)
        if ident is None:
            return
        toques = yield from _embaixadinhas(ator, ident, lado_b, alvo, quantos)
        b = ator.solto(ident)
        if b is None or b.pego:
            return
        chute = 1.0 if (x0 + larg - b.x) >= (b.x - x0) else -1.0     # pelo chão, para o lado livre
        b.chutar(chute * rng.uniform(260, 360) * k, -rng.uniform(60, 120) * k)
        a.pular()
        disse = toques >= EMBAIXADINHA[0] and ator.dizer("bola_embaixadinha", quantos=toques)
        yield segundos(0.3)
        empurroes = 2 if rng.randrange(4) == 0 else 1
        if (yield from _correr_atras(ator, ident, ator.agora, empurroes, 4.0)) is None:
            return
        yield from _bola_fica(ator, ident, inicio, None if disse else "bola_chao")
    finally:
        m.parar()


def _embaixadinhas(ator, ident: int, lado_b: float, alvo: float, quantos: int):
    """A bola sobe e desce na mão do lado (ele não tem pé): joga para cima e, cada vez que ela
    desce até a altura do toque, a mão antecipa e a manda de volta. Devolve quantos toques
    deu (para antes se a bola sumir, for pega ou cair no chão)."""
    a, lado, k = ator.animador, ator.lado, ator.k
    g = GRAVIDADE * k
    r = BOLA_R * lado / 26.0
    contato = ator.area[1] + ator.area[3] - r - TOQUE_ALTO_L * lado
    v = math.sqrt(2 * g * EMBAIXADINHA_L * lado)
    voo = 2 * v / g
    b = ator.solto(ident)
    b.chutar(0.0, -0.8 * v)                         # joga para cima
    toques, armou, t0 = 0, False, ator.agora
    while toques < quantos and ator.agora - t0 < (quantos + 1) * voo + 1.0:
        b = ator.solto(ident)
        if b is None or b.pego:
            return toques
        ator.olhar_ponto(b.x, b.y, 0.3)
        if b.vy > 0 and b.y >= contato:
            b.chutar((alvo - b.x) / voo, -v)
            toques, armou = toques + 1, False
        elif b.no_chao:
            return toques
        elif b.vy > 0 and not armou and (contato - b.y) <= b.vy * TOQUE_ANTECIPA_S:
            a.toque(lado_b)                         # a mão antecipa antes do contato
            armou = True
        yield quadro()
    return toques


def _bola_fica(ator, ident: int, inicio: float, gatilho: str | None):
    """Fim com a bola da pessoa: ela fica no chão; ele olha e, às vezes, comenta."""
    b = ator.solto(ident)
    if b is None:
        return
    ator.olhar_ponto(b.x, b.y, 1.0)
    yield segundos(0.5)
    if gatilho is not None:
        yield from _talvez_falar(ator, gatilho, inicio)
    yield segundos(0.3)


SKATE_VOLTA_S = (6.0, 10.0)   # quanto tempo ele anda em cima
PIPA_CORRE_L = (1.5, 2.5)     # a corridinha para a pipa subir, em lados
PIPA_EMPINA_S = (12.0, 20.0)  # empinando parado
PIPA_PUXA_S = (2.0, 4.0)      # entre um puxão e outro
PIPA_RECOLHE_S = 1.5          # recolhendo a linha até a mão


@cena(Evento.SKATE)
def _skate(ator):
    """Anda até o skate (entregue ou largado no chão), sobe e desliza de um lado para o outro na
    velocidade de andar; desce e deixa o skate ao lado. Cancelada, desce na hora."""
    a, m, lado, rng = ator.animador, ator.mundo, ator.lado, ator.rng
    u = lado / 26.0
    ident = ator.skate_largado()
    if ident is None:
        return
    montado = False
    try:
        sk = ator.solto(ident)
        limite = 3.0 + abs(sk.x - m.x) / (40.0 * ator.k)
        t0 = ator.agora
        while not ator.consumir_skate_ja_em_cima():     # largado em cima: já sobe
            sk = ator.solto(ident)
            if sk is None or sk.pego or ator.agora - t0 > limite:
                return
            ator.olhar_ponto(sk.x, sk.y, 0.3)
            if sk.no_chao and abs(m._limita_x(sk.x) - m.x) < 0.15 * lado:   # na parede, o mais perto
                break
            if sk.no_chao:
                m.andar_para(sk.x)
            yield quadro()
        m.parar()
        est = ator.montar_skate(ident)
        if est is None:
            return
        montado = True
        inicio = ator.agora
        ator.reagir(Humor.ANIMADO, 0.8)
        yield segundos(0.5)
        if ator.rng.randrange(2) == 0:
            ator.dizer("skate_sobe")
        dura = rng.uniform(*SKATE_VOLTA_S)
        sentido = _sentido_livre(ator, m.x, 3 * lado)
        ultimo = ator.agora
        while ator.agora - inicio < dura:
            x0, larg = ator.area[0], ator.area[2]
            alvo = min(max(m.x + sentido * rng.uniform(2.0, 3.5) * lado, x0 + lado), x0 + larg - lado)
            m.andar_para(alvo)
            yield quadro()
            ta = ator.agora
            while not m.chegou and ator.agora - ta < 6.0 and ator.agora - inicio < dura:
                agora = ator.agora
                est["rodas"] = est.get("rodas", 0.0) + m.vx * (agora - ultimo) / (0.9 * u)
                ultimo = agora
                a.olhar_para(sentido * 0.7, 0.15, 0.3)
                yield quadro()
            sentido = -sentido
        m.parar()
        yield segundos(0.3)
        ator.desmontar_skate(terminou=True)
        montado = False
        if ator.rng.randrange(2) == 0 and ator.dizer("skate_desce"):
            yield ate_parar_de_falar(6.0)
        yield segundos(0.4)
    finally:
        m.parar()
        if montado:
            ator.desmontar_skate()


PISTA_ANDA_S = (9.0, 14.0)        # quanto tempo ele anda na pista
PISTA_EMBALO_L = (1.4, 2.2)       # quanto ele embala além da rampa, em lados
PISTA_PULO = (360.0, 470.0)       # vy da manobra (× k)
PISTA_PULO_VX = 190.0             # vx mínimo no pulo (× k): passa da rampa e pousa no plano
MANOBRAS = ("kickflip", "shove", "grab", "maos", "kickflip", "shove")
MANOBRA_S = 0.4                   # a tábua girando no ar


def _no_skate(ator, est, ident) -> None:
    """Ajusta o chão debaixo dele à pista (rampa, topo) e a tábua à inclinação."""
    m = ator.mundo
    p = ator.solto(ident) if ident is not None else None
    alto = p.altura_em(m.x) if p is not None else 0.0
    m.altura_extra = ator.altura_skate + alto
    est["inclina"] = p.inclinacao_em(m.x) if p is not None and not m.no_ar else 0.0


def _ate_o_skate(ator, ident):
    """Anda até o skate parado no chão. Devolve False se ele sumiu, se o dono pegou ou se o
    caminho demorou demais."""
    m, lado = ator.mundo, ator.lado
    sk = ator.solto(ident)
    if sk is None:
        return False
    limite = 3.0 + abs(sk.x - m.x) / (40.0 * ator.k)
    t0 = ator.agora
    while True:
        sk = ator.solto(ident)
        if sk is None or sk.pego or ator.agora - t0 > limite:
            return False
        ator.olhar_ponto(sk.x, sk.y, 0.3)
        if sk.no_chao and abs(m._limita_x(sk.x) - m.x) < 0.15 * lado:
            break
        if sk.no_chao:
            m.andar_para(sk.x)
        yield quadro()
    m.parar()
    return True


@cena(Evento.PISTA)
def _pista(ator):
    """Na segunda entrega do skate: a pista cai do céu numa caixa (ele olha para cima), ele abre,
    sobe no skate entregue e passa de um lado para o outro dando manobras no topo. Depois desce
    e o skate fica no chão, ao lado; a pista fica um tempo e some. Cancelada, desce do skate na
    hora (o skate fica no chão)."""
    a, m, lado, rng, k = ator.animador, ator.mundo, ator.lado, ator.rng, ator.k
    u = lado / 26.0
    if m.estado != "chao" or ator.skate_largado() is None:
        return
    ident = ator.pista_na_tela()
    montado = False
    try:
        if ident is None:                                      # a caixa cai do céu
            meia = PISTA_MEIO * u
            sentido = _sentido_livre(ator, m.x, 2 * meia + 3 * lado)
            ident = ator.pedir_pista(m.x + sentido * (meia + 1.5 * lado))
            a.olhar_para(0.0, -1.0, 1.5)                       # olha para o céu
            t0 = ator.agora
            while ator.agora - t0 < 6.0:
                p = ator.solto(ident)
                if p is None:
                    return
                ator.olhar_ponto(p.x, p.y - 7 * u, 0.3)
                if p.no_chao:
                    break
                yield quadro()
            ator.reagir(Humor.SURPRESO, 0.6)
            yield segundos(0.7)
            if rng.randrange(2) == 0:
                ator.dizer("pista_chegou")
        p = ator.solto(ident)
        if p is None:
            return
        if not p.aberta:                                       # vai até a caixa e abre
            lado_c = 1.0 if m.x >= p.x else -1.0
            m.andar_para(p.x + lado_c * (PISTA_CAIXA[0] * u + 0.45 * lado))
            yield ate_chegar(8.0)
            p = ator.solto(ident)
            if p is None or p.pego:
                return
            ator.olhar_ponto(p.x, p.y - 7 * u, 0.8)
            a.maos_cena(*_segurando(-lado_c, 26.0, 18.0))
            yield segundos(0.4)
            p.abrir()
            a.maos_cena(None, None)
            a.pular()
            ator.reagir(Humor.ANIMADO, 1.2)
        yield from _ate(ator, lambda: ator.pista_na_tela() != ident or ator.solto(ident).pronta, 3.0)
        p = ator.solto(ident)
        if ator.pista_na_tela() != ident or not p.pronta:
            return
        if abs(m.x - p.x) < PISTA_MEIO * u + 0.3 * lado:              # sai de cima da rampa
            m.andar_para(p.x + (1.0 if m.x >= p.x else -1.0) * (PISTA_MEIO * u + 0.6 * lado))
            yield ate_chegar(5.0)
            if ator.pista_na_tela() != ident or not p.pronta:
                return
        sk = ator.skate_largado()                               # o skate entregue, no chão
        if sk is None or not (yield from _ate_o_skate(ator, sk)):
            return
        if ator.pista_na_tela() != ident or not p.pronta:
            return
        est = ator.montar_skate(sk)
        if est is None:
            return
        montado = True
        p.ocupada = True
        yield segundos(0.4)
        if rng.randrange(2) == 0:
            ator.dizer("skate_sobe")
        fim = ator.agora + rng.uniform(*PISTA_ANDA_S)
        sentido = 1.0 if m.x < p.x else -1.0
        ultimo = ator.agora
        while ator.agora < fim and ator.pista_na_tela() == ident:
            p = ator.solto(ident)
            alvo = p.x + sentido * (PISTA_MEIO * u + rng.uniform(*PISTA_EMBALO_L) * lado)
            pulou, manobra, t_ar = rng.random() < 0.15, None, 0.0     # às vezes só passa por cima
            ta = ator.agora
            while ator.agora - ta < 8.0 and ator.pista_na_tela() == ident and (
                    ator.agora < fim + 1.5 or m.no_ar):
                p = ator.solto(ident)
                agora = ator.agora
                dt, ultimo = agora - ultimo, agora
                if not m.no_ar:
                    if m.estado == "chao":
                        m.andar_para(alvo, rapido=True)
                    est["rodas"] = est.get("rodas", 0.0) + m.vx * dt / (0.9 * u)
                    if manobra is not None:                        # pousou a manobra
                        est.pop("flip", None)
                        est.pop("giro", None)
                        a.maos_cena(None, None)
                        manobra = None
                        ator._contar("manobras")
                        ator.reagir(Humor.FELIZ, 0.8)
                        if rng.random() < 0.3 and not ator.falando:
                            ator.dizer("pista_manobra")
                    if m.chegou or abs(m.x - alvo) < 0.1 * lado:
                        break
                    na_borda = sentido * (m.x - p.x) >= (PISTA_TOPO - 1.0) * u
                    if not pulou and na_borda and p.pronta and abs(p.x - m.x) < PISTA_MEIO * u:
                        pulou = True
                        m.manobra(sentido * max(abs(m.vx), PISTA_PULO_VX * k),
                                  -rng.uniform(*PISTA_PULO) * k)
                        manobra, t_ar = rng.choice(MANOBRAS), 0.0
                        if manobra == "maos":
                            a.maos_cena((4.0, 5.0), (22.0, 5.0))
                        elif manobra == "grab":
                            a.maos_cena(*_segurando(sentido, 19.0, 25.0))
                        a.olhar_para(sentido * 0.6, 0.5, 0.6)
                else:
                    t_ar += dt
                    f = min(0.999, t_ar / MANOBRA_S)
                    if manobra == "kickflip":
                        est["flip"] = f
                    elif manobra == "shove":
                        est["giro"] = f
                _no_skate(ator, est, ident)
                yield quadro()
            sentido = -sentido
            a.pular()                                              # vira (kickturn)
        p = ator.solto(ident)
        if p is not None:                                          # sai para o plano, ao lado
            fora = p.x + (1.0 if m.x >= p.x else -1.0) * (PISTA_MEIO * u + 0.8 * lado)
            m.andar_para(fora)
            t0 = ator.agora
            while not m.chegou and ator.agora - t0 < 5.0:
                _no_skate(ator, est, ident)
                yield quadro()
        m.parar()
        yield segundos(0.3)
        ator.desmontar_skate(terminou=True)                    # o skate fica no chão, ao lado
        montado = False
        ator.expressao(rng.choice(("orgulhoso", "comemorando")))
        yield segundos(0.8)
        if rng.randrange(2) == 0 and ator.dizer("pista_fim"):
            yield ate_parar_de_falar(8.0)
        yield segundos(0.3)
    finally:
        m.parar()
        if montado:
            ator.desmontar_skate()
        p = ator.solto(ident) if ident is not None else None
        if p is not None and hasattr(p, "ocupada"):
            p.ocupada = False


# ------------------------------------------------------------------ tela
def _ate(ator, cond, limite: float):
    """Quadro a quadro até `cond()` ou o limite."""
    t0 = ator.agora
    while not cond() and ator.agora - t0 < limite:
        yield quadro()


@cena(Evento.SENTAR_JANELA)
def _sentar_janela(ator):
    a, m, lado, rng = ator.animador, ator.mundo, ator.lado, ator.rng
    sup = ator.superficie
    if sup is None or m.estado != "chao":
        return
    try:
        meio = (sup.x0 + sup.x1) / 2
        ator.olhar_ponto(meio, sup.y, 1.2)
        yield segundos(0.7)
        tx = min(max(m.x, sup.x0 + 0.2 * lado), sup.x1 - 0.2 * lado) if sup.x1 - sup.x0 > 0.4 * lado else meio
        if abs(tx - m.x) > 0.15 * lado:
            m.andar_para(tx)
            yield ate_chegar(12.0)
        sup = ator.superficie
        if sup is None or m.estado != "chao":
            return
        m.pular_para(min(max(m.x, sup.x0), sup.x1), sup.y)
        yield ate_pousar(12.0)
        if m.estado != "janela":
            return
        if rng.randrange(2) == 0 and ator.dizer("janela_sentou"):
            yield ate_parar_de_falar(8.0)
        fim = ator.agora + rng.uniform(20.0, 60.0)
        while ator.agora < fim and m.estado == "janela":
            d = ator.direcao_cursor()
            if d is not None and rng.randrange(3):
                a.olhar_para(d[0], d[1], 3.0)
            else:
                a.olhar_para(rng.uniform(-1, 1), rng.uniform(0.2, 0.9), 3.0)   # olha lá embaixo
            espera = rng.uniform(1.5, 4.0)
            yield from _ate(ator, lambda: m.estado != "janela", espera)
        if m.estado == "janela":
            m.descer()
            yield ate_pousar(6.0)
    finally:
        m.parar()


@cena(Evento.CACAR_CURSOR)
def _cacar_cursor(ator):
    a, m, lado = ator.animador, ator.mundo, ator.lado
    c0 = ator.cursor
    if c0 is None or m.estado != "chao":
        return
    chao = ator.area[1] + ator.area[3]

    def mexeu() -> bool:
        c = ator.cursor
        return c is None or math.hypot(c[0] - c0[0], c[1] - c0[1]) > 6.0

    def maos_no_cursor(abertas: float) -> None:
        px, py = ator.ponto_u(*c0)
        px, py = max(-12.0, min(38.0, px)), max(-18.0, min(26.0, py))
        a.maos_cena((px - abertas, py), (px + abertas, py))

    lado_c = 1.0 if c0[0] >= m.x else -1.0
    escapou = False
    try:
        ator.expressao("tramando", 30000)
        m.andar_para(c0[0] - lado_c * 1.6 * lado, devagar=True)     # de fininho
        t0 = ator.agora
        while not m.chegou and ator.agora - t0 < 12.0 and not escapou:
            escapou = mexeu()
            ator.olhar_ponto(*c0, 0.3)
            yield quadro()
        if not escapou:
            m.parar()
            a.gesto(Gesto.NENHUM, 0.0)
            ator.reagir(Humor.TRAMANDO, 3.0)
            yield segundos(0.25)
            escapou = mexeu()
        if not escapou:                                              # o bote
            m.pular_para(c0[0] - lado_c * 0.3 * lado, min(chao, c0[1] + 0.45 * lado))
            t0 = ator.agora
            while (m.no_ar or ator.agora - t0 < 0.1) and ator.agora - t0 < 3.0 and not escapou:
                escapou = mexeu()
                maos_no_cursor(2.0)
                yield quadro()
        if escapou:
            m.parar()
            a.maos_cena(None, None)
            ator.expressao("pego")
            if ator.dizer("cursor_escapou"):
                yield ate_parar_de_falar(8.0)
            yield segundos(0.6)
            return
        a.maos_cena((12.0, 18.0), (14.0, 18.0))                     # pegou: segura na frente
        yield segundos(0.6)
        a.maos_cena(None, None)
        ator.expressao("orgulhoso")
        if ator.dizer("cursor_pegou"):
            yield ate_parar_de_falar(8.0)
        yield segundos(0.6)
    finally:
        m.parar()
        a.maos_cena(None, None)


@cena(Evento.ESPIAR_BORDA)
def _espiar_borda(ator):
    a, m, lado, rng = ator.animador, ator.mundo, ator.lado, ator.rng
    if m.estado != "chao":
        return
    x0, larg = ator.area[0], ator.area[2]
    sentido = -1.0 if m.x - x0 <= x0 + larg - m.x else 1.0
    lado_nome = "esquerda" if sentido < 0 else "direita"
    borda = x0 + MARGEM * lado if sentido < 0 else x0 + larg - MARGEM * lado
    try:
        a.olhar_para(sentido, 0.0, 4.0)
        m.andar_para(borda, rapido=abs(borda - m.x) > 4 * lado)
        yield ate_chegar(15.0)
        m.sumir(1.0, lado_nome)
        yield from _ate(ator, lambda: m.sumido, 3.0)
        yield segundos(rng.uniform(10.0, 30.0))
        m.sumir(0.5, lado_nome)                                      # volta espiando
        a.olhar_para(-sentido * 0.8, 0.1, 5.0)
        yield segundos(rng.uniform(2.5, 4.0))
        m.sumir(0.0)
        yield from _ate(ator, lambda: m.sumir_valor < 0.08, 2.0)
        m.andar_para(m.x - sentido * lado)
        yield ate_chegar(5.0)
    finally:
        m.sumir(0.0)
        m.parar()


@cena(Evento.ESCONDER_BARRA)
def _esconder_barra(ator):
    a, m, rng = ator.animador, ator.mundo, ator.rng
    if m.estado != "chao":
        return
    try:
        a.olhar_para(0.0, 0.9, 1.0)
        yield segundos(0.4)
        m.sumir(1.0, "baixo")
        yield from _ate(ator, lambda: m.sumido, 3.0)
        yield segundos(rng.uniform(8.0, 20.0))
        m.sumir(0.62, "baixo")                                       # espia
        a.olhar_para(rng.choice((-0.7, 0.7)), -0.3, 1.5)
        yield segundos(1.4)
        m.sumir(0.0)
        yield from _ate(ator, lambda: m.sumir_valor < 0.08, 2.0)
        a.pular()
        if ator.dizer("voltou"):
            yield ate_parar_de_falar(8.0)
    finally:
        m.sumir(0.0)


# ------------------------------------------------------------------ ocasiões
# O que o Blip faz ao reagir ao PC (ocasioes.py escolhe quando e o roteiro; aqui está o como).
# Cada roteiro recebe (ator, ocasiao) e sempre fala o gatilho da ocasião (se puder).
ROTEIROS: dict[str, Callable] = {}
FALA_OCASIAO_S = 12.0


def roteiro(nome: str):
    def registrar(f):
        ROTEIROS[nome] = f
        return f
    return registrar


def _dizer_ate_o_fim(ator, gatilho: str):
    if ator.dizer(gatilho):
        yield ate_parar_de_falar(FALA_OCASIAO_S)


@cena(Evento.OCASIAO)
def _ocasiao(ator):
    oc = ator.ocasiao
    yield from ROTEIROS[oc.roteiro](ator, oc)


@roteiro("comentar")
def _comentar(ator, oc):
    if oc.cara:
        ator.expressao(oc.cara)
    yield segundos(0.5)
    yield from _dizer_ate_o_fim(ator, oc.gatilho)
    yield segundos(0.6)


REENCONTRO_FALA = 3                   # 1 em 3 reencontros tem fala


@roteiro("reencontro")
def _reencontro(ator, oc):
    """A pessoa voltou de uma pausa longa: ele olha para o cursor com a cara do vínculo, sem
    sair do lugar. Fala só às vezes."""
    if ator.cursor is not None:
        ator.olhar_ponto(*ator.cursor, 1.2)
    ator.expressao(ator.vinculo.cara_reencontro)
    yield segundos(0.8)
    if ator.rng.randrange(REENCONTRO_FALA) == 0:
        yield from _dizer_ate_o_fim(ator, oc.gatilho)
    yield segundos(0.5)


@roteiro("espreguicar_junto")
def _espreguicar_junto(ator, oc):
    """Depois de muito foco, na primeira pausa: ele espreguiça junto, sem fala e sem mandar
    ninguém levantar. Conta como pausa feita junto (vínculo)."""
    ator.vinculo.ganhar("pausa", ator.dia)
    yield from CENAS[Evento.ESPREGUICAR](ator)
    yield segundos(0.4)


@roteiro("lupa")
def _revisar_com_lupa(ator, oc):
    """Editor de texto na frente: ele "revisa" o que você escreve com a lupa."""
    a = ator.animador
    ator.segurar("lupa", "dir")
    a.maos_cena(None, (23.4, 21.3))
    a.ajuste = _olho_grande
    for lado in (-0.35, 0.35, -0.35, 0.35):          # lê as linhas, de um lado ao outro
        a.olhar_para(lado, 0.3, 0.7)
        yield segundos(0.6)
    yield from _dizer_ate_o_fim(ator, oc.gatilho)
    a.ajuste = None
    ator.guardar()
    a.maos_cena(None, None)
    yield segundos(0.3)
    ator.expressao("achei")
    yield segundos(1.5)


@roteiro("ler_junto")
def _ler_junto(ator, oc):
    """Leitor de PDF na frente: ele pega o livro do bolso e lê ao lado, quieto; comenta com o
    livro aberto na mão e guarda."""
    a = ator.animador
    est = ator.segurar("livro", "ambas", pagina=0.0)
    a.maos_cena(*LIVRO_MAOS)
    yield segundos(0.5)
    for linha in range(3):                           # lê três linhas, sem cochilo e sem sorteio
        a.olhar_para(-0.55, 0.5 + 0.12 * linha, 0.3)
        yield segundos(0.2)
        a.olhar_para(0.55, 0.5 + 0.12 * linha, 1.0)
        yield segundos(0.8)
    yield from _dizer_ate_o_fim(ator, oc.gatilho)
    est["aberto"] = False
    yield segundos(0.3)
    ator.guardar()
    a.maos_cena(None, None)
    yield segundos(0.3)


@roteiro("dancar")
def _dancar_ouvindo(ator, oc):
    ator.dizer(oc.gatilho)
    ator.expressao("dancando", 4500)
    yield segundos(4.6)
    if ator.falando:
        yield ate_parar_de_falar(FALA_OCASIAO_S)


@roteiro("cafe")
def _cafe_do_dia(ator, oc):
    yield from _beber(ator, "cafe", oc.gatilho, sempre=True)


@roteiro("lanche")
def _lanche_do_dia(ator, oc):
    yield from _beber(ator, "lanche", oc.gatilho, sempre=True)


@roteiro("tampar_ouvidos")
def _tampar_ouvidos(ator, oc):
    a = ator.animador
    ator.reagir(Humor.INDISPOSTO, 4.0)
    a.efeito(Efeito.TREMOR, 0.5)
    a.maos_cena((3.2, 15.0), (22.8, 15.0))           # as mãos nos "ouvidos"
    yield segundos(0.6)
    yield from _dizer_ate_o_fim(ator, oc.gatilho)
    yield segundos(0.4)
    a.maos_cena(None, None)
    ator.expressao("alivio")
    yield segundos(1.0)


@roteiro("tonto")
def _tonto_de_janelas(ator, oc):
    ator.reagir(Humor.CONFUSO, 3.0)
    ator.animador.efeito(Efeito.REVIRAR)
    for x, y in ((-0.8, 0.0), (0.0, -0.8), (0.8, 0.0), (0.0, 0.8)):
        ator.animador.olhar_para(x, y, 0.4)
        yield segundos(0.4)
    yield from _dizer_ate_o_fim(ator, oc.gatilho)
    yield segundos(0.5)


@roteiro("comemorar")
def _comemorar_sexta(ator, oc):
    ator.expressao("comemorando")
    yield segundos(1.5)
    ator.dizer(oc.gatilho)
    ator.expressao("dancando", 3000)
    yield segundos(3.1)
    if ator.falando:
        yield ate_parar_de_falar(FALA_OCASIAO_S)
    yield segundos(0.4)


@roteiro("espreguicar")
def _espreguicar_no_fim(ator, oc):
    ator.animador.efeito(Efeito.ESTICAR)
    yield segundos(0.8)
    yield from _dizer_ate_o_fim(ator, oc.gatilho)
    yield segundos(0.4)

@cena(Evento.PIPA)
def _pipa(ator):
    """A pipa que o dono entregou: corridinha para ela subir, empina parado dando puxões,
    recolhe a linha até a mão e guarda. Cancelada, solta a linha e a pipa cai."""
    m, lado, rng = ator.mundo, ator.lado, ator.rng
    ident = ator.consumir_pipa_entregue()
    if ident is None or not ator.empinar(ident):
        return
    try:
        ator.reagir(Humor.ANIMADO, 1.0)
        if rng.randrange(2) == 0:
            ator.dizer("pipa_sobe")
        sentido = _sentido_livre(ator, m.x, 3 * lado)
        x0, larg = ator.area[0], ator.area[2]
        alvo = min(max(m.x + sentido * rng.uniform(*PIPA_CORRE_L) * lado, x0 + lado), x0 + larg - lado)
        m.andar_para(alvo, rapido=True)
        yield ate_chegar(5.0)
        m.parar()
        fim = ator.agora + rng.uniform(*PIPA_EMPINA_S)
        puxa = ator.agora + rng.uniform(*PIPA_PUXA_S)
        while ator.agora < fim:
            p = ator.solto(ident)
            if p is None or ator.pipa_do_blip != ident:
                return
            ator.olhar_ponto(p.x, p.y, 0.4)
            if ator.agora >= puxa:
                p.puxar()
                puxa = ator.agora + rng.uniform(*PIPA_PUXA_S)
                if rng.random() < 0.3:
                    ator.dizer("pipa_puxao_blip")
            yield quadro()
        p = ator.solto(ident)
        if p is None or ator.pipa_do_blip != ident:
            return
        if rng.randrange(2) == 0:
            ator.dizer("pipa_recolhe")
        l0, curta, t0 = p.comprimento, 0.3 * lado, ator.agora
        while ator.agora - t0 < PIPA_RECOLHE_S:
            p = ator.solto(ident)
            if p is None or ator.pipa_do_blip != ident:
                return
            f = (ator.agora - t0) / PIPA_RECOLHE_S
            p.comprimento = l0 + (curta - l0) * f
            ator.olhar_ponto(p.x, p.y, 0.3)
            yield quadro()
        ator.recolher_pipa(ident)
        yield segundos(0.5)
    finally:
        m.parar()
        if ator.pipa_do_blip == ident:
            ator.largar_pipa()


def _ir_ate(ator, ident):
    """Anda até o objeto solto `ident` no chão. Devolve False (desiste) se ele sumiu, se o
    dono pegou, se deixou de estar esquecido ou se o caminho demorou demais."""
    m, lado = ator.mundo, ator.lado
    o = ator.solto(ident)
    if o is None:
        return False
    limite = 3.0 + abs(o.x - m.x) / (40.0 * ator.k)
    t0 = ator.agora
    while True:
        o = ator.solto(ident)
        if o is None or o.pego or not ator.ainda_esquecido(ident) or ator.agora - t0 > limite:
            return False
        ator.olhar_ponto(o.x, o.y, 0.3)
        if abs(m._limita_x(o.x) - m.x) < 0.5 * lado:
            break
        m.andar_para(o.x)
        yield quadro()
    m.parar()
    return True


@cena(Evento.GUARDAR)
def _guardar(ator):
    """Um item esquecido no chão: anda até ele, pega, reclama às vezes e guarda. Desiste se
    o dono mexer no item no caminho; cancelado, o item fica e a contagem recomeça."""
    m = ator.mundo
    ident = ator.consumir_guardar_alvo()
    if ident is None:
        return
    feito = False
    try:
        if not (yield from _ir_ate(ator, ident)):
            return
        yield segundos(0.3)
        if not ator.ainda_esquecido(ident) or not ator.recolher_item(ident):
            return
        feito = True
        yield segundos(0.6)
        ator.guardar()
        yield segundos(0.4)
    finally:
        m.parar()
        if not feito:
            ator.zerar_esquecido(ident)


@cena(Evento.BUSCAR_CHAPEU)
def _buscar_chapeu(ator):
    """O chapéu ficou no chão (caiu, foi puxado ou esquecido): anda até ele, pega e veste.
    Desiste como a GUARDAR (o dono mexeu no chapéu no caminho)."""
    m = ator.mundo
    ident = ator.consumir_buscar_alvo()
    if ident is None:
        return
    feito = False
    try:
        if not (yield from _ir_ate(ator, ident)):
            return
        yield segundos(0.3)
        if not ator.ainda_esquecido(ident) or not ator.vestir_do_chao(ident):
            return
        feito = True
        yield segundos(0.5)
        if ator.rng.random() < 0.5 and ator.dizer("chapeu_de_volta"):
            yield ate_parar_de_falar()
    finally:
        m.parar()
        if not feito:
            ator.zerar_esquecido(ident)


CHAPEU_LONGE = frozenset({"coroa"})   # cai um pouco longe e ele vai buscar
CHAPEU_LONGE_L = 1.5                  # a quantos corpos dele
CHAPEU_QUEDA_S = 6.0                  # nenhuma queda do céu demora tanto


@cena(Evento.CHAPEU_NOVO)
def _chapeu_novo(ator):
    """Ganhou um chapéu: para, olha para cima e o chapéu cai do céu na cabeça (a coroa cai um
    pouco longe e ele vai buscar); comemora e diz uma fala enigmática. Cancelada no meio, o
    chapéu vai direto para a cabeça e a cena conta como feita (não repete)."""
    m, a, lado = ator.mundo, ator.animador, ator.lado
    id = ator.consumir_chapeu_novo()
    if id is None:
        return
    ident, feito = None, False
    try:
        m.parar()
        a.olhar_para(0.0, -1.0, 1.5)
        yield segundos(0.6)
        longe = id in CHAPEU_LONGE
        x = m.x
        if longe:
            x += _sentido_livre(ator, m.x, (CHAPEU_LONGE_L + 0.5) * lado) * CHAPEU_LONGE_L * lado
        ident = ator.chapeu_do_ceu(id, x)
        t0, topo = ator.agora, ator.cabeca()[1]
        while ator.agora - t0 < CHAPEU_QUEDA_S:
            o = ator.solto(ident)
            if o is None or o.pego:
                break
            if longe:
                ator.olhar_ponto(o.x, o.y, 0.3)
                if ator.ainda_esquecido(ident):          # assentou no chão
                    break
            elif o.y + o.meia_h >= topo:                 # encostou na cabeça
                break
            yield quadro()
        if longe and not (yield from _ir_ate(ator, ident)):
            return
        feito = True
        ator.chapeu_novo_feito(id, ident)                # (pego no ar pelo dono: vai para a cabeça)
        ator.expressao("comemorando")
        if ator.dizer(f"chapeu_novo_{id}"):
            yield ate_parar_de_falar()
        else:
            yield segundos(1.5)
    finally:
        m.parar()
        if not feito:
            ator.chapeu_novo_feito(id, ident)


@cena(Evento.TROCAR_CHAPEU)
def _trocar_chapeu(ator):
    """Troca de chapéu: no dia que virou (ou na data especial) é uma troca escondida, só o pop
    na cabeça; sozinho, tira o atual, guarda com um pop e veste outro. Comenta nos dois.
    Cancelada no meio, a troca acontece assim mesmo."""
    m = ator.mundo
    troca = ator.consumir_troca()
    if troca is None:
        return
    alvo, gatilho, guardar = troca
    feito = False
    try:
        m.parar()
        if guardar and ator.tirar_chapeu_para_mao():
            yield segundos(0.6)
            ator.guardar()
            yield segundos(0.4)
        else:
            yield segundos(0.3)
        ator.trocar_chapeu(alvo)
        feito = True
        ator.expressao("comemorando")
        if gatilho and ator.dizer(gatilho):
            yield ate_parar_de_falar()
        else:
            yield segundos(1.2)
    finally:
        m.parar()
        if not feito:
            ator.trocar_chapeu(alvo)


# ------------------------------------------------------------------ atualização
RODINHA_MS = 3000                 # a cara "carregando" renovada antes de vencer
ATUALIZANDO_ENTRE = (6.0, 9.0)    # s entre as falas de "atualizando"
SUBIDA_MAX_S = 15.0               # a subida até sair pela borda nunca leva tanto; passou, tenta de novo


@cena(Evento.ATUALIZAR)
def _atualizar(ator):
    """Achou versão nova: a rodinha no visor enquanto baixa, falando de vez em quando; pronta,
    avisa, liga a hélice e sai pela borda de cima. Lá em cima pede para o app instalar.
    Falhou: o rosto volta e ele diz. Pedida pelo comportamento (não está no sorteio)."""
    m, rng = ator.mundo, ator.rng

    def rodinha():
        ator.expressao("carregando", RODINHA_MS)

    rodinha()
    prox = ator.agora + rng.uniform(*ATUALIZANDO_ENTRE)
    if not ator.retomando_atualizacao:
        ator.dizer("atualizacao_achou")
    while ator.fase_atualizacao != "pronto":
        if ator.fase_atualizacao == "falhou":
            ator.expressao("volta")
            if ator.dizer("atualizacao_falhou"):
                yield ate_parar_de_falar()
            return
        rodinha()
        if ator.falando:
            prox = ator.agora + rng.uniform(*ATUALIZANDO_ENTRE)
        elif ator.agora >= prox:
            ator.dizer("atualizando")
            prox = ator.agora + rng.uniform(*ATUALIZANDO_ENTRE)
        yield segundos(0.5)
    while ator.falando or m.estado not in ("chao", "janela") or m.no_ar:
        rodinha()
        yield segundos(0.25)
    ator.travar_para_sair()                     # daqui em diante não dá mais para arrastar
    rodinha()
    if ator.dizer("atualizacao_saindo"):
        while ator.falando:
            rodinha()
            yield segundos(0.25)
    a = ator.animador
    a.pular()
    yield segundos(0.3)
    falou, segunda = False, False
    while not ator.saiu_topo:
        # decola; se não pegou (caiu da janela no pulinho) espera assentar e tenta de novo
        while m.estado not in ("chao", "janela") or m.no_ar:
            rodinha()
            yield quadro()
        m.subir_e_sair()
        if not falou:
            falou = ator.dizer("atualizacao_subindo") or True
        decolou = ator.agora
        while not ator.saiu_topo and m.estado == "helice" and ator.agora - decolou < SUBIDA_MAX_S:
            rodinha()
            if not segunda and not ator.falando and ator.agora - decolou > 1.5:
                segunda = True
                ator.dizer("atualizacao_subindo")
            yield quadro()
        if not ator.saiu_topo and m.estado == "helice":
            m.encerrar_voo()                    # empacou no ar: desce e tenta de novo
    ator.pedir_instalacao()
    while ator.fase_atualizacao != "falhou":     # parado lá em cima até o app fechar
        yield segundos(0.5)
    m.encerrar_voo()                            # o instalador não abriu: ele volta para a tela
    while m.estado not in ("chao", "janela") or m.no_ar:
        yield quadro()
    ator.expressao("volta")
    if ator.dizer("atualizacao_falhou"):
        yield ate_parar_de_falar()
