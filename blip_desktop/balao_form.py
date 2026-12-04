"""Balão de conversa: o mesmo vidro do balão de fala, mas com coisas para clicar e escrever.

Serve para o Blip perguntar o seu nome (uma linha), para escrever ou ler um papel (texto), para
rabiscar ou ver um rabisco (o painel de `area_rabisco.py`) e para escolher a quem mandar uma
carta (uma lista de botões). Diferente do balão de fala, este
recebe o foco do teclado. Enter (Ctrl+Enter no texto) confirma; Esc, clicar fora ou (no de um
objeto) afastar muito o mouse fecha (fechar também entrega o que foi escrito, para o papel não
perder nada).
"""
from __future__ import annotations

import math
import sys
import time
from typing import Callable

from PySide6.QtCore import QEvent, QPoint, QPointF, QRect, QRectF, QSize, Qt
from PySide6.QtGui import QColor, QKeySequence, QPainter, QPen, QShortcut
from PySide6.QtWidgets import (QHBoxLayout, QLabel, QLineEdit, QPlainTextEdit, QPushButton, QVBoxLayout,
                               QWidget)

from .balao import COR_TEXTO, COR_TEXTO_PENSA, MARGEM, SOMBRA_ALFA, SOMBRA_DY, _contorno_fala, pintar_vidro, \
    posicao_balao
from .area_rabisco import PainelRabisco
from .balao_anim import lado
from .carrossel import longe_demais

LARGURA = 260
FOLGA = 12
LONGE_K = 1.6           # × o "longe demais" do inventário: o balão de um objeto fecha
REABRIR_S = 0.6         # fechou com um clique no próprio objeto: o clique não reabre


def _botao_apertado() -> bool:
    """Algum botão do mouse está apertado, em qualquer janela (não só nas do app)."""
    if sys.platform == "win32":
        import ctypes
        u32 = ctypes.windll.user32
        return bool(u32.GetAsyncKeyState(0x01) & 0x8000 or u32.GetAsyncKeyState(0x02) & 0x8000)
    from PySide6.QtGui import QGuiApplication
    return QGuiApplication.mouseButtons() != Qt.MouseButton.NoButton


def _rgba(rgb, a: float) -> str:
    return f"rgba({rgb[0]}, {rgb[1]}, {rgb[2]}, {int(a * 255)})"


ESTILO = f"""
QLabel {{ color: {_rgba(COR_TEXTO, 1)}; background: transparent; }}
QLabel#aviso {{ color: {_rgba(COR_TEXTO_PENSA, 1)}; font-style: italic; }}
QLineEdit, QPlainTextEdit {{
    color: {_rgba(COR_TEXTO, 1)}; background: rgba(255, 255, 255, 18);
    border: 1px solid rgba(255, 255, 255, 46); border-radius: 7px; padding: 4px 6px;
    selection-background-color: rgba(120, 180, 255, 120);
}}
QLineEdit:focus, QPlainTextEdit:focus {{ border: 1px solid rgba(200, 206, 220, 150); }}
QPushButton {{
    color: {_rgba(COR_TEXTO, 1)}; background: rgba(255, 255, 255, 20);
    border: 1px solid rgba(255, 255, 255, 40); border-radius: 8px; padding: 5px 10px;
}}
QPushButton:hover {{ background: rgba(200, 206, 220, 60); }}
QPushButton:pressed {{ background: rgba(200, 206, 220, 95); }}
QPushButton#destino {{ text-align: left; }}
"""


