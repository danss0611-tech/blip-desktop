"""Movimento: quando o Blip pode sair do lugar e quanto, por hora.

Dois pedaços, no espírito do `folego.py` (que faz o mesmo com as falas):

- **foco**: tecla ou mouse nos últimos `FOCO_S` segundos quer dizer que a pessoa está no meio
  de algo. Aí ele só faz gestos no lugar (quem decide é o diretor);
- **orçamento**: cada evento tem um tipo de movimento. `fica` (no lugar) pode sempre; `anda`
  (sai do lugar pelo chão ou num pulinho) e `cruza` (atravessa a tela ou sai dela) têm um teto
  de começos por hora, que depende da agitação. Janela deslizante de 1 h, como a cota de atos.

Python puro: nada de Qt.
"""
from __future__ import annotations

from collections import deque

FOCO_S = 10.0
HORA_S = 3600.0
ORCAMENTO_HORA = {"anda": {"calmo": 4, "normal": 8, "agitado": 15},
                  "cruza": {"calmo": 1, "normal": 3, "agitado": 6}}
MINIMO_ECONOMIA = {"anda": 1, "cruza": 0}     # na bateria: metade do teto, mas não menos que isso


def em_foco(livre_s: float) -> bool:
    """livre_s = segundos sem tecla nem mouse (o menor entre o mouse parado e o ocioso do
    Windows). Sem leitura do Windows o ocioso é infinito e quem manda é só o mouse."""
    return livre_s < FOCO_S


class Orcamento:
    def __init__(self):
        self._gastos: dict[str, deque[float]] = {m: deque() for m in ORCAMENTO_HORA}

    def teto(self, mov: str, agitacao: str, economia: bool = False) -> int:
        tabela = ORCAMENTO_HORA[mov]
        n = tabela.get(agitacao, tabela["normal"])
        if economia:
            n = max(MINIMO_ECONOMIA[mov], n // 2)
        return n

    def _na_hora(self, mov: str, agora: float) -> int:
        g = self._gastos[mov]
        while g and agora - g[0] >= HORA_S:
            g.popleft()
        return len(g)

    def restante(self, mov: str, agora: float, agitacao: str, economia: bool = False) -> int:
        if mov not in self._gastos:
            return 1 << 30
        return max(0, self.teto(mov, agitacao, economia) - self._na_hora(mov, agora))

    def pode(self, mov: str, agora: float, agitacao: str, economia: bool = False) -> bool:
        return mov not in self._gastos or self.restante(mov, agora, agitacao, economia) > 0

    def gastar(self, mov: str, agora: float) -> None:
        """`fica` não gasta."""
        if mov in self._gastos:
            self._gastos[mov].append(agora)
