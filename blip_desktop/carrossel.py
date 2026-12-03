"""Carrossel do inventário: sempre 3 itens à vista, uma seta anda um item e a lista dá a
volta. Python puro (a janela só desenha o que ele diz).
"""
from __future__ import annotations

import math

DESLIZA_S = 0.15            # a troca desliza nesse tempo
LONGE_PX = 150.0            # × k: o mouse mais longe que isso da caixa fecha o inventário


class Carrossel:
    def __init__(self, n: int, visiveis: int = 3):
        self.n = max(1, int(n))
        self.visiveis = max(1, min(int(visiveis), self.n))
        self.inicio = 0
        self.desliza = 0.0          # em células: +1 = o conteúdo ainda está uma célula à direita

    def andar(self, passo: int) -> None:
        if self.n <= self.visiveis or passo == 0:
            return
        passo = 1 if passo > 0 else -1
        self.inicio = (self.inicio + passo) % self.n
        self.desliza = max(-1.0, min(1.0, self.desliza + passo))

    def indices(self) -> list[int]:
        return [(self.inicio + i) % self.n for i in range(self.visiveis)]

    @property
    def animando(self) -> bool:
        return self.desliza != 0.0

    def passo(self, dt: float) -> None:
        if self.desliza == 0.0:
            return
        anda = dt / DESLIZA_S
        if abs(self.desliza) <= anda:
            self.desliza = 0.0
        else:
            self.desliza -= math.copysign(anda, self.desliza)


def longe_demais(caixa: tuple[float, float, float, float], cx: float, cy: float, k: float) -> bool:
    """O cursor (cx, cy) está a mais de LONGE_PX × k do retângulo (x, y, w, h)?"""
    x, y, w, h = caixa
    dx = max(x - cx, 0.0, cx - (x + w))
    dy = max(y - cy, 0.0, cy - (y + h))
    return math.hypot(dx, dy) > LONGE_PX * k
