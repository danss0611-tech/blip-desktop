"""A caixa de papelão da abertura do app.

Cai do alto da tela até o chão, quica, fica quieta, começa a se mexer aos
MEXER_S e abre sozinha aos ABRIR_S (ou antes, se clicarem nela), soltando o
isopor rosa e o Blip. Depois de aberta some devagar com o isopor.

`segura=True` (a primeira vez, primeira_vez.py): ele está desligado lá dentro, então a caixa
não se mexe, abre sozinha aos ABRIR_SEGURA_S (ou no clique) e fica aberta com ele dentro
(`com_blip`) até `soltar()`; aí some como a de sempre.
Só lógica (sem Qt): x é o centro da caixa, y a base (no chão); medidas em px.
"""
from __future__ import annotations

import math
import random
from dataclasses import dataclass

MEXER_S, ABRIR_S = 2.0, 7.0          # desde que o app abriu
ABRIR_SEGURA_S = 3.0                 # a da primeira vez: abre sem se mexer
LARGURA, ALTURA = 1.3, 1.0           # em lados do Blip
GRAVIDADE = 2600.0                   # px/s² (× k)
QUIQUE = 0.28                        # quanto da velocidade volta no quique
ABAS_S = 0.32                        # abas se abrindo
FLOCOS = 26
SUMIR_EM, SUMIR_S = 3.2, 1.0         # depois de aberta: espera, depois some
CORES_ISOPOR = ((255, 182, 206), (250, 150, 188), (255, 208, 224))


@dataclass
class Floco:
    x: float
    y: float
    vx: float
    vy: float
    ang: float
    giro: float
    cor: int
    no_chao: bool = False


class Caixa:
    def __init__(self, x: float, chao: float, topo: float, lado: float, rng: random.Random | None = None,
                 segura: bool = False):
        self.lado = float(lado)
        self.k = self.lado / 64.0
        self.w, self.h = LARGURA * self.lado, ALTURA * self.lado
        self.x, self.chao = float(x), float(chao)
        self.y = float(topo)                 # base da caixa: começa acima do topo
        self.vy = 0.0
        self.t = 0.0
        self.assentada = False
        self.aberta = False
        self._abrir_pedido = False
        self.abas = 0.0                      # 0 fechada .. 1 aberta
        self._desde_aberta = 0.0
        self.alfa = 1.0
        self.flocos: list[Floco] = []
        self._rng = rng or random.Random()
        self.segura = segura
        self._solta = not segura

    # ------------------------------------------------------------ consultas
    @property
    def acabou(self) -> bool:
        return self.aberta and self.alfa <= 0.0

    @property
    def com_blip(self) -> bool:
        """Aberta, segurando ele dentro (a primeira vez)."""
        return self.aberta and not self._solta

    @property
    def parada(self) -> bool:
        """Segurando ele, com as abas abertas e o isopor no chão: nada nela se mexe."""
        return self.com_blip and self.abas >= 1.0 and all(f.no_chao for f in self.flocos)

    def angulo(self) -> float:
        """Balanço (rad) em volta da base enquanto ele se mexe lá dentro."""
        if self.segura or not self.assentada or self.aberta or self.t < MEXER_S:
            return 0.0
        fase = (self.t - MEXER_S) % 1.3              # surtos de mexida
        if fase > 0.55:
            return 0.0
        forca = 0.05 + 0.05 * min(1.0, (self.t - MEXER_S) / (ABRIR_S - MEXER_S))
        return forca * math.sin(fase * 34.0) * math.sin(math.pi * fase / 0.55)

    def pulinho(self) -> float:
        """Quanto (px) a caixa sobe num surto de mexida."""
        a = abs(self.angulo())
        return a * self.lado * 0.6

    def acerta(self, gx: float, gy: float) -> bool:
        return abs(gx - self.x) <= self.w / 2 and self.y - self.h <= gy <= self.y

    # ------------------------------------------------------------ ações
    def abrir(self) -> None:
        """Clique (ou o tempo): abre assim que estiver no chão."""
        if not self.aberta:
            self._abrir_pedido = True

    def soltar(self) -> None:
        """Ele saiu (a primeira vez): a caixa some como a de sempre."""
        if not self._solta:
            self._solta, self._desde_aberta = True, 0.0

    def passo(self, dt: float) -> bool:
        """Avança; True no quadro em que a caixa abre (o Blip sai)."""
        self.t += dt
        abriu = False
        if not self.assentada:
            self.vy += GRAVIDADE * self.k * dt
            self.y += self.vy * dt
            if self.y >= self.chao:
                self.y = self.chao
                if self.vy > 300 * self.k:
                    self.vy = -self.vy * QUIQUE
                else:
                    self.vy, self.assentada = 0.0, True
        elif not self.aberta and (self._abrir_pedido or self.t >= (ABRIR_SEGURA_S if self.segura else ABRIR_S)):
            self.aberta = abriu = True
            self._soltar_isopor()
        if self.aberta:
            self.abas = min(1.0, self.abas + dt / ABAS_S)
            if self._solta:
                self._desde_aberta += dt
            if self._desde_aberta > SUMIR_EM:
                self.alfa = max(0.0, 1.0 - (self._desde_aberta - SUMIR_EM) / SUMIR_S)
        self._isopor_passo(dt)
        return abriu

    def _soltar_isopor(self) -> None:
        r, k = self._rng, self.k
        topo = self.y - self.h
        for _ in range(FLOCOS):
            self.flocos.append(Floco(
                x=self.x + r.uniform(-0.35, 0.35) * self.w, y=topo + r.uniform(-4, 4) * k,
                vx=r.uniform(-280, 280) * k, vy=-r.uniform(380, 820) * k,
                ang=r.uniform(0, math.tau), giro=r.uniform(-12, 12), cor=r.randrange(len(CORES_ISOPOR))))

    def _isopor_passo(self, dt: float) -> None:
        g = GRAVIDADE * self.k * 0.8
        for f in self.flocos:
            if f.no_chao:
                continue
            f.vy += g * dt
            f.vx *= 1.0 - 0.6 * dt
            f.x += f.vx * dt
            f.y += f.vy * dt
            f.ang += f.giro * dt
            if f.y >= self.chao - 2 * self.k and f.vy > 0:
                f.y, f.no_chao = self.chao - 2 * self.k, True
