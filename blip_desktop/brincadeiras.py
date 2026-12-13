"""Brinquedos (C1, C2 e C6 do ideias.md): o que a pessoa faz com o mouse em cima dele que não
é o clique de sempre. Tudo provocado por ela naquele instante, então fica fora do orçamento de
movimento (como o clique) e nada disso anda: é o corpo respondendo no lugar.

- **Cócegas:** o cursor passa por cima dele indo e voltando, sem botão. Ele treme feliz.
- **Rodinha:** girar a rodinha do mouse em cima dele balança as antenas para o lado do giro;
  rápido demais, ele fica tonto (a espiral).
- **Pontos secretos:** o clique curto na ponta da antena (o LED) faz "boing" e o LED acende;
  na patinha (a mão em repouso: ele não tem pé), ele dá um peteleco e fica feliz. O resto da
  cabeça é o cutucão de sempre.

Python puro. O `Comportamento` só repassa o cursor, a rodinha e o toque; as reações usam a
mesma interface que as cenas (`reagir`, `animador`, `chapeu`, `dizer`).
"""
from __future__ import annotations

import math
from collections import deque

from .rosto import BASE_U, CAB_BASE, CENTRO_X, MAO_R, MAO_REPOUSO_DX, Efeito, Humor, ponta_antena_u

# cócegas: trocas de sentido do cursor em cima dele
COCEGAS_TROCAS = 4            # idas e voltas que contam
COCEGAS_JANELA_S = 1.2        # dentro disso
COCEGAS_PASSO_PX = 3.0        # menos que isso entre dois quadros é tremida, não ida
COCEGAS_RECARGA_S = 20.0
COCEGAS_FALA = 3              # 1 em 3 vezes, uma fala (`cocegas`)
COCEGAS_S = 1.4               # quanto dura o riso

# rodinha
RODINHA_GRAUS = 22.0          # balanço das antenas por passo (graus/s de impulso na mola)
RODINHA_TONTO = 14            # passos dentro da janela: tonto
RODINHA_JANELA_S = 1.5
RODINHA_RECARGA_S = 30.0
TONTO_S = 2.5

# pontos secretos (em u do quadro)
ANTENA_RAIO_U = 2.6           # o LED tem 1,2 u; o alvo é um pouco maior (é pequeno na tela)
PATINHA_RAIO_U = MAO_R + 0.6
LED_ACESO_S = 0.8


def ponto_secreto(ux: float, uy: float, quadro) -> str | None:
    """"antena", "patinha" ou None para um clique em (ux, uy), em u do quadro."""
    if quadro is None:
        return None
    if quadro.antenas > 0.5 and quadro.helice <= 0:
        for s in (-1, 1):
            bal = quadro.balanco[0] if s < 0 else quadro.balanco[1]
            ax, ay = ponta_antena_u(quadro.rosto, bal, s, quadro.antenas)
            if math.hypot(ux - ax, uy - ay) <= ANTENA_RAIO_U:
                return "antena"
    if uy >= CAB_BASE - 0.5:
        for s in (-1, 1):
            px = CENTRO_X + s * MAO_REPOUSO_DX
            if abs(ux - px) <= PATINHA_RAIO_U and uy <= BASE_U + 1.0:
                return "patinha"
    return None


def na_antena(ux: float, uy: float, quadro) -> bool:
    return ponto_secreto(ux, uy, quadro) == "antena"


class Brincadeiras:
    def __init__(self):
        self._x: float | None = None
        self._sentido = 0
        self._trocas: deque[float] = deque()
        self._cocegas_pode = 0.0
        self._giros: deque[float] = deque()
        self._tonto_pode = 0.0

    # ------------------------------------------------------------ cócegas
    def cursor(self, ator, agora: float, x: float, em_cima: bool, pode: bool) -> str | None:
        """A cada quadro, com o cursor. `em_cima`: dentro da cabeça; `pode`: acordado, sem
        botão apertado e sem estar sendo arrastado. Devolve "cocegas" quando ri."""
        if not em_cima or not pode:
            self._x, self._sentido = None, 0
            self._trocas.clear()
            return None
        if self._x is not None:
            dx = x - self._x
            if abs(dx) >= COCEGAS_PASSO_PX:
                sentido = 1 if dx > 0 else -1
                if self._sentido and sentido != self._sentido:
                    self._trocas.append(agora)
                self._sentido = sentido
        self._x = x
        while self._trocas and agora - self._trocas[0] > COCEGAS_JANELA_S:
            self._trocas.popleft()
        if len(self._trocas) < COCEGAS_TROCAS or agora < self._cocegas_pode:
            return None
        self._trocas.clear()
        self._cocegas_pode = agora + COCEGAS_RECARGA_S
        ator.reagir(Humor.FELIZ, COCEGAS_S)
        ator.animador.efeito(Efeito.TREMOR, COCEGAS_S)
        if ator.rng.randrange(COCEGAS_FALA) == 0:
            ator.dizer("cocegas")
        return "cocegas"

    # ------------------------------------------------------------ rodinha
    def rodinha(self, ator, agora: float, passos: float, pode: bool) -> str | None:
        """Rodinha girada em cima dele (`passos`: + para cima, como o Qt manda / 120).
        Devolve "gira" ou "tonto"."""
        if not pode or passos == 0:
            return None
        ator.animador.girar_antenas(-RODINHA_GRAUS * passos)
        for _ in range(max(1, round(abs(passos)))):
            self._giros.append(agora)
        while self._giros and agora - self._giros[0] > RODINHA_JANELA_S:
            self._giros.popleft()
        if len(self._giros) >= RODINHA_TONTO and agora >= self._tonto_pode:
            self._giros.clear()
            self._tonto_pode = agora + RODINHA_RECARGA_S
            ator.reagir(Humor.ERRO, TONTO_S)
            ator.animador.efeito(Efeito.REVIRAR)
            return "tonto"
        return "gira"

    # ------------------------------------------------------------ pontos secretos
    def tocar(self, ator, ponto: str, ux: float) -> None:
        """Clique curto num ponto secreto (`ponto_secreto`), em `ux` (u do quadro)."""
        if ponto == "antena":
            ator.chapeu.boing()
            ator.animador.acender_led(LED_ACESO_S)
            ator.reagir(Humor.SURPRESO, 0.7)
        elif ponto == "patinha":
            lado = 1.0 if ux >= CENTRO_X else -1.0
            ator.animador.toque(lado)
            ator.reagir(Humor.FELIZ, 1.0)
