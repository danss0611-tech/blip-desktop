"""Janelinha da linha da pipa: do retângulo entre as duas pontas, sem moldura, sempre por cima e
sem foco. Desenha a linha (uma curva que pende) e, em volta dela, uma faixa quase invisível
(alfa 1/255) que pega o clique; fora da faixa o pixel é transparente e, no Windows, o clique
passa para quem estiver embaixo. Só repinta quando uma ponta se move ou o alfa muda.
"""
from __future__ import annotations

import math

from PySide6.QtCore import QPointF, Qt
from PySide6.QtGui import QColor, QPainter, QPainterPath, QPen
from PySide6.QtWidgets import QWidget

from .desenho_aderecos import COR_FIO
from .linhas import curva

FAIXA_PX = 6.0              # × k: largura da faixa que pega o clique
TRACO_PX = 1.5              # × k: espessura da linha


class JanelaLinha(QWidget):
    def __init__(self, comportamento, lado: float):
        super().__init__(None, Qt.WindowType.FramelessWindowHint
                         | Qt.WindowType.WindowStaysOnTopHint
                         | Qt.WindowType.Tool
                         | Qt.WindowType.WindowDoesNotAcceptFocus)
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self.setAttribute(Qt.WidgetAttribute.WA_ShowWithoutActivating)
        self.setWindowTitle("Blip")
        self._comp = comportamento
        self._k = float(lado) / 64.0
        self._linha = None
        self._chave = None
        self._origem = QPointF()
        self._pipa: int | None = None            # agarrou a linha solta: o arrasto é desta pipa

    def aplicar(self, l) -> bool:
        """Põe a linha no lugar; devolve se precisou repintar."""
        chave = (round(l.x0 * 2), round(l.y0 * 2), round(l.x1 * 2), round(l.y1 * 2), round(l.alfa, 3), l.dono)
        self._linha = l
        if chave == self._chave:
            return False
        self._chave = chave
        cx, cy = curva(l)
        folga = math.ceil(FAIXA_PX * self._k) + 2
        x0 = math.floor(min(l.x0, l.x1, cx)) - folga
        y0 = math.floor(min(l.y0, l.y1, cy)) - folga
        x1 = math.ceil(max(l.x0, l.x1, cx)) + folga
        y1 = math.ceil(max(l.y0, l.y1, cy)) + folga
        self._origem = QPointF(x0, y0)
        if (self.x(), self.y(), self.width(), self.height()) != (x0, y0, x1 - x0, y1 - y0):
            self.setGeometry(x0, y0, x1 - x0, y1 - y0)
        if not self.isVisible():
            self.show()
        self.update()
        return True

    def _caminho(self) -> QPainterPath:
        l, o = self._linha, self._origem
        cx, cy = curva(l)
        c = QPainterPath(QPointF(l.x0, l.y0) - o)
        c.quadTo(QPointF(cx, cy) - o, QPointF(l.x1, l.y1) - o)
        return c

    def paintEvent(self, _ev) -> None:
        l = self._linha
        if l is None or l.alfa <= 0:
            return
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        c = self._caminho()
        if l.dono != "fade":                      # a faixa que pega o clique (só em linha viva)
            p.setPen(QPen(QColor(0, 0, 0, 1), FAIXA_PX * self._k, Qt.PenStyle.SolidLine,
                          Qt.PenCapStyle.RoundCap))
            p.drawPath(c)
        cor = QColor(*COR_FIO)
        cor.setAlphaF(max(0.0, min(1.0, l.alfa)) * cor.alphaF())
        p.setPen(QPen(cor, max(1.0, TRACO_PX * self._k), Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap))
        p.drawPath(c)
        p.end()

    def mousePressEvent(self, ev) -> None:
        l, comp = self._linha, self._comp
        if l is None or comp is None or ev.button() != Qt.MouseButton.LeftButton:
            ev.ignore()
            return
        g = ev.globalPosition()
        ident = comp.pipa_da_linha(l.id)
        r = comp.clicar_linha(l.id, g.x(), g.y())
        self._pipa = ident if r == "agarrou" else None
        if not r:
            ev.ignore()

    def mouseMoveEvent(self, ev) -> None:
        if self._pipa is not None:
            g = ev.globalPosition()
            self._comp.mover_solto(self._pipa, g.x(), g.y())

    def mouseReleaseEvent(self, ev) -> None:
        if self._pipa is not None and ev.button() == Qt.MouseButton.LeftButton:
            ident, self._pipa = self._pipa, None
            g = ev.globalPosition()
            self._comp.soltar_solto(ident, g.x(), g.y())
