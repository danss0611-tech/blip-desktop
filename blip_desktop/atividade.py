"""Atividade: há quanto tempo a pessoa não toca em nada (teclado ou mouse).

O Windows diz só isso (`GetLastInputInfo`: o horário da última tecla ou movimento, nunca qual
tecla). Serve para ele não dormir com você digitando com o mouse parado, e acordar quando
você volta a digitar. Python puro: o app lê ~1×/s e chama `definir_ocioso`.
"""
from __future__ import annotations

ENTRADA_FOLGA_S = 0.5      # leitura caiu mais que isso: houve tecla/mouse desde a anterior


class Atividade:
    def __init__(self):
        self.ocioso = float("inf")          # sem leitura (testes, fora do Windows): não conta
        self._entrada = False

    def definir_ocioso(self, segundos: float | None) -> None:
        if segundos is None:
            return
        segundos = max(0.0, float(segundos))
        if self.ocioso != float("inf") and segundos < self.ocioso - ENTRADA_FOLGA_S:
            self._entrada = True
        self.ocioso = segundos

    def passo(self, dt: float) -> None:
        self.ocioso += dt

    def consumir_entrada(self) -> bool:
        e, self._entrada = self._entrada, False
        return e
