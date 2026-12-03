"""Comportamento do Blip no desktop: máquina de estados pura (sem Qt)."""
from __future__ import annotations

import random
from dataclasses import dataclass
from enum import Enum

from .falas import Fala, Sorteador

SONO_APOS = 120.0          # s sem mexer o mouse
RAIO_ATENTO = 150.0        # px
RAIO_SURPRESO = 70.0
FALA_DURA = 5.0
CARINHO_DURA = 2.0
VELOCIDADE = 60.0          # px/s no passeio
QUEDA = 900.0              # px/s ao soltar no ar
INTERVALO_FALA = {"pouco": 180.0, "normal": 90.0, "muito": 40.0}
ALCANCE_OLHAR = 300.0      # px até o olhar chegar ao máximo


class Estado(Enum):
    OCIOSO = "ocioso"
    PASSEANDO = "passeando"
    DORMINDO = "dormindo"
    ATENTO = "atento"
    CARINHO = "carinho"
    ARRASTADO = "arrastado"


@dataclass
class Pose:
    estado: Estado
    x: float
    y: float
    olhar: tuple[float, float]
    humor: str
    virado: int
    piscando: bool
    fala: Fala | None


def _limitar(v: float, lo: float, hi: float) -> float:
    return max(lo, min(hi, v))


