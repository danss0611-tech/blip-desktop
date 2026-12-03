"""Janela overlay do Blip: sem moldura, por cima, sem foco, com balão de fala."""
from __future__ import annotations

from PySide6.QtCore import QPoint, QRect, QSize, Qt, QTimer
from PySide6.QtGui import QColor, QCursor, QFont, QFontMetrics, QGuiApplication, QPainter, QPen
from PySide6.QtWidgets import QWidget

from .comportamento import Pose
from .corpo import COR_CABECA, COR_VISOR, desenhar_blip

INTERVALO_MS = 33
LIMITE_ARRASTO = 5
GAP = 6
BALAO_LARGURA_MAX = 300
PAD = 8


def posicao_balao(blip: QRect, balao: QSize, tela: QRect) -> QPoint:
    """Canto superior esquerdo do balão (coordenadas de tela), sempre dentro da tela."""
    w, h = balao.width(), balao.height()
    x_c = min(max(blip.center().x() - w // 2, tela.left()), tela.right() - w + 1)
    y_c = min(max(blip.center().y() - h // 2, tela.top()), tela.bottom() - h + 1)
    candidatos = [
        QPoint(x_c, blip.top() - GAP - h),       # em cima
        QPoint(x_c, blip.bottom() + GAP + 1),    # embaixo
        QPoint(blip.right() + GAP + 1, y_c),     # direita
        QPoint(blip.left() - GAP - w, y_c),      # esquerda
    ]
    for pt in candidatos:
        r = QRect(pt, balao)
        if tela.contains(r) and not r.intersects(blip):
            return pt
    return QPoint(x_c, min(max(candidatos[0].y(), tela.top()), tela.bottom() - h + 1))


class JanelaBlip(QWidget):
    def __init__(self, comportamento, lado: int = 104):
        super().__init__(None, Qt.WindowType.FramelessWindowHint
                         | Qt.WindowType.WindowStaysOnTopHint
                         | Qt.WindowType.Tool
                         | Qt.WindowType.WindowDoesNotAcceptFocus)
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self.setAttribute(Qt.WidgetAttribute.WA_ShowWithoutActivating)
        self._comp = comportamento
        self._lado = lado
        self._t = 0.0
        self._pose: Pose | None = None
        self._blip_rect = QRect(0, 0, lado, lado)
        self._balao_rect: QRect | None = None
        self._fonte = QFont("Consolas", 10)
        self._tela = QRect()
        self._press: QPoint | None = None
        self._grab = QPoint()
        self._arrastando = False
        self._timer = QTimer(self)
        self._timer.setInterval(INTERVALO_MS)
        self._timer.timeout.connect(lambda: self.passo(INTERVALO_MS / 1000.0))
        self._timer.start()

    # --- ciclo ----------------------------------------------------
    def _tela_do_blip(self) -> QRect:
        ponto = self._blip_rect.center()
        tela = QGuiApplication.screenAt(ponto) or QGuiApplication.primaryScreen()
        return tela.availableGeometry()

    def passo(self, dt: float) -> None:
        self._t += dt
        tela = self._tela_do_blip()
        if tela != self._tela:
            self._tela = tela
            self._comp.definir_tela((tela.x(), tela.y(), tela.width(), tela.height()))
        c = QCursor.pos()
        pose = self._comp.tick(dt, (c.x(), c.y()))
        self._pose = pose
        self._blip_rect = QRect(int(pose.x), int(pose.y), self._lado, self._lado)

        self._balao_rect = None
        regiao = QRect(self._blip_rect)
        if pose.fala:
            texto = "\n".join(pose.fala.linhas)
            fm = QFontMetrics(self._fonte)
            caixa = fm.boundingRect(QRect(0, 0, BALAO_LARGURA_MAX, 0),
                                    Qt.TextFlag.TextWordWrap, texto)
            tam = QSize(caixa.width() + 2 * PAD, caixa.height() + 2 * PAD)
            self._balao_texto = texto
            self._balao_rect = QRect(posicao_balao(self._blip_rect, tam, self._tela), tam)
            regiao = regiao.united(self._balao_rect)
        if self.geometry() != regiao:
            self.setGeometry(regiao)
        self.update()

    def paintEvent(self, _ev) -> None:
        if self._pose is None:
            return
        p = QPainter(self)
        off = self.geometry().topLeft()
        p.save()
        p.translate(self._blip_rect.topLeft() - off)
        desenhar_blip(p, self._pose, self._lado, self._t)
        p.restore()
        if self._balao_rect is not None:
            r = self._balao_rect.translated(-off)
            p.setRenderHint(QPainter.RenderHint.Antialiasing, True)
            p.setPen(QPen(QColor(*COR_CABECA), 2))
            p.setBrush(QColor(*COR_VISOR))
            p.drawRoundedRect(r.adjusted(1, 1, -1, -1), 8, 8)
            p.setFont(self._fonte)
            p.setPen(QColor(230, 235, 245))
            p.drawText(r.adjusted(PAD, PAD, -PAD, -PAD),
                       int(Qt.TextFlag.TextWordWrap), self._balao_texto)
        p.end()

    # --- mouse ----------------------------------------------------
    def mousePressEvent(self, ev) -> None:
        g = ev.globalPosition().toPoint()
        if ev.button() == Qt.MouseButton.LeftButton and self._blip_rect.contains(g):
            self._press = g
            self._grab = g - self._blip_rect.topLeft()
            self._arrastando = False
        else:
            ev.ignore()

    def mouseMoveEvent(self, ev) -> None:
        if self._press is None:
            return
        g = ev.globalPosition().toPoint()
        if not self._arrastando:
            if (g - self._press).manhattanLength() <= LIMITE_ARRASTO:
                return
            self._arrastando = True
            self._comp.comecar_arrasto()
        destino = g - self._grab
        self._comp.arrastar_para(destino.x(), destino.y())

    def mouseReleaseEvent(self, ev) -> None:
        if self._press is None:
            return
        if self._arrastando:
            self._comp.soltar()
        else:
            self._comp.clicar()
        self._press = None
        self._arrastando = False
