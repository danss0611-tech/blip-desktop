"""Mola: oscilador amortecido (porte de molaPasso, mascote_regras.cpp).

amort < 1 passa do alvo e volta (antecipação e acomodação de graça); 1 chega
sem passar. Estável para qualquer dt: quebra em passinhos de no máximo 20 ms e
corta dt acima de 0,1 s.
"""
from __future__ import annotations

import math
from dataclasses import dataclass

DOIS_PI = 2 * math.pi


@dataclass
class Mola:
    x: float = 0.0
    v: float = 0.0


def mola_passo(m: Mola, alvo: float, dt: float, freq_hz: float, amort: float) -> None:
    if dt <= 0:
        return
    dt = min(dt, 0.1)
    n = math.ceil(dt / 0.02)
    h = dt / n
    w = DOIS_PI * freq_hz
    for _ in range(n):            # Euler semi-implícito
        m.v += (-w * w * (m.x - alvo) - 2 * amort * w * m.v) * h
        m.x += m.v * h


def mola_parada(m: Mola, alvo: float) -> bool:
    return abs(m.x - alvo) < 0.01 and abs(m.v) < 0.05
