"""Manchas de tinta na tela: a bomba estoura e deixa uma; ela fica parada uns segundos e some num
fade. No máximo três ao mesmo tempo. Python puro (a janela de cada uma só desenha).
"""
from __future__ import annotations

from dataclasses import dataclass

MANCHA_S = 6.0              # parada
MANCHA_FADE_S = 1.0         # sumindo
MANCHAS_MAX = 3
MANCHA_RAIO = 1.1           # em lados do Blip
N_CORES = 5                 # a paleta fica no desenho


@dataclass
class Mancha:
    id: int
    x: float
    y: float
    cor: int
    semente: int
    idade: float = 0.0

    @property
    def alfa(self) -> float:
        if self.idade <= MANCHA_S:
            return 1.0
        return max(0.0, 1.0 - (self.idade - MANCHA_S) / MANCHA_FADE_S)


class Manchas:
    def __init__(self):
        self._lista: list[Mancha] = []
        self._prox = 0

    def nova(self, x: float, y: float, cor: int, semente: int) -> Mancha:
        self._prox += 1
        m = Mancha(self._prox, float(x), float(y), int(cor) % N_CORES, int(semente))
        self._lista.append(m)
        del self._lista[:-MANCHAS_MAX]
        return m

    def passo(self, dt: float) -> None:
        for m in self._lista:
            m.idade += dt
        self._lista = [m for m in self._lista if m.alfa > 0.0]

    def lista(self) -> list[Mancha]:
        return list(self._lista)

    @property
    def repouso(self) -> bool:
        """Nenhuma está no fade (as paradas não pedem quadros)."""
        return all(m.idade <= MANCHA_S for m in self._lista)
