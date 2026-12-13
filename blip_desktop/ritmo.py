"""Ritmo da pessoa (Task 3 do plano de continuidade): ele repara quando ela volta de uma pausa
longa ou do almoço, e em horas seguidas de foco. Nunca cobra, nunca interrompe.

Avisos de `passo(...)`:
- `voltou_pausa`: voltou depois de ≥ 15 min sem tocar em nada (e ele não dormiu um sono longo
  nesse tempo). Vira um olhar com a cara do vínculo; fala só às vezes.
- `voltou_almoco`: voltou entre 12h e 15h depois de ≥ 30 min fora, uma vez por dia (no lugar
  do `voltou_pausa`).
- `muito_foco`: ≥ 90 min de foco quase contínuo (paradas de menos de 2 min não quebram); sai
  **na próxima pausa** (nunca em foco), uma vez por estirão. Ele espreguiça junto, sem fala.

Mais `reencontro_dias(dias_fora)`: a abertura depois de alguns dias fora troca a fala da
entrada pela de reencontro (14+ dias: a caixa do correio já fala).

Privacidade (§2): usa só o "tempo sem tocar em nada" e a hora, que já são lidos.
Python puro, sem relógio: `agora`, a hora e o dia chegam de fora.
"""
from __future__ import annotations

from .memoria import SONO_LONGO_S

AUSENTE_S = 15 * 60.0          # fora pelo menos isso: reencontro
ALMOCO_S = 30 * 60.0           # fora pelo menos isso, na faixa: almoço
ALMOCO_H = (12, 15)            # de 12h (inclusive) a 15h (exclusive)
VOLTOU_S = 2.0                 # o "sem tocar" caiu abaixo disso: voltou
FOCO_LONGO_S = 90 * 60.0       # foco quase contínuo
QUEBRA_FOCO_S = 120.0          # parado mais que isso: o foco recomeça do zero
DIAS_FORA_MIN = 3              # abriu depois de tantos dias: fala de reencontro
DIAS_FORA_CAIXA = 14           # daqui para cima é a caixa do correio (entradas.CORREIO_DIAS)


def reencontro_dias(dias_fora: int) -> bool:
    return DIAS_FORA_MIN <= dias_fora < DIAS_FORA_CAIXA


class Ritmo:
    def __init__(self):
        self._t: float | None = None
        self._livre_ant = 0.0
        self._dormiu_s = 0.0           # quanto dormiu desde que a pessoa saiu
        self._almoco_dia: int | None = None
        self._foco_s = 0.0
        self._foco_pendente = False

    def passo(self, agora: float, livre_s: float, hora: int, dia: int, dormindo: bool,
              pausa: bool) -> list[str]:
        """`livre_s`: segundos sem tecla nem mouse; `dormindo`: ele está dormindo; `pausa`: a
        pessoa parou (o `Comportamento.pausa`)."""
        dt = 0.0 if self._t is None else max(0.0, agora - self._t)
        self._t = agora
        avisos: list[str] = []
        fora = self._livre_ant
        if livre_s < VOLTOU_S <= fora:                         # voltou agora
            if fora >= ALMOCO_S and ALMOCO_H[0] <= hora < ALMOCO_H[1] and self._almoco_dia != dia:
                self._almoco_dia = dia
                avisos.append("voltou_almoco")
            elif fora >= AUSENTE_S and self._dormiu_s < SONO_LONGO_S:
                avisos.append("voltou_pausa")
            self._dormiu_s = 0.0
        elif livre_s >= VOLTOU_S and dormindo:
            self._dormiu_s += dt
        if livre_s < VOLTOU_S:
            self._dormiu_s = 0.0
        self._livre_ant = livre_s
        # foco longo
        if livre_s >= QUEBRA_FOCO_S:
            self._foco_s, self._foco_pendente = 0.0, False
        else:
            self._foco_s += dt
            if self._foco_s >= FOCO_LONGO_S:
                self._foco_pendente = True
        if self._foco_pendente and pausa:
            self._foco_s, self._foco_pendente = 0.0, False
            avisos.append("muito_foco")
        return avisos
