"""O painel de rabiscar do balão: a área de desenho (a grade de `rabisco.py`, ampliada) e, embaixo,
as 5 cores da tinta, a borracha e "limpar".

Arrastar com o botão esquerdo risca na cor escolhida; com o direito, apaga. O traço liga o ponto
anterior ao atual, então não fica buraco quando o mouse anda rápido. Só para ver (rabisco que veio
de outro Blip): sem interação e sem os botões.
"""
from __future__ import annotations

from .textos import t

from PySide6.QtCore import QRectF, QSize, Qt
from PySide6.QtGui import QColor, QPainter, QPen
from PySide6.QtWidgets import QHBoxLayout, QPushButton, QSizePolicy, QVBoxLayout, QWidget

from . import rabisco
from .balao import paleta
from .desenho_aderecos import PALETA_TINTA

FUNDO = QColor(250, 250, 244)
QUADRICULA = QColor(214, 226, 240)


class AreaRabisco(QWidget):
    """A folha ampliada. Quem manda nela é o `PainelRabisco`."""

    def __init__(self, painel: "PainelRabisco"):
        super().__init__()
        self._painel = painel
        self._ultimo: tuple[int, int] | None = None
        self._cor_traco = 0
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        self.setCursor(Qt.CursorShape.CrossCursor)

    def sizeHint(self) -> QSize:
        return QSize(240, 160)

    def _celula(self, pos) -> tuple[int, int]:
        w, h = max(1, self.width()), max(1, self.height())
        x = int(pos.x() * rabisco.W // w) if pos.x() >= 0 else -1
        y = int(pos.y() * rabisco.H // h) if pos.y() >= 0 else -1
        # longe demais da folha: segura perto da borda (o `riscar` corta o resto)
        return max(-1, min(rabisco.W, x)), max(-1, min(rabisco.H, y))

    def mousePressEvent(self, ev) -> None:
        p = self._painel
        if p.so_ler:
            return
        if ev.button() == Qt.MouseButton.LeftButton:
            self._cor_traco = p.cor
        elif ev.button() == Qt.MouseButton.RightButton:
            self._cor_traco = 0
        else:
            return
        c = self._celula(ev.position())
        p.pontos = rabisco.riscar(p.pontos, c, c, self._cor_traco)
        self._ultimo = c
        self.update()

    def mouseMoveEvent(self, ev) -> None:
        if self._ultimo is None or self._painel.so_ler:
            return
        c = self._celula(ev.position())
        if c != self._ultimo:
            self._painel.pontos = rabisco.riscar(self._painel.pontos, self._ultimo, c, self._cor_traco)
            self._ultimo = c
            self.update()

    def mouseReleaseEvent(self, ev) -> None:
        self._ultimo = None

    def contextMenuEvent(self, ev) -> None:
        ev.accept()                                  # botão direito é borracha, não menu

    def paintEvent(self, _ev) -> None:
        p = QPainter(self)
        w, h = self.width(), self.height()
        cw, ch = w / rabisco.W, h / rabisco.H
        p.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        p.setPen(Qt.PenStyle.NoPen)
        p.setBrush(FUNDO)
        p.drawRoundedRect(QRectF(0, 0, w, h), 6, 6)
        p.setRenderHint(QPainter.RenderHint.Antialiasing, False)
        p.setPen(QPen(QUADRICULA, 1))
        for i in range(4, rabisco.W, 4):
            p.drawLine(round(i * cw), 0, round(i * cw), h)
        for j in range(4, rabisco.H, 4):
            p.drawLine(0, round(j * ch), w, round(j * ch))
        p.setPen(Qt.PenStyle.NoPen)
        pontos = self._painel.pontos
        for y in range(rabisco.H):
            linha = pontos[y * rabisco.W:(y + 1) * rabisco.W]
            for x, c in enumerate(linha):
                if c != "0":
                    p.setBrush(QColor(*PALETA_TINTA[int(c) - 1]))
                    p.drawRect(QRectF(x * cw, y * ch, cw + 0.5, ch + 0.5))
        p.end()


class PainelRabisco(QWidget):
    def __init__(self):
        super().__init__()
        self.pontos = rabisco.VAZIO
        self.cor = 1
        self.so_ler = False
        raiz = QVBoxLayout(self)
        raiz.setContentsMargins(0, 0, 0, 0)
        raiz.setSpacing(6)
        self.area = AreaRabisco(self)
        raiz.addWidget(self.area)
        self.botoes = QWidget()
        linha = QHBoxLayout(self.botoes)
        linha.setContentsMargins(0, 0, 0, 0)
        linha.setSpacing(4)
        self._cores: list[QPushButton] = []
        for i, rgb in enumerate(PALETA_TINTA, start=1):
            b = QPushButton()
            b.setFixedSize(22, 22)
            b.setCursor(Qt.CursorShape.PointingHandCursor)
            b.setProperty("rgb", rgb)
            b.clicked.connect(lambda _=False, c=i: self.escolher_cor(c))
            self._cores.append(b)
            linha.addWidget(b)
        linha.addStretch(1)
        borracha = QPushButton("⌫")
        borracha.setToolTip(t("rabisco.borracha"))
        borracha.setCursor(Qt.CursorShape.PointingHandCursor)
        borracha.clicked.connect(lambda: self.escolher_cor(0))
        self._cores.insert(0, borracha)
        linha.addWidget(borracha)
        limpar = QPushButton(t("rabisco.limpar"))
        limpar.setCursor(Qt.CursorShape.PointingHandCursor)
        limpar.clicked.connect(self.limpar)
        linha.addWidget(limpar)
        raiz.addWidget(self.botoes)
        self._marcar()

    def definir(self, pontos: str, so_ler: bool) -> None:
        self.pontos = rabisco.conferir(pontos)
        self.so_ler = so_ler
        self.botoes.setVisible(not so_ler)
        self.area.setCursor(Qt.CursorShape.ArrowCursor if so_ler else Qt.CursorShape.CrossCursor)
        self.escolher_cor(1)
        self.area.update()

    def escolher_cor(self, cor: int) -> None:
        self.cor = max(0, min(rabisco.N_CORES, int(cor)))
        self._marcar()

    def limpar(self) -> None:
        self.pontos = rabisco.VAZIO
        self.area.update()

    def _marcar(self) -> None:
        for i, b in enumerate(self._cores):
            rgb = b.property("rgb")
            ti = paleta().tinta                      # branco no balão escuro, preto no claro
            borda = (f"2px solid rgba({ti[0]}, {ti[1]}, {ti[2]}, 220)" if i == self.cor
                     else f"1px solid rgba({ti[0]}, {ti[1]}, {ti[2]}, 40)")
            if rgb:
                b.setStyleSheet(f"QPushButton {{ background: rgb({rgb[0]}, {rgb[1]}, {rgb[2]}); "
                                f"border: {borda}; border-radius: 11px; padding: 0; }}")
            else:
                b.setStyleSheet(f"QPushButton {{ border: {borda}; }}")