class Comportamento:
    def __init__(self, tela: tuple[int, int, int, int], tamanho: int,
                 falas: list[Fala], rng: random.Random | None = None):
        self._rng = rng or random.Random()
        self._sorteador = Sorteador(falas, rng=self._rng)
        self._tamanho = tamanho
        self._tela = tela
        self._estado = Estado.OCIOSO
        self._x = tela[0] + (tela[2] - tamanho) / 2
        self._y = self._chao()
        self._mouse: tuple[int, int] | None = None
        self._parado = 0.0
        self._silenciado = False
        self._freq = "normal"
        self._carinho = 0.0
        self._fala: Fala | None = None
        self._fala_resta = 0.0
        self._prox_fala = self._sortear_intervalo()
        self._alvo_x: float | None = None
        self._prox_passeio = self._rng.uniform(8, 20)
        self._virado = 0
        self._pisca_em = self._rng.uniform(2, 6)
        self._pisca_resta = 0.0

    # --- geometria -------------------------------------------------
    def _chao(self) -> float:
        return self._tela[1] + self._tela[3] - self._tamanho

    def _limites_x(self) -> tuple[float, float]:
        return self._tela[0], self._tela[0] + self._tela[2] - self._tamanho

    def _prender(self) -> None:
        lo, hi = self._limites_x()
        self._x = _limitar(self._x, lo, hi)
        self._y = _limitar(self._y, self._tela[1], self._chao())

    def definir_tela(self, tela: tuple[int, int, int, int]) -> None:
        self._tela = tela
        self._prender()
        if self._estado != Estado.ARRASTADO:
            self._y = self._chao()
        self._alvo_x = None if self._alvo_x is None else _limitar(self._alvo_x, *self._limites_x())

    # --- configuração ---------------------------------------------
    def silenciar(self, sim: bool) -> None:
        self._silenciado = sim
        if sim:
            self._fala = None

    def definir_frequencia(self, nivel: str) -> None:
        if nivel in INTERVALO_FALA:
            self._freq = nivel
            self._prox_fala = self._sortear_intervalo()

    def _sortear_intervalo(self) -> float:
        base = INTERVALO_FALA[getattr(self, "_freq", "normal")]
        return base * self._rng.uniform(0.75, 1.25)

    # --- eventos --------------------------------------------------
    def clicar(self) -> None:
        if self._estado == Estado.ARRASTADO:
            return
        self._estado = Estado.CARINHO
        self._carinho = CARINHO_DURA
        self._alvo_x = None
        self._parado = 0.0

    def comecar_arrasto(self) -> None:
        self._estado = Estado.ARRASTADO
        self._alvo_x = None
        self._parado = 0.0

    def arrastar_para(self, x: float, y: float) -> None:
        if self._estado != Estado.ARRASTADO:
            return
        self._x, self._y = x, y
        self._prender()

    def soltar(self) -> None:
        if self._estado == Estado.ARRASTADO:
            self._estado = Estado.OCIOSO
            self._parado = 0.0

    # --- tick -----------------------------------------------------
    def tick(self, dt: float, mouse: tuple[int, int]) -> Pose:
        mexeu = self._mouse is not None and mouse != self._mouse
        self._mouse = mouse
        if mexeu:
            self._parado = 0.0
            if self._estado == Estado.DORMINDO:
                self._estado = Estado.OCIOSO
        else:
            self._parado += dt

        cx, cy = self._x + self._tamanho / 2, self._y + self._tamanho / 2
        dist = ((mouse[0] - cx) ** 2 + (mouse[1] - cy) ** 2) ** 0.5

        if self._estado == Estado.CARINHO:
            self._carinho -= dt
            if self._carinho <= 0:
                self._estado = Estado.OCIOSO
        elif self._estado == Estado.ARRASTADO:
            pass
        elif self._estado != Estado.DORMINDO and self._parado >= SONO_APOS:
            self._estado = Estado.DORMINDO
            self._alvo_x = None
            self._fala = None
        elif self._estado in (Estado.OCIOSO, Estado.ATENTO):
            self._estado = Estado.ATENTO if dist < RAIO_ATENTO else Estado.OCIOSO

        if self._estado in (Estado.OCIOSO, Estado.PASSEANDO):
            self._passeio(dt)
        if self._estado not in (Estado.ARRASTADO,) and self._y < self._chao():
            self._y = min(self._chao(), self._y + QUEDA * dt)

        self._falar(dt)
        self._piscar(dt)

        dx = _limitar((mouse[0] - cx) / ALCANCE_OLHAR, -1.0, 1.0)
        dy = _limitar((mouse[1] - cy) / ALCANCE_OLHAR, -1.0, 1.0)
        if self._estado == Estado.DORMINDO:
            dx = dy = 0.0
        if self._estado in (Estado.ATENTO, Estado.CARINHO):
            self._virado = (dx > 0.15) - (dx < -0.15)
        elif self._estado != Estado.PASSEANDO:
            self._virado = 0

        return Pose(self._estado, self._x, self._y, (dx, dy), self._humor(dist),
                    self._virado, self._pisca_resta > 0 and self._estado != Estado.DORMINDO,
                    self._fala)

    def _humor(self, dist: float) -> str:
        if self._estado == Estado.DORMINDO:
            return "sonolento"
        if self._estado == Estado.CARINHO:
            return "coracao"
        if self._estado == Estado.PASSEANDO:
            return "feliz"
        if self._estado == Estado.ATENTO and dist < RAIO_SURPRESO:
            return "surpreso"
        return "normal"

    def _passeio(self, dt: float) -> None:
        if self._estado == Estado.PASSEANDO and self._alvo_x is not None:
            passo = VELOCIDADE * dt
            falta = self._alvo_x - self._x
            if abs(falta) <= passo:
                self._x = self._alvo_x
                self._alvo_x = None
                self._estado = Estado.OCIOSO
                self._prox_passeio = self._rng.uniform(8, 20)
            else:
                self._x += passo if falta > 0 else -passo
                self._virado = 1 if falta > 0 else -1
            return
        self._prox_passeio -= dt
        if self._prox_passeio <= 0:
            lo, hi = self._limites_x()
            self._alvo_x = self._rng.uniform(lo, hi)
            if abs(self._alvo_x - self._x) < 20:
                self._prox_passeio = 1.0
                self._alvo_x = None
            else:
                self._estado = Estado.PASSEANDO

    def _falar(self, dt: float) -> None:
        if self._fala is not None:
            self._fala_resta -= dt
            if self._fala_resta <= 0:
                self._fala = None
            return
        if self._silenciado or self._estado in (Estado.DORMINDO, Estado.ARRASTADO):
            return
        self._prox_fala -= dt
        if self._prox_fala <= 0:
            self._fala = self._sorteador.proxima()
            self._fala_resta = FALA_DURA
            self._prox_fala = self._sortear_intervalo()

    def _piscar(self, dt: float) -> None:
        if self._pisca_resta > 0:
            self._pisca_resta -= dt
            return
        self._pisca_em -= dt
        if self._pisca_em <= 0:
            self._pisca_resta = 0.12
            self._pisca_em = self._rng.uniform(2, 6)
