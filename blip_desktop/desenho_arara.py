"""Desenho da arara de acessórios: o cabide do carrossel, os ícones dos acessórios e o
contorno do inventário com a coluna aberta.

A coluna não é um balão à parte: ela cresce de dentro do inventário, para cima, e os dois
viram uma forma só (um "T"), com cantos côncavos suaves onde se juntam. Quem desenha e
cuida do mouse é o inventário (`JanelaInventario`); a física fica em `arara.Arara`.
"""
from __future__ import annotations

from PySide6.QtCore import QPointF, QRectF, Qt
from PySide6.QtGui import QColor, QLinearGradient, QPainter, QPainterPath, QPen

from . import chapeus as _chapeus
from .corpo import COR_CABECA
from .desenho_chapeus import CAIXA as _CAIXA_CHAPEU, desenhar_chapeu

COR_ARAME = (214, 220, 234)
RAIO_COLUNA = 12.0
RAIO_JUNCAO = 9.0                    # o canto côncavo onde a coluna encontra o inventário


def _cor(rgb, alfa: float = 1.0) -> QColor:
    c = QColor(*rgb)
    c.setAlphaF(max(0.0, min(1.0, alfa)))
    return c


def forma_com_coluna(corpo: QPainterPath, x0: float, x1: float, topo: float, base: float) -> QPainterPath:
    """O contorno do inventário (`corpo`, com o bico) unido à coluna [x0, x1] que sobe de
    `base` (a borda de cima do inventário, y) até `topo`, com cantos côncavos na junção."""
    alto = base - topo
    if alto <= 0.5:
        return corpo
    r = min(RAIO_COLUNA, (x1 - x0) / 2, alto)
    col = QPainterPath()
    col.addRoundedRect(QRectF(x0, topo, x1 - x0, alto + 2 * RAIO_COLUNA), r, r)
    forma = corpo.united(col)
    rj = RAIO_JUNCAO * min(1.0, alto / (2 * RAIO_JUNCAO))
    if rj > 0.5:
        for canto, centro in ((QRectF(x0 - rj, base - rj, rj, rj), QPointF(x0 - rj, base - rj)),
                              (QRectF(x1, base - rj, rj, rj), QPointF(x1 + rj, base - rj))):
            quadrado = QPainterPath()
            quadrado.addRect(canto.adjusted(0, 0, 0, 1))
            furo = QPainterPath()
            furo.addEllipse(centro, rj, rj)
            forma = forma.united(quadrado.subtracted(furo))
    return forma.simplified()


# ------------------------------------------------------------------ ícones
def icone_acessorio(p: QPainter, nome: str, u: float) -> bool:
    """O ícone de um acessório, centrado na origem. False se não sabe desenhar."""
    id_chapeu = _chapeus.id_do_menu(nome)
    if id_chapeu is not None:
        x, y, w, h = _CAIXA_CHAPEU.get(id_chapeu, (0.0, 0.0, 0.0, 0.0))
        p.save()
        p.scale(u, u)
        p.translate(-(x + w / 2), -(y + h / 2))
        ok = desenhar_chapeu(p, id_chapeu)
        p.restore()
        return ok
    return False


def desenhar_cabide(p: QPainter, u: float, giro: float = 0.0, aceso: float = 0.0) -> None:
    """Cabide de arame com um chapeuzinho pendurado e a setinha em cima, centrado na origem.
    `giro` 0 = seta para cima (fechada), 1 = para baixo (aberta). `aceso` 0..1 realça."""
    p.save()
    p.setRenderHint(QPainter.RenderHint.Antialiasing, True)
    p.scale(u * 0.8, u * 0.8)
    p.translate(0, -0.6)
    # gancho e ombros (arame)
    arame = QPainterPath(QPointF(-0.9, -4.6))
    arame.cubicTo(QPointF(-1.1, -6.4), QPointF(1.2, -6.6), QPointF(1.1, -4.9))
    arame.cubicTo(QPointF(1.0, -4.0), QPointF(0.0, -3.8), QPointF(0.0, -3.0))
    arame.lineTo(-6.8, 1.0)
    arame.cubicTo(QPointF(-7.4, 1.4), QPointF(-7.0, 2.0), QPointF(-6.4, 2.0))
    arame.lineTo(6.4, 2.0)
    arame.cubicTo(QPointF(7.0, 2.0), QPointF(7.4, 1.4), QPointF(6.8, 1.0))
    arame.lineTo(0.0, -3.0)
    p.setBrush(Qt.BrushStyle.NoBrush)
    p.setPen(QPen(_cor((52, 58, 74)), 1.55, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap,
                  Qt.PenJoinStyle.RoundJoin))
    p.drawPath(arame)
    luz = QLinearGradient(QPointF(0, -6.6), QPointF(0, 2.0))
    luz.setColorAt(0.0, _cor((255, 255, 255)))
    luz.setColorAt(1.0, _cor(COR_ARAME))
    p.setPen(QPen(luz, 0.75, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap, Qt.PenJoinStyle.RoundJoin))
    p.drawPath(arame)
    # chapeuzinho pendurado na barra (dá a ideia de "roupa")
    p.save()
    p.translate(-1.2, 5.6)
    p.rotate(-8)
    p.scale(0.42, 0.42)
    desenhar_chapeu(p, "touca")
    p.restore()
    # setinha
    p.translate(5.9, -4.9)
    p.rotate(180.0 * giro)
    fundo = _cor(COR_CABECA, 0.22 + 0.5 * aceso)
    p.setPen(QPen(_cor(COR_CABECA, 0.55 + 0.4 * aceso), 0.4))
    p.setBrush(fundo)
    p.drawEllipse(QPointF(0, 0), 2.3, 2.3)
    p.setPen(QPen(_cor((255, 255, 255), 0.95), 0.7, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap,
                  Qt.PenJoinStyle.RoundJoin))
    p.setBrush(Qt.BrushStyle.NoBrush)
    seta = QPainterPath(QPointF(-1.1, 0.55))
    seta.lineTo(0.0, -0.6)
    seta.lineTo(1.1, 0.55)
    p.drawPath(seta)
    p.restore()
