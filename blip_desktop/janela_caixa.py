"""Janela da caixa de papelão da abertura (e do isopor rosa que sai dela).

Transparente, sem moldura, por cima e sem foco; vai do topo da tela ao chão em
volta da caixa. Só o clique na caixa vale (abre antes da hora); no Windows o
clique nos pixels transparentes passa para quem está embaixo.
"""
from __future__ import annotations

from .textos import t

import math

from PySide6.QtCore import QPointF, QRectF, Qt
from PySide6.QtGui import QColor, QFont, QPainter, QPainterPath, QPen, QPolygonF
from PySide6.QtWidgets import QWidget

from .caixa import CORES_ISOPOR

LARGURA_JANELA = 9.0        # em lados: cabe o isopor espalhado
PAPELAO, PAPELAO_ESCURO, PAPELAO_BORDA = (200, 152, 98), (168, 122, 74), (120, 84, 50)
FITA = (226, 200, 150, 210)
TINTA = (52, 40, 34)
FRAGIL_FUNDO, FRAGIL_TEXTO = (214, 52, 52), (255, 246, 240)


def _cor(rgb, alfa: float = 1.0) -> QColor:
    c = QColor(*rgb[:3])
    c.setAlphaF(max(0.0, min(1.0, alfa * (rgb[3] / 255 if len(rgb) > 3 else 1.0))))
    return c


