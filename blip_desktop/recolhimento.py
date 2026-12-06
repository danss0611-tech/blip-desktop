"""Recolhimento: em reunião, apresentação ou "Não incomodar", o Blip fica quieto.

Quieto = sem balão e sem cena chamativa (nada começa sozinho): ele só respira e olha de
canto. Entra na hora em que aparece um motivo e só sai depois de SAIDA_S sem nenhum (o
microfone liga e desliga entre uma fala e outra numa chamada).

Motivos, do que o app lê do Windows (só leitura, só sim/não):
- **microfone** / **camera**: algum programa usando agora;
- **apresentacao** / **nao_incomodar**: o estado de avisos do Windows;
- **reuniao**: um programa de reunião (Teams, Zoom...) na frente.

Python puro. Um sistema com `passo(dt)` que devolve um aviso de saída: "entrou", "saiu" ou
"saiu_reuniao" (saiu de uma reunião de verdade, longa: ele pode comentar).
"""
from __future__ import annotations

SAIDA_S = 20.0             # segue quieto este tempo depois que o último motivo some
MIN_REUNIAO_S = 120.0      # reunião mais curta que isso não rende comentário na saída
AVISOS_QUIETOS = ("apresentacao", "nao_incomodar")
DE_REUNIAO = ("microfone", "camera", "reuniao")


class Recolhimento:
    def __init__(self):
        self.ligado = True                      # opção da pessoa (desligado: nunca recolhe)
        self.quieto = False
        self._sinais = {"microfone": False, "camera": False, "aviso": None}
        self._app = False
        self._sem_motivo_s = 0.0
        self._quieto_s = 0.0
        self._foi_reuniao = False

    def definir_sinais(self, microfone: bool | None = None, camera: bool | None = None,
                       aviso: str | None = None) -> None:
        """Leitura do sistema (~1×/s). None = não deu para ler: fica o que era."""
        if microfone is not None:
            self._sinais["microfone"] = bool(microfone)
        if camera is not None:
            self._sinais["camera"] = bool(camera)
        if aviso is not None:
            self._sinais["aviso"] = aviso

    def definir_app(self, categoria: str | None) -> None:
        """Categoria do programa na frente (ocasioes.categoria_app)."""
        self._app = categoria == "reuniao"

    @property
    def motivo(self) -> str | None:
        if not self.ligado:
            return None
        if self._sinais["microfone"]:
            return "microfone"
        if self._sinais["camera"]:
            return "camera"
        if self._sinais["aviso"] in AVISOS_QUIETOS:
            return self._sinais["aviso"]
        if self._app:
            return "reuniao"
        return None

    def passo(self, dt: float) -> str | None:
        motivo = self.motivo
        if motivo is not None:
            self._sem_motivo_s = 0.0
            self._foi_reuniao = self._foi_reuniao or motivo in DE_REUNIAO
            if not self.quieto:
                self.quieto, self._quieto_s = True, 0.0
                return "entrou"
            self._quieto_s += dt
            return None
        if not self.quieto:
            return None
        self._quieto_s += dt
        self._sem_motivo_s += dt
        if self.ligado and self._sem_motivo_s < SAIDA_S:
            return None
        longa = self._foi_reuniao and self._quieto_s - self._sem_motivo_s >= MIN_REUNIAO_S
        self.quieto, self._foi_reuniao = False, False
        return "saiu_reuniao" if longa and self.ligado else "saiu"
