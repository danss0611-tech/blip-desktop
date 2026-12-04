"""A linha da pipa: de quem segura (a mão do Blip, o cursor ou a ponta solta) até a pipa.
Python puro; a janela da linha só desenha e repassa o clique."""
from __future__ import annotations

import math
from dataclasses import dataclass

LINHA_FADE_S = 0.5          # a linha largada (ou o pedaço cortado) some nesse tempo
LINHA_PENDE = 0.12          # quanto a linha pende, em fração do comprimento


@dataclass
class Linha:
    id: int
    x0: float               # quem segura (ou a ponta livre)
    y0: float
    x1: float               # a pipa
    y1: float
    alfa: float
    dono: str               # "cursor" | "blip" | "solta" | "fade"


def curva(l: Linha) -> tuple[float, float]:
    """Ponto de controle da Bézier quadrática: o meio, puxado para baixo (a linha pende)."""
    d = math.hypot(l.x1 - l.x0, l.y1 - l.y0)
    return (l.x0 + l.x1) / 2, (l.y0 + l.y1) / 2 + LINHA_PENDE * d


def ponto(l: Linha, t: float) -> tuple[float, float]:
    cx, cy = curva(l)
    a, b, c = (1 - t) ** 2, 2 * (1 - t) * t, t * t
    return a * l.x0 + b * cx + c * l.x1, a * l.y0 + b * cy + c * l.y1


def perto(l: Linha, gx: float, gy: float, tol: float) -> bool:
    """O ponto está a até `tol` px da linha (amostrada em 16 trechos)?"""
    return dist_param(l, gx, gy)[0] <= tol


def dist_param(l: Linha, gx: float, gy: float) -> tuple[float, float]:
    """(distância, t) do ponto da linha mais perto de (gx, gy); t = 0 na mão, 1 na pipa."""
    melhor = (math.inf, 0.0)
    ax, ay = ponto(l, 0.0)
    for i in range(1, 17):
        t1 = i / 16
        bx, by = ponto(l, t1)
        vx, vy = bx - ax, by - ay
        n = vx * vx + vy * vy
        f = 0.0 if n == 0 else max(0.0, min(1.0, ((gx - ax) * vx + (gy - ay) * vy) / n))
        d = math.hypot(ax + f * vx - gx, ay + f * vy - gy)
        if d < melhor[0]:
            melhor = (d, (i - 1 + f) / 16)
        ax, ay = bx, by
    return melhor
