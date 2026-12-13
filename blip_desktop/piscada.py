"""Piscada lenta (A2 do ideias.md): com o cursor parado perto dele, de vez em quando ele
fecha os olhos bem devagar e abre de novo. Só os olhos: sem fala, sem andar; vale em foco.

O sorteio é próprio, tirado do estado do rng compartilhado sem gastá-lo (como a respiração do
animador): o diretor, as cenas e as falas seguem a mesma sequência com ou sem ela.

Python puro. Um sistema com `passo(...)` que devolve True quando é hora de piscar.
"""
from __future__ import annotations

import random

PARADO_S = 3.0          # o cursor parado perto há pelo menos isso
MEDIA_S = 40.0          # enquanto perto e parado, em média uma a cada isso
RECARGA_S = 25.0        # entre duas
_MISTURA = 0x5BD1E995   # separa a semente da dela da semente da respiração


class PiscadaLenta:
    def __init__(self, rng: random.Random):
        self._rng = random.Random(hash(rng.getstate()[1]) ^ _MISTURA)
        self.ligada = True
        self._perto_s = 0.0
        self._pode = 0.0

    def passo(self, dt: float, agora: float, perto_parado: bool, livre: bool,
              vezes: float = 1.0) -> bool:
        """`perto_parado`: o cursor está perto e não mexeu; `livre`: acordado, sem cena, sem
        fala e sem botão apertado; `vezes`: multiplica a chance (o vínculo "apegado" pisca mais)."""
        if not (self.ligada and perto_parado):
            self._perto_s = 0.0
            return False
        self._perto_s += dt
        if self._perto_s < PARADO_S or agora < self._pode or not livre:
            return False
        if self._rng.random() < dt * vezes / MEDIA_S:
            self._pode = agora + RECARGA_S
            return True
        return False