class BalaoForm(QWidget):
    def __init__(self):
        super().__init__(None, Qt.WindowType.FramelessWindowHint
                         | Qt.WindowType.WindowStaysOnTopHint
                         | Qt.WindowType.Tool)
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self.setWindowTitle("Blip")
        self.setStyleSheet(ESTILO)
        fonte = self.font()
        fonte.setFamilies(["Segoe UI Variable Text", "Segoe UI"])
        fonte.setPointSizeF(9.5)
        self.setFont(fonte)
        self._raiz = QVBoxLayout(self)
        self._raiz.setContentsMargins(MARGEM + FOLGA, MARGEM + FOLGA - 2, MARGEM + FOLGA, MARGEM + FOLGA)
        self._raiz.setSpacing(8)
        self._titulo = QLabel()
        self._titulo.setWordWrap(True)
        f = self._titulo.font()
        f.setBold(True)
        self._titulo.setFont(f)
        self._linha = QLineEdit()
        self._texto = QPlainTextEdit()
        self._texto.setFixedHeight(120)
        self._rabisco = PainelRabisco()
        self._rabisco.area.setFixedHeight(round(LARGURA * 2 / 3))
        self._aviso = QLabel()
        self._aviso.setObjectName("aviso")
        self._aviso.setWordWrap(True)
        self._lista = QVBoxLayout()
        self._lista.setSpacing(4)
        self._acoes = QHBoxLayout()
        self._acoes.setSpacing(6)
        for w in (self._titulo, self._linha, self._texto, self._rabisco, self._aviso):
            self._raiz.addWidget(w)
        self._raiz.addLayout(self._lista)
        self._raiz.addLayout(self._acoes)
        self._linha.returnPressed.connect(lambda: self._escolher("ok"))
        QShortcut(QKeySequence("Ctrl+Return"), self._texto, activated=lambda: self._escolher("ok"))
        QShortcut(QKeySequence("Esc"), self, activated=lambda: self._escolher("fechar"))
        self._ao_escolher: Callable[[str, str], None] | None = None
        self._campo: str | None = None
        self._alvo = QRect()
        self._ativou = False
        self.contexto = None                       # quem abriu (o app usa para fechar junto)
        self.aberto = False
        self._apertado_antes = False
        self._fechou_clique: tuple[object, float] | None = None

    # ------------------------------------------------------------ abrir e fechar
    def abrir(self, alvo: QRect, tela: QRect, titulo: str, ao_escolher: Callable[[str, str], None],
              campo: str | None = None, texto: str = "", so_ler: bool = False, maximo: int = 400,
              opcoes=(), acoes=(), aviso: str = "", contexto=None) -> None:
        """`campo`: None, "linha", "texto" ou "rabisco" (`texto` são os pontos; `so_ler`: só ver). `opcoes`: lista de (rótulo, chave), um botão por
        linha (os destinatários); `acoes`: (rótulo, chave) lado a lado embaixo.
        `ao_escolher(chave, texto)` é chamado uma vez: com a chave do botão, "ok" ou "fechar"."""
        if self.aberto:
            self.fechar()
        self._ao_escolher, self._campo, self.contexto = ao_escolher, campo, contexto
        self._alvo = QRect(alvo)
        self._titulo.setText(titulo)
        self._linha.setVisible(campo == "linha")
        self._texto.setVisible(campo == "texto")
        self._rabisco.setVisible(campo == "rabisco")
        if campo == "rabisco":
            self._rabisco.definir(texto, so_ler)
        self._linha.setMaxLength(maximo)
        self._linha.setText(texto if campo == "linha" else "")
        self._texto.setPlainText(texto if campo == "texto" else "")
        self._texto.setReadOnly(so_ler)
        self._maximo = maximo
        self._aviso.setText(aviso)
        self._aviso.setVisible(bool(aviso))
        for caixa in (self._lista, self._acoes):
            while caixa.count():
                w = caixa.takeAt(0).widget()
                if w is not None:
                    w.deleteLater()
        for rotulo, chave in opcoes:
            b = QPushButton(rotulo)
            b.setObjectName("destino")
            b.setCursor(Qt.CursorShape.PointingHandCursor)
            b.clicked.connect(lambda _=False, c=chave: self._escolher(c))
            self._lista.addWidget(b)
        if acoes:
            self._acoes.addStretch(1)
        for rotulo, chave in acoes:
            b = QPushButton(rotulo)
            b.setCursor(Qt.CursorShape.PointingHandCursor)
            b.clicked.connect(lambda _=False, c=chave: self._escolher(c))
            self._acoes.addWidget(b)
        largura = LARGURA + 2 * MARGEM
        self.setFixedWidth(largura)
        self._raiz.invalidate()
        self._raiz.activate()
        altura = max(self._raiz.totalHeightForWidth(largura), self._raiz.totalSizeHint().height())
        corpo = QSize(LARGURA, altura - 2 * MARGEM)
        self.setFixedHeight(altura)
        p = posicao_balao(alvo, corpo, tela)
        self.move(p.x() - MARGEM, p.y() - MARGEM)
        self._ativou = False
        self._apertado_antes = True                # o clique que abriu não conta como clicar fora
        self.aberto = True
        self.show()
        self.raise_()
        self.activateWindow()
        if campo == "linha":
            self._linha.setFocus()
            self._linha.selectAll()
        elif campo == "texto" and not so_ler:
            self._texto.setFocus()
            self._texto.moveCursor(self._texto.textCursor().MoveOperation.End)
        self.update()

    def fechar(self, avisar: bool = True) -> None:
        """Fecha; com `avisar`, entrega "fechar" (e o texto) a quem abriu."""
        if not self.aberto:
            return
        if avisar:
            self._escolher("fechar")
        else:
            self._sair()

    def vigiar(self, cursor: QPoint, k: float, longe: bool = False) -> None:
        """A cada quadro: um clique fora fecha; com `longe`, afastar muito o mouse também."""
        apertado = _botao_apertado()
        novo, self._apertado_antes = apertado and not self._apertado_antes, apertado
        if not self.aberto:
            return
        g = self.geometry()
        if novo and not g.contains(cursor):
            self._fechou_clique = (self.contexto, time.monotonic())
            self._escolher("fechar")
            return
        caixa = (g.x() + MARGEM, g.y() + MARGEM, g.width() - 2 * MARGEM, g.height() - 2 * MARGEM)
        if longe and not apertado and longe_demais(caixa, cursor.x(), cursor.y(), k * LONGE_K):
            self._escolher("fechar")

    def acabou_de_fechar(self, contexto) -> bool:
        """Fechou há instantes com um clique fora, e quem abriu era `contexto`?"""
        f = self._fechou_clique
        return f is not None and f[0] == contexto and time.monotonic() - f[1] < REABRIR_S

    def _texto_atual(self) -> str:
        if self._campo == "linha":
            return self._linha.text()
        if self._campo == "texto":
            return self._texto.toPlainText()[:self._maximo]
        if self._campo == "rabisco":
            return self._rabisco.pontos
        return ""

    def _escolher(self, chave: str) -> None:
        if not self.aberto:
            return
        fn, texto = self._ao_escolher, self._texto_atual()
        self._sair()
        if fn is not None:
            fn(chave, texto)

    def _sair(self) -> None:
        self.aberto = False
        self._ao_escolher = None
        self.contexto = None
        self.hide()

    def changeEvent(self, ev) -> None:
        if ev.type() == QEvent.Type.ActivationChange:
            if self.isActiveWindow():
                self._ativou = True
            elif self._ativou and self.aberto:          # clicou fora: fecha
                self._escolher("fechar")
        super().changeEvent(ev)

    # ------------------------------------------------------------ desenho
    def paintEvent(self, _ev) -> None:
        p = QPainter(self)
        p.setRenderHints(QPainter.RenderHint.Antialiasing)
        corpo = QRectF(MARGEM, MARGEM, self.width() - 2 * MARGEM, self.height() - 2 * MARGEM)
        alvo = QRectF(self._alvo.translated(-self.x(), -self.y()))
        ld = lado((corpo.x(), corpo.y(), corpo.width(), corpo.height()),
                  (alvo.x(), alvo.y(), alvo.width(), alvo.height()))
        forma, _ = _contorno_fala(corpo, ld, alvo.center())
        p.save()
        p.translate(0, SOMBRA_DY)
        p.setBrush(Qt.BrushStyle.NoBrush)
        for i in range(6, 0, -1):
            c = QColor(0, 0, 0)
            c.setAlphaF(SOMBRA_ALFA / 7)
            p.setPen(QPen(c, i * 2.2, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap, Qt.PenJoinStyle.RoundJoin))
            p.drawPath(forma)
        p.restore()
        pintar_vidro(p, forma, corpo)
        p.end()


def retangulo_alvo(x: float, y: float, meia: float) -> QRect:
    """O retângulo (de tela) de um objeto solto de centro (x, y), para o bico apontar."""
    m = max(4, math.ceil(meia))
    return QRect(round(x) - m, round(y) - m, 2 * m, 2 * m)
