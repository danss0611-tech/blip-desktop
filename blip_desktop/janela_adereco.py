"""Janelinha de um adereço solto (bola rolando, avião voando).

Do tamanho do adereço, sem moldura, sempre por cima e sem foco; só se move.
O fundo é transparente: no Windows o clique em pixel transparente passa para
quem está embaixo, então só o próprio adereço pega o clique (peteleco na
bola, avião cai, livro abre) e dá para arrastar e arremessar os que vieram do inventário;
botão direito neles guarda de volta (carta e papel abrem o balão deles). Com o mouse em cima
do que veio de outro Blip, aparece quem mandou.
"""
from __future__ import annotations

from .textos import t

import math

from PySide6.QtCore import QPointF, Qt
from PySide6.QtGui import QCursor, QPainter
from PySide6.QtWidgets import QToolTip, QWidget

from .desenho_aderecos import caixa, desenhar_adereco


POR_CIMA_DO_BLIP = frozenset({"aviao_gigante"})   # ele vai sentado dentro: a frente o cobre


class JanelaAdereco(QWidget):
    def __init__(self, comportamento, ident: int, nome: str, lado: float):
        super().__init__(None, Qt.WindowType.FramelessWindowHint
                         | Qt.WindowType.WindowStaysOnTopHint
                         | Qt.WindowType.Tool
                         | Qt.WindowType.WindowDoesNotAcceptFocus)
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self.setAttribute(Qt.WidgetAttribute.WA_ShowWithoutActivating)
        self.setWindowTitle("Blip")
        self._comp, self._id, self._nome = comportamento, ident, nome
        self._u = lado / 26.0
        lado_px = math.ceil(2 * caixa(nome) * self._u) + 2
        self.resize(lado_px, lado_px)
        self._solto = None
        self._dentro = QPointF()
        self._apertado = False

    def aplicar(self, solto) -> None:
        meia = self.width() / 2
        ix, iy = math.floor(solto.x - meia), math.floor(solto.y - meia)
        self._dentro = QPointF(solto.x - ix, solto.y - iy)
        self._solto = solto
        if self.x() != ix or self.y() != iy:
            self.move(ix, iy)
        if not self.isVisible():
            self.show()
            if self._nome in POR_CIMA_DO_BLIP:
                self.raise_()
        self.update()

    def paintEvent(self, _ev) -> None:
        s = self._solto
        if s is None:
            return
        p = QPainter(self)
        p.translate(self._dentro)
        desenhar_adereco(p, s.nome, self._u, s.estado)
        p.end()

    def mousePressEvent(self, ev) -> None:
        g = ev.globalPosition()
        if ev.button() == Qt.MouseButton.RightButton:
            QToolTip.hideText()
            self._comp.botao_direito_solto(self._id)
        elif ev.button() == Qt.MouseButton.LeftButton:
            self._apertado = True
            self._comp.apertar_solto(self._id, g.x(), g.y())
        else:
            ev.ignore()

    def enterEvent(self, _ev) -> None:
        de = self._solto.estado.get("de") if self._solto is not None else ""
        if de:
            chave = {"caixa": "dica.caixa_de", "carta": "dica.carta_de",
                     "aviao": "dica.aviao_de"}.get(self._nome, "form.papel_de")
            texto = t(chave, nome=de)
            QToolTip.showText(QCursor.pos(), texto, self)

    def leaveEvent(self, _ev) -> None:
        QToolTip.hideText()

    def mouseMoveEvent(self, ev) -> None:
        if self._apertado:
            g = ev.globalPosition()
            self._comp.mover_solto(self._id, g.x(), g.y())

    def mouseReleaseEvent(self, ev) -> None:
        if self._apertado and ev.button() == Qt.MouseButton.LeftButton:
            self._apertado = False
            g = ev.globalPosition()
            self._comp.soltar_solto(self._id, g.x(), g.y())
