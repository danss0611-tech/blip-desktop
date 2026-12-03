"""Cenas: o que o Blip faz em cada evento do diretor.

Cada cena é uma função geradora que recebe o ator (o Comportamento) e rende
esperas (`segundos`, `ate_chegar`, `ate_parar_de_falar`, `ate_pousar`). A
Diretora roda uma cena por vez, quadro a quadro; cancelar fecha o gerador
(os `finally` das cenas limpam o que deixaram) e avisa o ator.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Callable, Generator, Protocol

from .diretor import Evento
from .rosto import Efeito, Humor


class Ator(Protocol):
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


def ate_pousar(limite: float = 8.0) -> Espera:
    return Espera("pousar", limite=limite)


Cena = Callable[[Ator], Generator[Espera, None, None]]
CENAS: dict[Evento, Cena] = {}
# clicar no meio delas é "pego no flagra"
TRAVESSURAS = frozenset({Evento.TRAMAR, Evento.CACAR_CURSOR, Evento.VASSOURA})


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


@cena(Evento.GLITCH)
def _glitch(ator):
    ator.animador.efeito(Efeito.TREMOR, 0.15)
    yield segundos(0.3)
    if ator.dizer("glitch"):
        yield ate_parar_de_falar()


@cena(Evento.FALSO_ERRO)
def _falso_erro(ator):
    ator.reagir(Humor.ERRO, 2.0)
    yield segundos(2.0)
    if ator.dizer("falso_erro"):
        yield ate_parar_de_falar()


@cena(Evento.HAL)
def _hal(ator):
    ator.reagir(Humor.HAL, 7.0)
    if ator.dizer("hal"):
        yield ate_parar_de_falar()
    yield segundos(0.5)
    ator.reagir(Humor.NORMAL, 0.0)


@cena(Evento.PENSAMENTO)
def _pensamento(ator):
    if ator.dizer("pensamento"):
        yield ate_parar_de_falar()
