"""A linha da pipa: de quem segura (a mão do Blip, o cursor ou a ponta solta) até a pipa.
Python puro; a janela da linha só desenha e repassa o clique."""
from __future__ import annotations

import math
from dataclasses import dataclass

LINHA_FADE_S = 0.5          # a linha largada (ou o pedaço cortado) some nesse tempo
LINHA_PENDE = 0.12          # quanto a linha pende, em fração do comprimento


@dataclass
class Linha:
    id: int
    x0: float               # quem segura (ou a ponta livre)
    y0: float
    x1: float               # a pipa
    y1: float
    alfa: float
    dono: str               # "cursor" | "blip" | "solta" | "fade"


def curva(l: Linha) -> tuple[float, float]:
    """Ponto de controle da Bézier quadrática: o meio, puxado para baixo (a linha pende)."""
    d = math.hypot(l.x1 - l.x0, l.y1 - l.y0)
    return (l.x0 + l.x1) / 2, (l.y0 + l.y1) / 2 + LINHA_PENDE * d


def ponto(l: Linha, t: float) -> tuple[float, float]:
    cx, cy = curva(l)
    a, b, c = (1 - t) ** 2, 2 * (1 - t) * t, t * t
    return a * l.x0 + b * cx + c * l.x1, a * l.y0 + b * cy + c * l.y1


def perto(l: Linha, gx: float, gy: float, tol: float) -> bool:
    """O ponto está a até `tol` px da linha (amostrada em 16 trechos)?"""
    return dist_param(l, gx, gy)[0] <= tol


def dist_param(l: Linha, gx: float, gy: float) -> tuple[float, float]:
    """(distância, t) do ponto da linha mais perto de (gx, gy); t = 0 na mão, 1 na pipa."""
    melhor = (math.inf, 0.0)
    ax, ay = ponto(l, 0.0)
    for i in range(1, 17):
        t1 = i / 16
        bx, by = ponto(l, t1)
        vx, vy = bx - ax, by - ay
        n = vx * vx + vy * vy
        f = 0.0 if n == 0 else max(0.0, min(1.0, ((gx - ax) * vx + (gy - ay) * vy) / n))
        d = math.hypot(ax + f * vx - gx, ay + f * vy - gy)
        if d < melhor[0]:
            melhor = (d, (i - 1 + f) / 16)
        ax, ay = bx, by
    return melhor


class LinhasPipa:
    """As linhas de todas as pipas: uma viva por pipa com a linha na mão de alguém (o Blip, o
    cursor ou a ponta solta) e os pedaços largados ou cortados sumindo. `passo` lê os objetos
    soltos; a janela da linha recebe `copias()`."""

    def __init__(self):
        self._vivas: dict[int, Linha] = {}          # pipa (id do solto) -> a linha
        self._fade: list[Linha] = []                # largadas ou cortadas, sumindo
        self._id = 0

    @property
    def vazio(self) -> bool:
        return not self._vivas and not self._fade

    def tem(self, ident: int) -> bool:
        return ident in self._vivas

    def dono(self, ident: int) -> str | None:
        l = self._vivas.get(ident)
        return None if l is None else l.dono

    def da_linha(self, lid: int) -> int | None:
        """A pipa (id do solto) presa à linha viva `lid`."""
        return next((i for i, l in self._vivas.items() if l.id == lid), None)

    def copias(self) -> list[Linha]:
        return [Linha(**vars(l)) for l in (*self._vivas.values(), *self._fade)]

    def passo(self, dt: float, soltos: dict, pipa_do_blip: int | None, e_pipa) -> None:
        """Uma linha para cada pipa com a linha na mão de alguém; a largada vira fade."""
        for l in self._fade:
            l.alfa -= dt / LINHA_FADE_S
        self._fade = [l for l in self._fade if l.alfa > 0]
        for ident in list(self._vivas):
            s = soltos.get(ident)
            o = None if s is None else s.obj
            if o is not None and s.sumindo and o.segura is not None:
                o.soltar_linha()                        # guardaram voando: a linha some junto
            if o is None or (o.segura is None and (s.sumindo or o.ponta_solta is None)):
                l = self._vivas.pop(ident)
                l.dono = "fade"
                self._fade.append(l)
        for ident, s in soltos.items():
            o = s.obj
            if not e_pipa(o) or s.sumindo:
                continue
            mao = o.segura if o.segura is not None else o.ponta_solta
            if mao is None:
                continue
            l = self._vivas.get(ident)
            if l is None:
                self._id += 1
                l = self._vivas[ident] = Linha(self._id, 0, 0, 0, 0, 1.0, "cursor")
            l.x0, l.y0 = mao
            l.x1, l.y1 = o.x, o.y
            if o.segura is None:
                l.dono = "solta"
            else:
                l.dono = "blip" if ident == pipa_do_blip else "cursor"

    def cortar(self, ident: int, gx: float, gy: float) -> tuple[float, float]:
        """Corta a linha viva onde clicaram: o pedaço da mão vira fade, a viva fica solta no
        corte. Devolve o ponto do corte."""
        l = self._vivas[ident]
        _, t = dist_param(l, gx, gy)
        cx, cy = ponto(l, t)
        self._id += 1
        self._fade.append(Linha(self._id, l.x0, l.y0, cx, cy, 1.0, "fade"))
        l.x0, l.y0, l.dono = cx, cy, "solta"
        return cx, cy

    def agarrar(self, ident: int, gx: float, gy: float) -> None:
        """O cursor pegou a ponta solta."""
        l = self._vivas[ident]
        l.x0, l.y0, l.dono = gx, gy, "cursor"
