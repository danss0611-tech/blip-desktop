"""Inventário do botão direito: uma caixinha no estilo do balão de fala (corpo escuro em
degradê, borda fina, bico para a cabeça, pop de mola) com os objetos que o Blip empresta.

Apertar num objeto tira ele do inventário: ele nasce na mão do mouse (o Comportamento
cuida da física) e a caixinha some enquanto o botão está apertado; soltar larga o objeto.
Sem mexer o mouse por perto, a caixinha fecha sozinha.
"""
from __future__ import annotations

import math

from PySide6.QtCore import QPointF, QRect, QRectF, QSize, Qt
from PySide6.QtGui import QColor, QFont, QPainter, QPainterPath, QPen
from PySide6.QtWidgets import QWidget

from .balao import (COR_TEXTO, COR_TEXTO_PENSA, MARGEM, SOMBRA_ALFA, SOMBRA_DY, _contorno_fala,
                    pintar_vidro, posicao_balao)
from .carrossel import Carrossel, longe_demais
from .balao_anim import ENTRADA_S, ESCALA_INICIO, POP_MOLA, SAIDA_ESCALA, SAIDA_S, lado
from .corpo import COR_CABECA
from . import chapeus as _chapeus
from .comportamento import ARRASTO_PX
from .desenho_aderecos import desenhar_adereco
from .desenho_chapeus import CAIXA as _CAIXA_CHAPEU, desenhar_chapeu
from .mola import Mola, mola_passo

CELULA = QSize(52, 58)
ENTRE = 4
FOLGA = (10, 8)                      # lados, cima/embaixo
U_ICONE = 3.0
FECHA_S = 5.0                        # sem o mouse por perto, fecha
SETA = 14                            # largura da área de cada seta
VISIVEIS = 3


def _cor(rgb, alfa: float = 1.0) -> QColor:
    c = QColor(*rgb)
    c.setAlphaF(alfa)
    return c


