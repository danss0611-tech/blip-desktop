"""Janela do Blip: tamanho fixo, só se move; desenho com posição fracionária.

Sem moldura, sempre por cima, sem foco e sem botão na barra de tarefas. O
fundo é transparente (no Windows o clique em pixel transparente passa para
quem está embaixo) e, por garantia, o clique só vale dentro da cabeça, do
chapéu na cabeça ou da ponta da antena (`acerta`; puxar o chapéu tira ele). A rodinha do mouse
em cima dele é brinquedo (`Comportamento.rodinha`).
"""
from __future__ import annotations

import math

from PySide6.QtCore import QPointF, QRect, QRectF, Qt, Signal
from PySide6.QtGui import QPainter
from PySide6.QtWidgets import QWidget

from .corpo import desenhar_blip
from .desenho_aderecos import desenhar_na_mao

LARGURA, ALTURA = 2.2, 2.2           # em lados (embaixo cabe ele de ponta-cabeça, com as antenas)
CANTO_X, CANTO_Y = 0.6, 0.9          # canto do quadro dentro da janela, em lados


def geometria(x: float, y: float, lado: float) -> tuple[QRect, QPointF]:
    """Janela (inteira, só para mover) e onde o canto do quadro cai dentro dela
    (com a parte fracionária, para o movimento não ter degrau)."""
    w, h = round(LARGURA * lado), round(ALTURA * lado)
    ix = math.floor(x - CANTO_X * lado)
    iy = math.floor(y - CANTO_Y * lado)
    return QRect(ix, iy, w, h), QPointF(x - ix, y - iy)


class JanelaBlip(QWidget):
    menu_pedido = Signal()               # botão direito na cabeça: abrir o inventário

    def __init__(self, comportamento):
        super().__init__(None, Qt.WindowType.FramelessWindowHint
                         | Qt.WindowType.WindowStaysOnTopHint
                         | Qt.WindowType.Tool
                         | Qt.WindowType.WindowDoesNotAcceptFocus)
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self.setAttribute(Qt.WidgetAttribute.WA_ShowWithoutActivating)
        self.setWindowTitle("Blip")
        self._comp = comportamento
        self._quadro = None
        self._dentro = QPointF()
        self._lado = 64.0
        self._recorte = None
        self._mao = None
        self._apertado = False

    def aplicar(self, saida) -> None:
        r, dentro = geometria(saida.x, saida.y, saida.lado)
        if self.size() != r.size():
            self.resize(r.size())
        if self.pos() != r.topLeft():
            self.move(r.topLeft())
        self._quadro, self._dentro, self._lado = saida.quadro, dentro, saida.lado
        self._recorte = saida.recorte
        self._mao = saida.mao
        if saida.escondido:
            if self.isVisible():
                self.hide()
        elif not self.isVisible():
            self.show()
        self.update()

    def paintEvent(self, _ev) -> None:
        if self._quadro is None:
            return
        p = QPainter(self)
        if self._recorte is not None:
            x0, y0, x1, y1 = self._recorte
            p.setClipRect(QRectF(x0 - self.x(), y0 - self.y(), x1 - x0, y1 - y0))
        p.translate(self._dentro)
        desenhar_blip(p, self._quadro, self._lado, self._na_mao if self._mao else None)
        p.end()

    def _na_mao(self, p: QPainter) -> None:
        nome, estado, ponto = self._mao
        desenhar_na_mao(p, nome, estado, ponto)

    # ------------------------------------------------------------ mouse
    def mousePressEvent(self, ev) -> None:
        g = ev.globalPosition()
        if not self._comp.acerta(g.x(), g.y()):
            ev.ignore()
            return
        if ev.button() == Qt.MouseButton.RightButton:
            self.menu_pedido.emit()
            return
        if ev.button() != Qt.MouseButton.LeftButton:
            ev.ignore()
            return
        self._apertado = True
        self._comp.apertar(g.x(), g.y())

    def mouseMoveEvent(self, ev) -> None:
        if self._apertado:
            g = ev.globalPosition()
            self._comp.mover(g.x(), g.y())

    def mouseReleaseEvent(self, ev) -> None:
        if self._apertado and ev.button() == Qt.MouseButton.LeftButton:
            self._apertado = False
            g = ev.globalPosition()
            self._comp.soltar_botao(g.x(), g.y())

    def wheelEvent(self, ev) -> None:
        """Rodinha em cima dele: brinquedo (as antenas giram); fora dele, nada."""
        g = ev.globalPosition()
        if not self._comp.acerta(g.x(), g.y()):
            ev.ignore()
            return
        ev.accept()
        self._comp.rodinha(ev.angleDelta().y())
