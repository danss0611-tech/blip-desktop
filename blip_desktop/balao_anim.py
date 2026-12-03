"""Movimento do balão de fala (puro, sem Qt).

O balão nasce com um pop (mola com folga), segue o alvo com atraso elástico,
revela as letras com fade e sobe-suave, e sai encolhendo e apagando. A janela
Qt (balao.py) só lê pos/escala/opacidade/letra/bolinha a cada quadro.
"""
from __future__ import annotations

import math

from .mola import Mola, mola_passo

ESCALA_INICIO = 0.6
POP_MOLA = (4.5, 0.5)          # (freq_hz, amort)
ENTRADA_S = 0.12
SEGUIR_MOLA = (5.0, 0.9)
ATRASO_MAX = 28.0              # px
LETRA_FADE_S = 0.12
LETRA_SOBE = 2.0               # px
SAIDA_S = 0.16
SAIDA_ESCALA = 0.8
BOLINHA_ATRASO_S = 0.07
BOLINHA_S = 0.12

# estados do deslize de troca de lado
_NORMAL, _ARMADO, _DESLIZANDO = 0, 1, 2


def _suave(a: float) -> float:
    """Saída suave: 0..1 -> 0..1 (1 - (1 - a)^2), cortado nos extremos."""
    a = min(1.0, max(0.0, a))
    return 1 - (1 - a) ** 2


class AnimBalao:
    def __init__(self) -> None:
        self._x = Mola()
        self._y = Mola()
        self._pop = Mola(ESCALA_INICIO)
        self._t = 0.0
        self._t_saida = 0.0
        self._saindo = False
        self._desliza = _NORMAL
        self._raio = math.inf              # atraso máximo durante o deslize (só encolhe)
        self._letras: list[float] = []     # instante em que cada letra apareceu

    def comecar(self, alvo: tuple[float, float]) -> None:
        self._x = Mola(alvo[0])
        self._y = Mola(alvo[1])
        self._pop = Mola(ESCALA_INICIO)
        self._t = 0.0
        self._t_saida = 0.0
        self._saindo = False
        self._desliza = _NORMAL
        self._letras = []

    def deslizar(self) -> None:
        self._desliza = _ARMADO
        self._raio = math.inf

    def sair(self) -> None:
        if not self._saindo:
            self._saindo = True
            self._t_saida = 0.0

    def passo(self, dt: float, alvo: tuple[float, float] | None, letras: int) -> None:
        self._t += dt
        if self._saindo:
            self._t_saida += dt
        mola_passo(self._pop, 1.0, dt, *POP_MOLA)
        if alvo is not None:
            mola_passo(self._x, alvo[0], dt, *SEGUIR_MOLA)
            mola_passo(self._y, alvo[1], dt, *SEGUIR_MOLA)
            self._limitar_atraso(alvo)
        while len(self._letras) < letras:
            self._letras.append(self._t)

    def _limitar_atraso(self, alvo: tuple[float, float]) -> None:
        """Atraso até ATRASO_MAX. Deslizando (trocou de lado), o limite é o raio, que
        começa no salto e só encolhe: o balão vai pela mola, mas, se o alvo segue
        correndo (arrasto, jogada), o atraso não passa do salto. Chegando a
        ATRASO_MAX, o deslize acaba."""
        dx, dy = alvo[0] - self._x.x, alvo[1] - self._y.x
        dist = math.hypot(dx, dy)
        limite = ATRASO_MAX
        if self._desliza != _NORMAL:
            if dist > ATRASO_MAX:
                self._desliza = _DESLIZANDO
                self._raio = limite = max(ATRASO_MAX, min(self._raio, dist))
            elif self._desliza == _DESLIZANDO:
                self._desliza = _NORMAL
        if dist <= limite:
            return
        ux, uy = dx / dist, dy / dist              # de pos para o alvo
        self._x.x = alvo[0] - ux * limite
        self._y.x = alvo[1] - uy * limite
        vproj = self._x.v * ux + self._y.v * uy    # tira a velocidade rumo ao alvo
        if vproj > 0:
            self._x.v -= vproj * ux
            self._y.v -= vproj * uy

    @property
    def pos(self) -> tuple[float, float]:
        return (self._x.x, self._y.x)

    @property
    def _s_saida(self) -> float:
        if not self._saindo:
            return 0.0
        s = min(1.0, max(0.0, self._t_saida / SAIDA_S))
        return s * s

    @property
    def escala(self) -> float:
        return self._pop.x * (1 - (1 - SAIDA_ESCALA) * self._s_saida)

    @property
    def opacidade(self) -> float:
        entrada = min(1.0, self._t / ENTRADA_S)
        return entrada * (1 - self._s_saida)

    @property
    def saindo(self) -> bool:
        return self._saindo

    @property
    def acabou(self) -> bool:
        return self._saindo and self._t_saida >= SAIDA_S

    def letra(self, i: int) -> tuple[float, float]:
        """(alfa 0..1, deslocamento y em px) da i-ésima letra."""
        if i >= len(self._letras):
            return (0.0, LETRA_SOBE)
        alfa = _suave((self._t - self._letras[i]) / LETRA_FADE_S)
        return (alfa, LETRA_SOBE * (1 - alfa))

    def bolinha(self, k: int) -> float:
        """Escala 0..1 da k-ésima bolinha do pensamento."""
        return _suave((self._t - k * BOLINHA_ATRASO_S) / BOLINHA_S)


def lado(caixa: tuple[float, float, float, float],
         cabeca: tuple[float, float, float, float]) -> str:
    """Onde a caixa do balão está em relação à cabeça (retângulos x, y, w, h)."""
    cx, cy, cw, ch = caixa
    hx, hy, hw, hh = cabeca
    if cy + ch <= hy:
        return "cima"
    if cy >= hy + hh:
        return "baixo"
    if cx >= hx + hw:
        return "direita"
    if cx + cw <= hx:
        return "esquerda"
    dx = (cx + cw / 2) - (hx + hw / 2)
    dy = (cy + ch / 2) - (hy + hh / 2)
    nx = abs(dx) / ((cw + hw) / 2)
    ny = abs(dy) / ((ch + hh) / 2)
    if ny >= nx:
        return "cima" if dy < 0 else "baixo"
    return "esquerda" if dx < 0 else "direita"
