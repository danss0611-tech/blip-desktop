"""Os pincéis do guia de estilo em Qt (`docs/estilo-visual.md`, constantes em `estilo.py`).

Chapéus e adereços desenham com estes: a peça chapada com contorno por fora (`peca`), o
tom de sombra (`lua`, `sombrear`), a linha de dentro (`detalhe`) e o fio com borda escura
(`fio`). Tudo em u, na escala do pintor; a largura mínima de 1 px sai dessa escala.
"""
from __future__ import annotations

import math

from PySide6.QtCore import QPointF, QRectF, Qt
from PySide6.QtGui import QColor, QPainter, QPainterPath, QPen, QPolygonF, QTransform

from .estilo import COR_CONTORNO, LINHA, LINHA_DETALHE, linha, sombra

FIO_BORDA = 0.2          # a borda escura de cada lado do fio claro (1 px a 64 px)
FIO_BORDA_ALFA = 0.6     # sutil: o fio lê no branco sem virar risco preto
# o Qt aplaina as curvas nas operações de forma (unir, subtrair) com tolerância fixa nas
# unidades do caminho; em u (formas de 1 a 10) isso facetava: opera 16× maior e volta
PRECISAO = 16.0


def cor(rgb, alfa: float = 1.0) -> QColor:
    c = QColor(*rgb)
    c.setAlphaF(max(0.0, min(1.0, alfa)))
    return c


def caneta(rgb, largura: float, alfa: float = 1.0) -> QPen:
    return QPen(cor(rgb, alfa), largura, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap,
                Qt.PenJoinStyle.RoundJoin)


def lw(p: QPainter, largura: float = LINHA) -> float:
    """A largura em u na escala de agora do pintor, nunca abaixo de 1 px. Com escala
    diferente em x e y (skate girando, caixa amassando), vale o eixo maior: o traço não
    engorda quando a peça achata."""
    t = p.worldTransform()
    u = max(math.hypot(t.m11(), t.m12()), math.hypot(t.m21(), t.m22()))
    return linha(largura, u or 1.0)


def peca(p: QPainter, forma: QPainterPath, rgb, sombra_em: QPainterPath | None = None,
         contorno: bool = True, alfa: float = 1.0) -> None:
    """Uma peça chapada: contorno `LINHA` todo por fora (como o do corpo), a cor base e,
    se `sombra_em`, o tom de sombra nessa área (cortada pela forma)."""
    if contorno:
        p.setBrush(Qt.BrushStyle.NoBrush)
        p.setPen(caneta(COR_CONTORNO, 2 * lw(p), alfa))   # a metade de dentro some sob a cor
        p.drawPath(forma)
    p.setPen(Qt.PenStyle.NoPen)
    p.setBrush(cor(rgb, alfa))
    p.drawPath(forma)
    if sombra_em is not None:
        sombrear(p, forma, sombra_em, rgb, alfa)


def sombrear(p: QPainter, forma: QPainterPath, area: QPainterPath, rgb, alfa: float = 1.0) -> None:
    """O tom de sombra de `rgb` em `area`, sem sair de `forma`."""
    p.save()
    p.setClipPath(forma, Qt.ClipOperation.IntersectClip)
    p.setPen(Qt.PenStyle.NoPen)
    p.setBrush(cor(sombra(rgb), alfa))
    p.drawPath(area)
    p.restore()


def _escala(forma: QPainterPath, k: float) -> QPainterPath:
    return QTransform.fromScale(k, k).map(forma)


def unir(*formas: QPainterPath) -> QPainterPath:
    """A união das formas, sem facetar as curvas."""
    r = _escala(formas[0], PRECISAO)
    for f in formas[1:]:
        r = r.united(_escala(f, PRECISAO))
    return _escala(r, 1 / PRECISAO)


def lua(forma: QPainterPath, dx: float, dy: float) -> QPainterPath:
    """A borda de baixo e da direita: a forma menos ela mesma puxada para cima e a esquerda."""
    a = _escala(forma, PRECISAO)
    return _escala(a.subtracted(a.translated(-dx * PRECISAO, -dy * PRECISAO)), 1 / PRECISAO)


def detalhe(p: QPainter, caminho: QPainterPath, dentro: QPainterPath | None = None,
            rgb=COR_CONTORNO, alfa: float = 1.0) -> None:
    """Linha de dentro (costura, dobra): `LINHA_DETALHE`; com `dentro`, não sai da forma."""
    p.save()
    if dentro is not None:
        p.setClipPath(dentro, Qt.ClipOperation.IntersectClip)
    p.setBrush(Qt.BrushStyle.NoBrush)
    p.setPen(caneta(rgb, lw(p, LINHA_DETALHE), alfa))
    p.drawPath(caminho)
    p.restore()


def fio(p: QPainter, caminho: QPainterPath, rgb, largura: float, alfa: float = 1.0) -> None:
    """Traço que é a própria forma (barbante, linha de pipa): claro, com uma borda escura
    sutil por baixo para ler no branco (como as antenas)."""
    p.setBrush(Qt.BrushStyle.NoBrush)
    p.setPen(caneta(COR_CONTORNO, largura + 2 * lw(p, FIO_BORDA), FIO_BORDA_ALFA * alfa))
    p.drawPath(caminho)
    p.setPen(caneta(rgb, largura, alfa))
    p.drawPath(caminho)


# ------------------------------------------------------------------ formas
def curva(*pts) -> QPainterPath:
    """Caminho por pontos: o primeiro, depois trincas (c1, c2, fim) de Bézier."""
    c = QPainterPath(QPointF(*pts[0]))
    resto = pts[1:]
    for i in range(0, len(resto) - 2, 3):
        c.cubicTo(QPointF(*resto[i]), QPointF(*resto[i + 1]), QPointF(*resto[i + 2]))
    return c


def poligono(*pts) -> QPainterPath:
    c = QPainterPath()
    c.addPolygon(QPolygonF([QPointF(*pt) if not isinstance(pt, QPointF) else pt for pt in pts]))
    c.closeSubpath()
    return c


def elipse(x: float, y: float, rx: float, ry: float | None = None) -> QPainterPath:
    c = QPainterPath()
    c.addEllipse(QPointF(x, y), rx, rx if ry is None else ry)
    return c


def ret(x: float, y: float, w: float, h: float, raio: float = 0.0) -> QPainterPath:
    c = QPainterPath()
    if raio > 0:
        c.addRoundedRect(QRectF(x, y, w, h), raio, raio)
    else:
        c.addRect(QRectF(x, y, w, h))
    return c
