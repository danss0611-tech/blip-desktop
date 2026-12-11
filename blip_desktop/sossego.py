"""Sossego: "Sossegar por 1 hora", da bandeja.

Ligado, o Blip fica como numa reunião (nada começa sozinho, nada é dito sozinho), mas o que a
pessoa provoca (clique, arrasto, inventário) continua valendo. Ele respira, pisca e olha.
Quando vence, volta sem fala: o fim do sossego não é motivo para chamar atenção. Não vai para
a config (fechar e abrir o Blip zera).

Python puro: um sistema com `passo(agora)` que devolve "acabou" uma vez, quando vence.
"""
from __future__ import annotations

DURACAO_S = 3600.0


class Sossego:
    def __init__(self):
        self._ate: float | None = None

    def ligar(self, agora: float, duracao_s: float = DURACAO_S) -> None:
        self._ate = agora + duracao_s

    def desligar(self) -> None:
        """A pessoa desligou: sem aviso de fim."""
        self._ate = None

    def ativo(self, agora: float) -> bool:
        return self._ate is not None and agora < self._ate

    def restante(self, agora: float) -> float:
        return max(0.0, self._ate - agora) if self._ate is not None else 0.0

    def passo(self, agora: float) -> str | None:
        if self._ate is not None and agora >= self._ate:
            self._ate = None
            return "acabou"
        return None
