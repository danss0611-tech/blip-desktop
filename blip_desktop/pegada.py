"""Por onde a pessoa pegou o Blip (Python puro): pela cabeça (firme), pela ponta de uma antena
ou pela patinha (ele pende, ver `giro.Pendulo`).

Guarda a pega enquanto o botão está apertado, diz quando a fala do arrasto cabe (pendurado,
só depois que o corpo já pendeu como a fala conta: a regra 4.1 do CLAUDE.md) e monta os
campos girados do quadro (o ângulo, a antena ou a patinha na mão do mouse, a linha do chão
da sombra). O `Comportamento` só chama.
"""
from __future__ import annotations

from .giro import normal

FALA = {"cabeca": "arrastado", "antena": "pendurado_antena", "pe": "pendurado_pe"}
PENDEU = {"cabeca": 0.0, "antena": 0.3, "pe": 2.3}   # rad: o corpo pendeu isso, a fala cabe
CHAPEU_GIRO = 1.2                                    # rad: virado mais que isso, o chapéu cai


class Pegada:
    def __init__(self):
        self.tipo: str | None = None                 # "cabeca" | "antena" | "pe" | None (solto)
        self.lado = 0
        self._fala: str | None = None

    def pegar(self, tipo: str, lado: int, falar: bool) -> None:
        self.tipo, self.lado = tipo, lado
        self._fala = FALA[tipo] if falar else None

    def soltar(self) -> None:
        self.tipo, self._fala = None, None

    @property
    def maos_para_cima(self) -> bool:
        """Pela cabeça, as mãos sobem (como sempre); pela patinha, a outra mão pende para o
        chão (que é o "para cima" dele de ponta-cabeça). Pela antena, ficam em repouso."""
        return self.tipo in ("cabeca", "pe")

    def fala(self, ang: float) -> str | None:
        """O gatilho a dizer agora (uma vez por pega), quando o corpo já pendeu."""
        if self._fala is None or abs(normal(ang)) < PENDEU[self.tipo]:
            return None
        g, self._fala = self._fala, None
        return g

    def campos(self, ang: float, preso_u: tuple[float, float] | None, chao_u: float | None,
               maos) -> dict:
        """Os campos do `Quadro` que dependem do giro. `preso_u`: onde está a mão do mouse, em
        u do corpo (None: não está pendurado); `chao_u`: a linha do chão no quadro sem girar
        (None: no ar)."""
        c = {"angulo": ang, "chao_u": chao_u if ang else None}
        if preso_u is not None and self.tipo == "antena":
            c["presa"] = ("antena", self.lado, *preso_u)
        elif preso_u is not None and self.tipo == "pe":
            c["presa"] = ("pe", self.lado, *preso_u)
            esq, dir = maos
            c["maos"] = (preso_u, dir) if self.lado < 0 else (esq, preso_u)
        return c


def chapeu_cai(ang: float) -> bool:
    """Virado demais para o chapéu ficar na cabeça."""
    return abs(normal(ang)) > CHAPEU_GIRO
