"""Chapéu na cabeça do Blip: molas de atraso e quique, sem Qt.

O chapéu fica para trás da aceleração do corpo (dy pela vertical, ang pela
horizontal), desliza para a frente quando o Blip dorme, e as antenas somem
embaixo dele (ou voltam, com um pouco de overshoot, sem chapéu).
"""
from __future__ import annotations

from .mola import Mola, mola_passo

DY_LIM = 1.2          # u
ANG_LIM = 0.35        # rad
GANHO_DY = 0.01       # u por (u/s²)
GANHO_ANG = 0.002     # rad por (u/s²)
DESLIZE_SONO = 0.25   # rad para a frente dormindo
POP = -0.6            # dy inicial ao vestir
SALTO_ANTENAS = 6.0   # velocidade inicial das antenas ao tirar
BOING_V = 9.0                          # clique na ponta da antena: estica e volta
AJEITA_DY_V, AJEITA_ANG_V = -3.0, 4.0   # ajeitar: sobe um pouco e gira (a mola assenta)


def _lim(x: float, m: float) -> float:
    return max(-m, min(m, x))


class ChapeuCabeca:
    def __init__(self) -> None:
        self.modelo = ""
        self.lugar = "fora"
        self._dy = Mola()
        self._ang = Mola()
        self._antenas = Mola(x=1.0)

    def vestir(self, modelo: str, pop: bool = True) -> None:
        """Na cabeça: com um pop, ou (sem pop) já assentado e com as antenas escondidas."""
        self.modelo = modelo
        self.lugar = "cabeca"
        self._dy.x, self._dy.v = (POP if pop else 0.0), 0.0
        if not pop:
            self._antenas.x, self._antenas.v = 0.0, 0.0

    def tirar(self) -> str:
        modelo = self.modelo
        self.lugar = "fora"
        self._antenas.v = SALTO_ANTENAS
        return modelo

    def para_mao(self) -> None:
        """Da cabeça para a mão (o tirado continua fora)."""
        if self.modelo and self.lugar != "fora":
            self.lugar = "mao"

    def para_cabeca(self) -> None:
        """Da mão de volta para a cabeça (o tirado continua fora)."""
        if self.modelo and self.lugar != "fora":
            self.lugar = "cabeca"

    def boing(self) -> None:
        """Clique na ponta da antena: ela estica e volta (só sem chapéu; com ele, estão escondidas)."""
        if self.lugar != "cabeca":
            self._antenas.v += BOING_V

    def ajeitar(self, lado: float) -> None:
        """A mão ajeitou: o chapéu sobe um pouco, gira para o `lado` e a mola assenta."""
        if self.lugar == "cabeca":
            self._dy.v += AJEITA_DY_V
            self._ang.v += AJEITA_ANG_V * (1.0 if lado >= 0 else -1.0)

    def passo(self, dt: float, ay_u: float, ax_u: float, dormindo: bool) -> None:
        na_cabeca = self.lugar == "cabeca"
        alvo_dy = _lim(-ay_u * GANHO_DY, DY_LIM) if na_cabeca else 0.0
        alvo_ang = 0.0
        if na_cabeca:
            alvo_ang = _lim(-ax_u * GANHO_ANG + (DESLIZE_SONO if dormindo else 0.0),
                            ANG_LIM)
        mola_passo(self._dy, alvo_dy, dt, 4.0, 0.35)
        mola_passo(self._ang, alvo_ang, dt, 3.0, 0.4)
        self._dy.x = _lim(self._dy.x, DY_LIM)
        self._ang.x = _lim(self._ang.x, ANG_LIM)
        mola_passo(self._antenas, 0.0 if na_cabeca else 1.0, dt, 6.0, 0.3)

    def campos(self) -> dict:
        return {
            "chapeu": "" if self.lugar == "fora" else self.modelo,
            "chapeu_lugar": self.lugar,
            "chapeu_dy": self._dy.x,
            "chapeu_ang": self._ang.x,
            "antenas": self._antenas.x,
        }
