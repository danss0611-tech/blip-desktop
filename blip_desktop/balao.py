"""Balão de fala numa janela própria (não muda a janela do Blip).

O tamanho é calculado uma vez por fala (pelo texto inteiro) e fica fixo
enquanto ela dura; o texto vai aparecendo dentro do lugar já reservado, sem
pular de linha. Entra com "pop" de mola; rabinho aponta para a cabeça;
pensamento é nuvem com bolinhas e texto apagado.
"""
from __future__ import annotations

from PySide6.QtCore import QPoint, QPointF, QRect, QRectF, QSize, Qt
from PySide6.QtGui import QColor, QFont, QFontMetrics, QPainter, QPainterPath, QPen, QPolygonF
from PySide6.QtWidgets import QWidget

from .corpo import COR_CABECA, COR_PENSA, COR_VISOR
from .mola import Mola, mola_passo

GAP = 10                 # entre o balão e a cabeça (cabe o rabinho)
RABO = 9                 # margem da janela em volta do balão (rabinho, nuvem, pop)
PAD = 9
LARGURA_MAX = 260
COR_TEXTO = (230, 235, 245)
POP_INICIO, POP_MOLA = 0.85, (6.0, 0.6)


def posicao_balao(blip: QRect, balao: QSize, tela: QRect) -> QPoint:
    """Canto superior esquerdo do balão (coordenadas de tela), sempre dentro da
    tela: em cima, senão embaixo, senão à direita, senão à esquerda."""
    w, h = balao.width(), balao.height()
    x_c = min(max(blip.center().x() - w // 2, tela.left()), tela.right() - w + 1)
    y_c = min(max(blip.center().y() - h // 2, tela.top()), tela.bottom() - h + 1)
    candidatos = [
        QPoint(x_c, blip.top() - GAP - h),
        QPoint(x_c, blip.bottom() + GAP + 1),
        QPoint(blip.right() + GAP + 1, y_c),
        QPoint(blip.left() - GAP - w, y_c),
    ]
    for pt in candidatos:
        r = QRect(pt, balao)
        if tela.contains(r) and not r.intersects(blip):
            return pt
    return QPoint(x_c, min(max(candidatos[0].y(), tela.top()), tela.bottom() - h + 1))


Letra = tuple[str, bool, int]            # caractere, é pensamento, posição no texto


def quebrar(completo: list[tuple[str, bool]], fm: QFontMetrics, largura_max: int) -> list[list[Letra]]:
    """Linhas visuais do texto inteiro: quebra nos \\n e, se passar da largura,
    na última palavra que cabe. Cada letra guarda sua posição no texto."""
    linhas: list[list[Letra]] = [[]]
    i = 0
    for texto, pensa in completo:
        for c in texto:
            if c == "\n":
                linhas.append([])
            else:
                linhas[-1].append((c, pensa, i))
            i += 1
    saida: list[list[Letra]] = []
    for ln in linhas:
        atual: list[Letra] = []
        for letra in ln:
            atual.append(letra)
            if len(atual) > 1 and fm.horizontalAdvance("".join(c for c, _, _ in atual)) > largura_max:
                esp = max((j for j, l in enumerate(atual) if l[0] == " "), default=-1)
                if esp > 0:
                    saida.append(atual[:esp])
                    atual = atual[esp + 1:]
                else:
                    saida.append(atual[:-1])
                    atual = atual[-1:]
        saida.append(atual)
    return saida


class JanelaBalao(QWidget):
    def __init__(self):
        super().__init__(None, Qt.WindowType.FramelessWindowHint
                         | Qt.WindowType.WindowStaysOnTopHint
                         | Qt.WindowType.Tool
                         | Qt.WindowType.WindowDoesNotAcceptFocus
                         | Qt.WindowType.WindowTransparentForInput)
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self.setAttribute(Qt.WidgetAttribute.WA_ShowWithoutActivating)
        self.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents)
        self._fonte = QFont("Segoe UI", 10)
        self._fm = QFontMetrics(self._fonte)
        self._id: int | None = None
        self._linhas: list[list[Letra]] = []
        self._caixa = QSize()
        self._balao = None
        self._pop = Mola(1.0)
        self._ponta = QPointF()            # para onde o rabinho aponta (local)
        self._lado = "cima"

    def _medir(self, balao) -> None:
        self._linhas = quebrar(balao.completo or balao.trechos, self._fm, LARGURA_MAX)
        largura = max((self._fm.horizontalAdvance("".join(c for c, _, _ in ln)) for ln in self._linhas),
                      default=0)
        w = max(44, largura + 2 * PAD)
        h = len(self._linhas) * self._fm.lineSpacing() + 2 * PAD
        self._caixa = QSize(w, h)
        self.resize(w + 2 * RABO, h + 2 * RABO)

    def mostrar(self, balao, blip: QRect, tela: QRect, dt: float = 1 / 60) -> None:
        if balao.id != self._id:
            self._id = balao.id
            self._medir(balao)
            self._pop = Mola(POP_INICIO)
        mola_passo(self._pop, 1.0, dt, *POP_MOLA)
        pos = posicao_balao(blip, self._caixa, tela)
        caixa = QRect(pos, self._caixa)
        if caixa.bottom() < blip.top():
            self._lado = "cima"
        elif caixa.top() > blip.bottom():
            self._lado = "baixo"
        elif caixa.left() > blip.right():
            self._lado = "direita"
        else:
            self._lado = "esquerda"
        origem = pos - QPoint(RABO, RABO)
        c = blip.center()
        self._ponta = QPointF(c.x() - origem.x(), c.y() - origem.y())
        self._balao = balao
        if self.pos() != origem:
            self.move(origem)
        if not self.isVisible():
            self.show()
        self.update()

    def esconder(self) -> None:
        self._id = None
        self._balao = None
        if self.isVisible():
            self.hide()

    # ------------------------------------------------------------ desenho
    def _ancora(self, caixa: QRectF) -> QPointF:
        """Ponto da borda do balão mais perto do Blip (base do rabinho)."""
        px = min(max(self._ponta.x(), caixa.left() + 14), caixa.right() - 14)
        py = min(max(self._ponta.y(), caixa.top() + 12), caixa.bottom() - 12)
        return {"cima": QPointF(px, caixa.bottom()), "baixo": QPointF(px, caixa.top()),
                "direita": QPointF(caixa.left(), py), "esquerda": QPointF(caixa.right(), py)}[self._lado]

    def _forma(self, caixa: QRectF, ancora: QPointF, pensa: bool) -> QPainterPath:
        corpo = QPainterPath()
        if not pensa:
            corpo.addRoundedRect(caixa, 8, 8)
            d = {"cima": (0, 1), "baixo": (0, -1), "direita": (-1, 0), "esquerda": (1, 0)}[self._lado]
            perp = (d[1], d[0])
            a, b = ancora.x(), ancora.y()
            rabo = QPolygonF([QPointF(a - perp[0] * 6 - d[0] * 2, b - perp[1] * 6 - d[1] * 2),
                              QPointF(a + perp[0] * 6 - d[0] * 2, b + perp[1] * 6 - d[1] * 2),
                              QPointF(a + d[0] * (RABO - 1), b + d[1] * (RABO - 1))])
            p_rabo = QPainterPath()
            p_rabo.addPolygon(rabo)
            p_rabo.closeSubpath()
            return corpo.united(p_rabo).simplified()
        r = min(caixa.height() / 2, 14.0)
        corpo.addRoundedRect(caixa, r, r)
        n = max(2, int(caixa.width() // 24))
        passo = (caixa.width() - 20) / (n - 1)
        for i in range(n):
            x = caixa.left() + 10 + i * passo
            for y in (caixa.top() + 3, caixa.bottom() - 3):
                bolha = QPainterPath()
                bolha.addEllipse(QPointF(x, y), 10, 8)
                corpo = corpo.united(bolha)
        return corpo.simplified()

    def paintEvent(self, _ev) -> None:
        b = self._balao
        if b is None:
            return
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        p.setOpacity(max(0.0, min(1.0, b.opacidade)))
        caixa = QRectF(RABO, RABO, self._caixa.width(), self._caixa.height())
        ancora = self._ancora(caixa)
        p.translate(ancora)
        p.scale(self._pop.x, self._pop.x)
        p.translate(-ancora)
        pensa = b.pensamento
        borda = QColor(*(COR_PENSA if pensa else COR_CABECA))
        p.setPen(QPen(borda, 1.6))
        p.setBrush(QColor(*COR_VISOR))
        p.drawPath(self._forma(caixa, ancora, pensa))
        if pensa:                          # bolinhas no lugar do rabinho
            d = {"cima": (0, 1), "baixo": (0, -1), "direita": (-1, 0), "esquerda": (1, 0)}[self._lado]
            for dist, raio in ((5.0, 3.2), (10.5, 1.9)):
                p.drawEllipse(QPointF(ancora.x() + d[0] * dist, ancora.y() + d[1] * dist), raio, raio)
        # texto: só o que já apareceu, no lugar reservado
        n = sum(len(t) for t, _ in b.trechos)
        p.setFont(self._fonte)
        y = caixa.top() + PAD + self._fm.ascent()
        for ln in self._linhas:
            x = caixa.left() + PAD
            run, run_pensa = "", None
            for c, pz, i in ln:
                if i >= n:
                    break
                if run and pz != run_pensa:
                    x = self._texto(p, x, y, run, run_pensa or pensa)
                    run = ""
                run, run_pensa = run + c, pz
            if run:
                self._texto(p, x, y, run, run_pensa or pensa)
            y += self._fm.lineSpacing()
        p.end()

    def _texto(self, p: QPainter, x: float, y: float, texto: str, pensa: bool) -> float:
        p.setPen(QColor(*(COR_PENSA if pensa else COR_TEXTO)))
        p.drawText(QPointF(x, y), texto)
        return x + self._fm.horizontalAdvance(texto)