class JanelaCaixa(QWidget):
    def __init__(self, comportamento):
        super().__init__(None, Qt.WindowType.FramelessWindowHint
                         | Qt.WindowType.WindowStaysOnTopHint
                         | Qt.WindowType.Tool
                         | Qt.WindowType.WindowDoesNotAcceptFocus)
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self.setAttribute(Qt.WidgetAttribute.WA_ShowWithoutActivating)
        self.setWindowTitle("Blip")
        self._comp = comportamento
        self._caixa = None

    def aplicar(self, caixa, topo: int) -> None:
        self._caixa = caixa
        larg = round(LARGURA_JANELA * caixa.lado)
        x0 = math.floor(caixa.x - larg / 2)
        y0 = math.floor(topo - caixa.lado)
        alt = math.ceil(caixa.chao + 4 - y0)
        mudou = False
        if self.width() != larg or self.height() != alt:
            self.resize(larg, alt)
            mudou = True
        if self.x() != x0 or self.y() != y0:
            self.move(x0, y0)
            mudou = True
        if not self.isVisible():
            self.show()
            mudou = True
        com_blip = bool(getattr(caixa, "com_blip", False))
        if com_blip and not getattr(self, "_por_cima", False):
            self.raise_()                           # a primeira vez: a frente cobre o corpo dele
        self._por_cima = com_blip
        parada = bool(getattr(caixa, "parada", False))
        if mudou or not (parada and getattr(self, "_parada", False)):
            self.update()                           # parada (ele sentado nela): nada a redesenhar
        self._parada = parada

    # ------------------------------------------------------------ desenho
    def paintEvent(self, _ev) -> None:
        cx = self._caixa
        if cx is None:
            return
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        p.translate(-self.x(), -self.y())            # desenha em coordenadas da tela
        p.setOpacity(cx.alfa)
        self._isopor(p, cx, atras=True)
        p.save()
        p.translate(cx.x, cx.y - cx.pulinho())
        p.rotate(math.degrees(cx.angulo()))
        self._corpo(p, cx)
        p.restore()
        self._isopor(p, cx, atras=False)
        p.end()

    def _corpo(self, p: QPainter, cx) -> None:
        w, h, L = cx.w, cx.h, cx.lado
        borda = QPen(_cor(PAPELAO_BORDA), max(1.0, L / 40), Qt.PenStyle.SolidLine,
                     Qt.PenCapStyle.RoundCap, Qt.PenJoinStyle.RoundJoin)
        # abas de cima: fechadas são uma tampa fina; abrem girando pelas bordas
        a = cx.abas
        aba = h * 0.42
        for lado in (-1, 1):
            p.save()
            p.translate(lado * w / 2, -h)
            p.rotate(lado * 125 * a)
            poly = QPolygonF([QPointF(0, 0), QPointF(-lado * w / 2, 0),
                              QPointF(-lado * w / 2, -aba * 0.12 * (1 - a) - aba * a * 0.9),
                              QPointF(0, -aba * 0.12 * (1 - a) - aba * a)])
            p.setPen(borda)
            p.setBrush(_cor(PAPELAO_ESCURO if a > 0.2 else PAPELAO))
            p.drawPolygon(poly)
            if a > 0:                                   # meia fita rasgada em cada aba
                p.setPen(Qt.PenStyle.NoPen)
                p.setBrush(_cor(FITA))
                p.drawRect(QRectF(min(0, -lado * w * 0.07), -aba * a * 0.9, w * 0.07, aba * a * 0.9))
            p.restore()
        # interior escuro, quando aberta
        if a > 0:
            p.setPen(Qt.PenStyle.NoPen)
            p.setBrush(_cor((90, 62, 40)))
            p.drawRect(QRectF(-w / 2, -h - h * 0.08 * a, w, h * 0.1 * a))
        # frente
        p.setPen(borda)
        p.setBrush(_cor(PAPELAO))
        p.drawRoundedRect(QRectF(-w / 2, -h, w, h), L / 30, L / 30)
        # vinco e sombra da base
        p.setPen(QPen(_cor(PAPELAO_ESCURO), max(1.0, L / 60)))
        p.drawLine(QPointF(-w / 2 + L * 0.05, -h * 0.12), QPointF(w / 2 - L * 0.05, -h * 0.12))
        # fita no meio (descendo da tampa)
        if a == 0:
            p.setPen(Qt.PenStyle.NoPen)
            p.setBrush(_cor(FITA))
            p.drawRect(QRectF(-w * 0.07, -h - aba * 0.12, w * 0.14, h * 0.38))
        # nome escrito à mão
        f = QFont("Segoe Print")
        f.setPixelSize(max(6, round(L * 0.26)))
        f.setBold(True)
        p.setFont(f)
        p.setPen(_cor(TINTA))
        p.drawText(QRectF(-w / 2, -h * 0.62, w * 0.62, h * 0.42),
                   Qt.AlignmentFlag.AlignCenter, "BLIP")
        p.save()
        p.translate(-w * 0.31 + w * 0.02, -h * 0.17)
        p.setPen(QPen(_cor(TINTA), max(1.0, L / 70)))
        p.drawLine(QPointF(-w * 0.2, 0), QPointF(w * 0.22, 0))   # sublinhado
        p.restore()
        # adesivo de FRÁGIL, meio torto
        p.save()
        p.translate(w * 0.27, -h * 0.5)
        p.rotate(-9)
        r = QRectF(-w * 0.19, -h * 0.17, w * 0.38, h * 0.34)
        p.setPen(Qt.PenStyle.NoPen)
        p.setBrush(_cor(FRAGIL_FUNDO))
        p.drawRoundedRect(r, L / 40, L / 40)
        p.setPen(QPen(_cor(FRAGIL_TEXTO), max(1.0, L / 70)))
        p.setBrush(Qt.BrushStyle.NoBrush)
        p.drawRoundedRect(r.adjusted(L / 40, L / 40, -L / 40, -L / 40), L / 50, L / 50)
        # tacinha
        taca = QPainterPath()
        tx, ty, tw = 0.0, -h * 0.08, w * 0.05
        taca.moveTo(tx - tw, ty - tw)
        taca.quadTo(tx - tw, ty + tw * 0.9, tx, ty + tw * 0.9)
        taca.quadTo(tx + tw, ty + tw * 0.9, tx + tw, ty - tw)
        taca.moveTo(tx, ty + tw * 0.9)
        taca.lineTo(tx, ty + tw * 1.9)
        taca.moveTo(tx - tw * 0.7, ty + tw * 1.9)
        taca.lineTo(tx + tw * 0.7, ty + tw * 1.9)
        p.drawPath(taca)
        f2 = QFont("Segoe UI")
        f2.setPixelSize(max(5, round(L * 0.11)))
        f2.setBold(True)
        p.setFont(f2)
        p.drawText(QRectF(r.left(), r.top() + r.height() * 0.58, r.width(), r.height() * 0.36),
                   Qt.AlignmentFlag.AlignCenter, t("caixa.fragil"))
        p.restore()

    def _isopor(self, p: QPainter, cx, atras: bool) -> None:
        """Flocos de isopor (amendoins rosa). Os que ainda sobem passam por trás da frente."""
        L = cx.lado
        for i, f in enumerate(cx.flocos):
            if (f.vy < 0 and not f.no_chao) != atras:
                continue
            p.save()
            p.translate(f.x, f.y)
            p.rotate(math.degrees(f.ang))
            p.setPen(QPen(_cor((200, 110, 140)), max(1.0, L / 90)))
            p.setBrush(_cor(CORES_ISOPOR[f.cor]))
            s = L * (0.07 + 0.02 * (i % 3))
            forma = QPainterPath()                   # amendoim: dois lóbulos
            forma.addEllipse(QPointF(-s * 0.55, 0), s * 0.75, s * 0.6)
            forma.addEllipse(QPointF(s * 0.55, 0), s * 0.7, s * 0.55)
            p.drawPath(forma.simplified())
            p.restore()

    # ------------------------------------------------------------ mouse
    def mousePressEvent(self, ev) -> None:
        g = ev.globalPosition()
        if ev.button() == Qt.MouseButton.LeftButton and self._comp.clicar_caixa(g.x(), g.y()):
            return
        ev.ignore()
