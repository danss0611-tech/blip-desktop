"""Adereços soltos: a bola que rola e o aviãozinho que planeia.

Python puro. Posições em pixel lógico da tela (x, y = centro do adereço);
velocidades e gravidade escalam com k = lado / 64, como no mundo.
"""
from __future__ import annotations

import math
from dataclasses import dataclass, field

GRAVIDADE = 2600.0
BOLA_R = 2.8                          # raio da bola, em u (u = lado / 26)
SUBPASSO = 1 / 120
MAX_DT = 0.1
# bola
QUIQUE, QUIQUE_PAREDE = 0.55, 0.6     # o que sobra da velocidade ao bater
QUIQUE_MIN = 45.0                     # abaixo disso (× k) para de quicar
ATRITO_CHAO = 1.2                     # 1/s, rolando
PARA_VX = 6.0                         # abaixo disso (× k) a bola para
PETELECO_VX, PETELECO_VY = 380.0, 320.0
# avião
AVIAO_VX = 260.0
AVIAO_DESCE = 40.0                    # px/s × k
AVIAO_SUBIDA, AVIAO_SUBIDA_S = 150.0, 0.4   # o arremesso sobe um pouco antes de planar
AVIAO_ONDA, AVIAO_ONDA_HZ = 30.0, 0.7
AVIAO_CAI_G = 1400.0                  # caindo (derrubado ou bateu na parede): papel, não pedra


def _sinal(v: float) -> float:
    return 1.0 if v >= 0 else -1.0


@dataclass
class Solto:
    """O que a janela de um adereço solto precisa para desenhar."""
    id: int
    nome: str
    x: float
    y: float
    angulo: float
    estado: dict = field(default_factory=dict)


class Bola:
    nome = "bola"

    def __init__(self, x: float, y: float, raio: float, k: float = 1.0):
        self.x, self.y, self.raio, self.k = float(x), float(y), float(raio), float(k)
        self.vx = self.vy = 0.0
        self.angulo = 0.0
        self.no_chao = False

    def chutar(self, vx: float, vy: float) -> None:
        self.vx, self.vy = float(vx), float(vy)
        self.no_chao = False

    def peteleco(self, gx: float, gy: float) -> None:
        """Clicaram na bola: ela pula para longe do ponto do clique."""
        lado = _sinal(self.x - gx) if abs(self.x - gx) > 1e-6 else -_sinal(self.vx)
        self.chutar(lado * PETELECO_VX * self.k, -PETELECO_VY * self.k)

    @property
    def parada(self) -> bool:
        return self.no_chao and self.vx == 0.0 and self.vy == 0.0

    def passo(self, dt: float, area) -> None:
        dt = max(0.0, min(float(dt), MAX_DT))
        while dt > 1e-9:
            h = min(dt, SUBPASSO)
            self._passo(h, area)
            dt -= h

    def _passo(self, h: float, area) -> None:
        k, r = self.k, self.raio
        x0, x1 = area[0] + r, area[0] + area[2] - r
        chao = area[1] + area[3] - r
        if self.no_chao:
            self.vx *= math.exp(-ATRITO_CHAO * h)
            if abs(self.vx) < PARA_VX * k:
                self.vx = 0.0
        else:
            self.vy += GRAVIDADE * k * h
        self.x += self.vx * h
        self.y += self.vy * h
        if self.x < x0 or self.x > x1:
            self.x = min(max(self.x, x0), x1)
            self.vx = -self.vx * QUIQUE_PAREDE
        if self.y >= chao:
            self.y = chao
            if self.vy > QUIQUE_MIN * k:
                self.vy = -self.vy * QUIQUE
            else:
                self.vy = 0.0
                self.no_chao = True
        elif self.y < chao - 0.5:
            self.no_chao = False
        self.angulo += self.vx * h / max(r, 1.0)


class Aviao:
    """Planeia em onda descendo devagar; pousa no chão da área. Se bater na
    parede ou for derrubado (clique), cai."""
    nome = "aviao"

    def __init__(self, x0: float, y0: float, direcao: float, k: float, area):
        self.x0 = self.x = float(x0)
        self.y0 = self.y = float(y0)
        self.dir = _sinal(direcao)
        self.k = float(k)
        self.area = tuple(float(v) for v in area)
        self.vx = self.dir * AVIAO_VX * self.k
        self.vy = 0.0
        self.t = 0.0
        self.caindo = False
        self.pousou = False
        self.angulo = 0.0            # nariz: + para baixo (já no sentido do voo)

    def derrubar(self) -> None:
        if not self.pousou:
            self.caindo = True
            self.vy = max(self.vy, 0.0)
            self.vx *= 0.3

    def _base(self, t: float) -> float:
        k = self.k
        sobe = AVIAO_SUBIDA * k * AVIAO_SUBIDA_S * (1 - math.exp(-t / AVIAO_SUBIDA_S))
        onda = AVIAO_ONDA * k * (1 - math.exp(-t / 0.5)) * math.sin(2 * math.pi * AVIAO_ONDA_HZ * t)
        return self.y0 + AVIAO_DESCE * k * t - sobe + onda

    def passo(self, dt: float) -> None:
        if self.pousou:
            return
        dt = max(0.0, min(float(dt), MAX_DT))
        a = self.area
        k = self.k
        chao = a[1] + a[3] - 2 * k
        y_antes = self.y
        self.t += dt
        if self.caindo:
            self.vy += AVIAO_CAI_G * k * dt
            self.vx *= math.exp(-2.0 * dt)
            self.x += self.vx * dt
            self.y += self.vy * dt
        else:
            self.x += self.vx * dt
            self.y = self._base(self.t)
            self.vy = (self.y - y_antes) / dt if dt > 0 else 0.0
        lo, hi = a[0] + 4 * k, a[0] + a[2] - 4 * k
        if self.x < lo or self.x > hi:
            self.x = min(max(self.x, lo), hi)
            self.vx = -self.vx * 0.3
            self.caindo = True
        self.y = max(self.y, a[1])
        if self.y >= chao:
            self.y = chao
            self.vx = self.vy = 0.0
            self.pousou = True
            self.angulo = 0.0
            return
        self.angulo = math.atan2(self.vy, max(abs(self.vx), 1e-6))
