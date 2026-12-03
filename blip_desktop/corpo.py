"""Desenho do Blip em Qt, portado de mascote.cpp (quadro de 26 x 26 u)."""
from __future__ import annotations

import math

from PySide6.QtCore import QPointF, QRectF, Qt
from PySide6.QtGui import QBrush, QColor, QPainter, QPainterPath, QPen

from .comportamento import Estado, Pose

COR_CABECA = (200, 206, 220)
COR_MEMBROS = (120, 128, 148)
COR_VISOR = (10, 14, 24)
COR_ROSA = (255, 86, 150)
COR_OLHOS = (120, 220, 255)

CAB_X, CAB_Y, CAB_L, CAB_A, CAB_R = 2.0, 8.0, 22.0, 15.0, 4.0
BORDA = 0.9
CENTRO_X, OLHO_Y = 13.0, 15.5
OLHAR_AX, OLHAR_AY = 2.4, 1.6
OLHO_DX = 5.5
ANT_DX, ANT_LEN = 5.5, 5.0
MAO_R, MAO_DX, MAO_Y = 1.5, 4.5, 23.4


def _c(rgb: tuple[int, int, int]) -> QColor:
    return QColor(*rgb)


def _preencher(p: QPainter, rgb: tuple[int, int, int]) -> None:
    p.setPen(Qt.PenStyle.NoPen)
    p.setBrush(QBrush(_c(rgb)))


def _coracao(p: QPainter, cx: float, cy: float, s: float, rgb: tuple[int, int, int]) -> None:
    """Coração de largura ~3,7*s centrado em (cx, cy)."""
    _preencher(p, rgb)
    r = 0.95 * s
    p.drawEllipse(QPointF(cx - 0.85 * s, cy - 0.5 * s), r, r)
    p.drawEllipse(QPointF(cx + 0.85 * s, cy - 0.5 * s), r, r)
    tri = QPainterPath()
    tri.moveTo(cx - 1.75 * s, cy - 0.1 * s)
    tri.lineTo(cx + 1.75 * s, cy - 0.1 * s)
    tri.lineTo(cx, cy + 1.7 * s)
    tri.closeSubpath()
    p.drawPath(tri)


def _z(p: QPainter, x: float, y: float, s: float, u: float) -> None:
    p.setPen(QPen(_c(COR_OLHOS), max(1.0, 0.6 * u), Qt.PenStyle.SolidLine, Qt.PenCapStyle.SquareCap))
    pts = [QPointF(x, y), QPointF(x + s, y), QPointF(x, y + s), QPointF(x + s, y + s)]
    p.drawPolyline(pts)


def desenhar_blip(p: QPainter, pose: Pose, lado: int, t: float) -> None:
    u = lado / 26.0
    p.save()
    p.setRenderHint(QPainter.RenderHint.Antialiasing, False)

    # antenas (atrás da cabeça)
    for s in (-1, 1):
        base = QPointF((CENTRO_X + s * ANT_DX + pose.virado * 0.5) * u, (CAB_Y + 0.4) * u)
        bal = math.sin(t * 2.0 + (0 if s < 0 else 1.7)) * (1.5 if pose.estado != Estado.DORMINDO else 0.4)
        ang = math.radians(s * 18 + bal + (12 * s if pose.estado == Estado.DORMINDO else 0))
        ponta = QPointF(base.x() + ANT_LEN * u * math.sin(ang), base.y() - ANT_LEN * u * math.cos(ang))
        p.setPen(QPen(_c(COR_MEMBROS), max(1.0, 0.9 * u), Qt.PenStyle.SolidLine, Qt.PenCapStyle.SquareCap))
        p.drawLine(base, ponta)
        _preencher(p, COR_OLHOS)
        p.drawEllipse(ponta, 1.2 * u, 1.2 * u)

    # mãos em repouso (só as pontas espiam)
    _preencher(p, COR_MEMBROS)
    for s in (-1, 1):
        p.drawEllipse(QPointF((CENTRO_X + s * MAO_DX) * u, MAO_Y * u), MAO_R * u, MAO_R * u)

    # cabeça e visor
    _preencher(p, COR_CABECA)
    p.drawRoundedRect(QRectF(CAB_X * u, CAB_Y * u, CAB_L * u, CAB_A * u), CAB_R * u, CAB_R * u)
    v = 0.6 * abs(pose.virado)
    _preencher(p, COR_VISOR)
    p.drawRoundedRect(
        QRectF((CAB_X + BORDA + (0.6 * pose.virado if pose.virado else 0) - v / 2) * u,
               (CAB_Y + BORDA) * u,
               (CAB_L - 2 * BORDA - v) * u, (CAB_A - 2 * BORDA) * u),
        (CAB_R - BORDA) * u, (CAB_R - BORDA) * u)

    # olhos
    oy = OLHO_Y + pose.olhar[1] * OLHAR_AY
    for s in (-1, 1):
        ox = CENTRO_X + s * OLHO_DX + pose.olhar[0] * OLHAR_AX + pose.virado * 0.6
        _olho(p, pose, ox * u, oy * u, u)

    # efeitos
    if pose.humor == "sonolento":
        for i in range(3):
            f = ((t * 0.5) + i / 3.0) % 1.0
            _z(p, (21.0 + 1.2 * f) * u, (5.0 - 4.5 * f) * u, (1.0 + 0.8 * f) * u, u)
    if pose.humor == "coracao":
        for i in range(3):
            f = ((t * 0.7) + i / 3.0) % 1.0
            _coracao(p, (7.0 + 6.0 * i + math.sin(t * 3 + i) * 1.0) * u, (7.0 - 6.0 * f) * u,
                     0.45 * u, COR_ROSA)
    p.restore()


def _olho(p: QPainter, pose: Pose, cx: float, cy: float, u: float) -> None:
    h = pose.humor
    if h == "coracao":
        _coracao(p, cx, cy, 1.5 * u, COR_ROSA)
        return
    if h in ("feliz", "sonolento"):
        p.setBrush(Qt.BrushStyle.NoBrush)
        p.setPen(QPen(_c(COR_OLHOS), max(1.0, 1.1 * u), Qt.PenStyle.SolidLine, Qt.PenCapStyle.FlatCap))
        w = 5.0 * u
        hh = 3.6 * u
        if h == "feliz":     # ^
            p.drawArc(QRectF(cx - w / 2, cy - hh / 2 + 0.3 * u, w, hh), 0, 180 * 16)
        else:                # ‿
            p.drawArc(QRectF(cx - w / 2, cy - hh / 2 - 0.6 * u, w, hh), 180 * 16, 180 * 16)
        return
    w, hh = (5.55, 7.4) if h != "surpreso" else (7.0, 9.2)
    if pose.piscando:
        w, hh = w * 1.14, max(0.5, hh * 0.1)
    _preencher(p, COR_OLHOS)
    r = min(w, hh) * u / 2
    p.drawRoundedRect(QRectF(cx - w * u / 2, cy - hh * u / 2, w * u, hh * u), min(r, 1.85 * u), min(r, 1.85 * u))
