"""Janelinha de uma mancha de tinta.

Do tamanho da mancha, sem moldura, sempre por cima, sem foco e transparente para o mouse
(WindowTransparentForInput): o clique passa para o que estiver embaixo, mesmo em cima da tinta.
Fica parada; só repinta quando o alfa muda (o fade do fim).
"""
from __future__ import annotations

import math

from PySide6.QtCore import QPointF, Qt
from PySide6.QtGui import QPainter
from PySide6.QtWidgets import QWidget

from .desenho_aderecos import desenhar_mancha
from .manchas import MANCHA_RAIO


class JanelaMancha(QWidget):
    def __init__(self, lado: float):
        super().__init__(None, Qt.WindowType.FramelessWindowHint
                         | Qt.WindowType.WindowStaysOnTopHint
                         | Qt.WindowType.Tool
                         | Qt.WindowType.WindowDoesNotAcceptFocus
                         | Qt.WindowType.WindowTransparentForInput)
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self.setAttribute(Qt.WidgetAttribute.WA_ShowWithoutActivating)
        self.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents)
        self.setWindowTitle("Blip")
        self._raio = MANCHA_RAIO * float(lado)
        lado_px = math.ceil(2 * self._raio) + 4
        self.resize(lado_px, lado_px)
        self._mancha = None
        self._alfa = -1.0
        self._dentro = QPointF()

    def aplicar(self, m) -> bool:
        """Põe a mancha no lugar; devolve se precisou repintar."""
        meia = self.width() / 2
        ix, iy = math.floor(m.x - meia), math.floor(m.y - meia)
        self._dentro = QPointF(m.x - ix, m.y - iy)
        self._mancha = m
        if self.x() != ix or self.y() != iy:
            self.move(ix, iy)
        if not self.isVisible():
            self.show()
        alfa = round(m.alfa, 3)
        if alfa == self._alfa:
            return False
        self._alfa = alfa
        self.update()
        return True

    def paintEvent(self, _ev) -> None:
        m = self._mancha
        if m is None or m.alfa <= 0:
            return
        p = QPainter(self)
        p.translate(self._dentro)
        p.setOpacity(m.alfa)
        desenhar_mancha(p, self._raio, m.cor, m.semente)
        p.end()