class JanelaInventario(QWidget):
    def __init__(self, comportamento):
        super().__init__(None, Qt.WindowType.FramelessWindowHint
                         | Qt.WindowType.WindowStaysOnTopHint
                         | Qt.WindowType.Tool
                         | Qt.WindowType.WindowDoesNotAcceptFocus)
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self.setAttribute(Qt.WidgetAttribute.WA_ShowWithoutActivating)
        self.setMouseTracking(True)
        self.setWindowTitle("Blip")
        self._comp = comportamento
        fonte = QFont()
        fonte.setFamilies(["Segoe UI Variable Text", "Segoe UI"])
        fonte.setPointSizeF(8)
        self._fonte = fonte
        self._itens: list[tuple[str, str]] = list(comportamento.itens_menu())
        self.carrossel = Carrossel(len(self._itens), VISIVEIS)  # fica entre aberturas
        n = self.carrossel.visiveis
        w = 2 * (FOLGA[0] + SETA) + n * CELULA.width() + (n - 1) * ENTRE
        h = 2 * FOLGA[1] + CELULA.height()
        self._tam = QSize(w, h)                                  # a caixa (o que posicao_balao posiciona)
        self._corpo = QRectF(0, 0, w, h)
        self.resize(w + 2 * MARGEM, h + 2 * MARGEM)
        self._pos = QPointF()
        self._cab = QRectF()
        self._fora: set[str] = set()
        self._pop = Mola(ESCALA_INICIO)
        self._opac = 0.0
        self._saindo = False
        self._t_saida = 0.0
        self._ocioso = 0.0
        self._sobre = -1
        self._pegado: int | None = None                          # id do objeto que está na mão
        self._recebe = False                                     # um objeto vindo da mão está em cima
        self._aberto = False

    # ------------------------------------------------------------ estado
    @property
    def saindo(self) -> bool:
        return self._aberto and self._saindo

    @property
    def aberto(self) -> bool:
        """Mostrando a caixinha (não conta o instante em que o objeto está na mão)."""
        return self._aberto and self._pegado is None

    def _celula(self, i: int) -> QRectF:
        """A célula na posição i (0..2; fora disso, as que entram e saem deslizando)."""
        x = FOLGA[0] + SETA + i * (CELULA.width() + ENTRE)
        return QRectF(MARGEM + x, MARGEM + FOLGA[1], CELULA.width(), CELULA.height())

    def _seta(self, lado: int) -> QRectF:
        x = FOLGA[0] - 4 if lado < 0 else self._tam.width() - FOLGA[0] - SETA + 4
        return QRectF(MARGEM + x, MARGEM + FOLGA[1], SETA, CELULA.height())

    def item_na_celula(self, i: int) -> str:
        return self._itens[self.carrossel.indices()[i]][0]

    def _dentro(self, r: QRectF, pos: QPointF) -> bool:
        return r.translated(self._pos.x() % 1, self._pos.y() % 1).contains(pos)

    def _qual(self, pos: QPointF) -> int:
        for i in range(self.carrossel.visiveis):
            if self._dentro(self._celula(i), pos):
                return i
        return -1

    def _qual_seta(self, pos: QPointF) -> int:
        if self.carrossel.n <= self.carrossel.visiveis:
            return 0
        for lado in (-1, 1):
            if self._dentro(self._seta(lado), pos):
                return lado
        return 0

    def _andar(self, passo: int) -> None:
        self.carrossel.andar(passo)
        self._ocioso = 0.0
        self.update()

    def contem(self, gx: float, gy: float) -> bool:
        """O ponto (da tela) está em cima da caixa: soltar um objeto ali guarda ele."""
        if not self._aberto or self._saindo:
            return False
        return QRectF(self._pos, QSize(self._tam)).adjusted(-4, -4, 4, 4).contains(gx, gy)

    def abrir(self, blip: QRect, tela: QRect, fora: set[str]) -> None:
        self._itens = list(self._comp.itens_menu())              # chapéus novos entram na lista
        if len(self._itens) != self.carrossel.n:
            self.carrossel = Carrossel(len(self._itens), VISIVEIS)
        p = posicao_balao(blip, self._tam, tela)
        self._pos = QPointF(p)
        self._cab, self._fora = QRectF(blip), set(fora)
        self._pop = Mola(ESCALA_INICIO)
        self._opac, self._saindo, self._ocioso, self._sobre = 0.0, False, 0.0, -1
        self._recebe = False
        self._aberto = True
        self._pegado = None
        self._aplicar()
        self.show()
        self.update()

    def fechar(self, ja: bool = False) -> None:
        if not self._aberto:
            return
        if ja or self._pegado is not None:
            self._esconder()
        elif not self._saindo:
            self._saindo, self._t_saida = True, 0.0

    def _esconder(self) -> None:
        self._aberto, self._saindo, self._pegado, self._recebe = False, False, None, False
        self.hide()

    def passo(self, dt: float, blip: QRect, tela: QRect, fora: set[str], cursor: QPointF,
              segurando: bool = False, k: float = 1.0) -> None:
        """A cada quadro, enquanto aberta: segue o Blip, pop, e fecha se ninguém usa."""
        if not self._aberto:
            return
        if self._pegado is not None:
            if self._saindo:                             # some da vista; esconde ao soltar
                self._t_saida += dt
                self._opac = 1.0 - min(1.0, self._t_saida / SAIDA_S)
                self._aplicar()
                self.update()
            return
        self._cab, self._fora = QRectF(blip), set(fora)
        alvo = posicao_balao(blip, self._tam, tela)
        self._pos = QPointF(alvo)
        self._recebe = segurando and self.contem(cursor.x(), cursor.y())
        mola_passo(self._pop, 1.0, dt, *POP_MOLA)
        self.carrossel.passo(dt)
        if self._saindo:
            self._t_saida += dt
            f = min(1.0, self._t_saida / SAIDA_S)
            self._opac = 1.0 - f
            if f >= 1.0:
                self._esconder()
                return
        else:
            self._opac = min(1.0, self._opac + dt / ENTRADA_S)
            dentro = self.geometry().adjusted(-24, -24, 24, 24).contains(int(cursor.x()), int(cursor.y()))
            self._ocioso = 0.0 if dentro or segurando else self._ocioso + dt
            caixa = (self._pos.x(), self._pos.y(), self._tam.width(), self._tam.height())
            if self._ocioso >= FECHA_S or (not segurando and longe_demais(caixa, cursor.x(), cursor.y(), k)):
                self.fechar()
        self._aplicar()
        self.update()

    def _aplicar(self) -> None:
        destino = QRect(math.floor(self._pos.x()) - MARGEM, math.floor(self._pos.y()) - MARGEM,
                        self.width(), self.height()).topLeft()
        if self.pos() != destino:
            self.move(destino)

    # ------------------------------------------------------------ mouse
    def mouseMoveEvent(self, ev) -> None:
        g = ev.globalPosition()
        if self._pegado is not None:
            self._comp.mover_solto(self._pegado, g.x(), g.y())
            x0, y0 = self._aperto
            if not self._saindo and math.hypot(g.x() - x0, g.y() - y0) > ARRASTO_PX:
                # levou o item embora: a caixa some (e não guarda mais), mas segue o arrasto
                self._saindo, self._t_saida = True, 0.0
            return
        i = self._qual(ev.position())
        if i != self._sobre:
            self._sobre = i
            self.update()

    def leaveEvent(self, _ev) -> None:
        if self._sobre != -1:
            self._sobre = -1
            self.update()

    def mousePressEvent(self, ev) -> None:
        if ev.button() == Qt.MouseButton.RightButton:
            self.fechar()
            return
        if ev.button() != Qt.MouseButton.LeftButton or self._saindo:
            return
        seta = self._qual_seta(ev.position())
        if seta:
            self._andar(seta)
            return
        i = self._qual(ev.position())
        if i < 0 or self.item_na_celula(i) in self._fora:
            return
        g = ev.globalPosition()
        ident = self._comp.pegar_do_menu(self.item_na_celula(i), g.x(), g.y())
        if ident is not None:
            self._pegado = ident
            self._aperto = (g.x(), g.y())
            self.update()

    def wheelEvent(self, ev) -> None:
        d = ev.angleDelta().y() or ev.angleDelta().x()
        if self._aberto and not self._saindo and self._pegado is None and d:
            self._andar(1 if d < 0 else -1)

    def mouseReleaseEvent(self, ev) -> None:
        if self._pegado is None or ev.button() != Qt.MouseButton.LeftButton:
            return
        g = ev.globalPosition()
        ident, self._pegado = self._pegado, None
        self._esconder()                              # fecha antes: soltar não devolve à caixa
        self._comp.soltar_solto(ident, g.x(), g.y())  # cai no chão de onde soltou

    # ------------------------------------------------------------ desenho
    def _sombra(self, p: QPainter, forma: QPainterPath) -> None:
        p.save()
        p.translate(0, SOMBRA_DY)
        p.setBrush(Qt.BrushStyle.NoBrush)
        for i in range(6, 0, -1):
            p.setPen(QPen(_cor((0, 0, 0), SOMBRA_ALFA / 7), i * 2.2, Qt.PenStyle.SolidLine,
                          Qt.PenCapStyle.RoundCap, Qt.PenJoinStyle.RoundJoin))
            p.drawPath(forma)
        p.restore()

    def paintEvent(self, _ev) -> None:
        if not self._aberto or self._pegado is not None:
            return
        p = QPainter(self)
        p.setRenderHints(QPainter.RenderHint.Antialiasing | QPainter.RenderHint.TextAntialiasing
                         | QPainter.RenderHint.SmoothPixmapTransform)
        fx, fy = self._pos.x() - math.floor(self._pos.x()), self._pos.y() - math.floor(self._pos.y())
        p.translate(MARGEM + fx, MARGEM + fy)
        p.setOpacity(max(0.0, min(1.0, self._opac)))
        cab = self._cab.translated(-self._pos.x(), -self._pos.y())
        ld = lado((0.0, 0.0, self._tam.width(), self._tam.height()),
                  (cab.x(), cab.y(), cab.width(), cab.height()))
        forma, ponta = _contorno_fala(self._corpo, ld, cab.center())
        s = SAIDA_ESCALA + (1 - SAIDA_ESCALA) * (1.0 - min(1.0, self._t_saida / SAIDA_S)) \
            if self._saindo else self._pop.x
        p.translate(ponta)
        p.scale(s, s)
        p.translate(-ponta)
        self._sombra(p, forma)
        pintar_vidro(p, forma, self._corpo)                     # mesma estética do balão de fala
        if self._recebe:                                        # objeto em cima: acende por dentro
            p.setPen(QPen(_cor(COR_CABECA, 0.9), 1.8))
            p.setBrush(_cor(COR_CABECA, 0.14))
            p.drawPath(forma)
        p.translate(-MARGEM, -MARGEM)                           # as células já vêm com a margem
        car = self.carrossel
        if car.n > car.visiveis:
            for sentido in (-1, 1):
                self._seta_desenho(p, sentido)
        p.save()
        faixa = self._celula(0).united(self._celula(car.visiveis - 1))
        p.setClipRect(faixa.adjusted(-1, -2, 1, 2))
        passo = CELULA.width() + ENTRE
        extra = 1 if car.animando else 0
        for i in range(-extra, car.visiveis + extra):
            nome, rotulo = self._itens[(car.inicio + i) % car.n]
            p.save()
            p.translate(car.desliza * passo, 0)
            self._celula_desenho(p, i, nome, rotulo, sobre=(i == self._sobre and not car.animando))
            p.restore()
        p.restore()
        p.end()

    def _seta_desenho(self, p: QPainter, lado: int) -> None:
        r = self._seta(lado)
        c = r.center()
        p.setPen(QPen(_cor(COR_TEXTO, 0.75), 1.6, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap,
                      Qt.PenJoinStyle.RoundJoin))
        p.setBrush(Qt.BrushStyle.NoBrush)
        d = 3.5 * lado
        caminho = QPainterPath(QPointF(c.x() - d / 2, c.y() - 6))
        caminho.lineTo(QPointF(c.x() + d / 2, c.y()))
        caminho.lineTo(QPointF(c.x() - d / 2, c.y() + 6))
        p.drawPath(caminho)

    def _celula_desenho(self, p: QPainter, i: int, nome: str, rotulo: str, sobre: bool = False) -> None:
        c = self._celula(i)
        fora = nome in self._fora
        if sobre and not fora:
            p.setPen(QPen(_cor(COR_CABECA, 0.55), 1.0))
            p.setBrush(_cor(COR_CABECA, 0.16))
            p.drawRoundedRect(c, 8, 8)
        p.save()
        p.setOpacity(p.opacity() * (0.28 if fora else 1.0))
        p.translate(c.center().x(), c.top() + c.height() * 0.40)
        if _chapeus.id_do_menu(nome) is not None:
            self._icone_chapeu(p, _chapeus.id_do_menu(nome))
        elif nome == "livro":
            desenhar_adereco(p, nome, U_ICONE, {"aberto": False, "solto": True})
        else:
            desenhar_adereco(p, nome, U_ICONE, {"lado": 1, "icone": True})
        p.restore()
        p.setFont(self._fonte)
        p.setPen(_cor(COR_TEXTO_PENSA if fora else COR_TEXTO, 1.0))
        p.setOpacity(p.opacity() * (0.5 if fora else 1.0))
        p.drawText(QRectF(c.left(), c.bottom() - 18, c.width(), 16), Qt.AlignmentFlag.AlignCenter, rotulo)

    @staticmethod
    def _icone_chapeu(p: QPainter, id: str) -> None:
        """O chapéu no ícone: centrado na caixa dele (a origem do desenho é a aba)."""
        x, y, w, h = _CAIXA_CHAPEU.get(id, (0.0, 0.0, 0.0, 0.0))
        p.scale(U_ICONE, U_ICONE)
        p.translate(-(x + w / 2), -(y + h / 2))
        desenhar_chapeu(p, id)
