"""A projeção da primeira vez: um painel de luz acima dele (a logo, duas telas de apresentação e
os ajustes), ligado à cabeça por um feixe. Ele continua desligado (visor apagado, antenas
caídas): é o projetor que liga, e o texto é neutro, não é ele falando.

Janela Qt de verdade, com campos Qt de verdade dentro (Tab, Espaço, Enter, Esc e leitor de
tela funcionam); os campos são desenhados aqui (chave liga/desliga, botões em segmento,
bolinhas de página) para seguir o painel em vez do tema do Windows. Tudo centralizado.

Quem manda é a `PrimeiraVez` (primeira_vez.py): o app chama `aplicar(primeira, cabeça, área,
dt)` a cada quadro; a janela só desenha o estado e chama `pular`, `avancar` e `pronto`. Cada
escolha passa pelo `ao_mudar` (o `Aplicador.mudar`: grava e aplica na hora), então fechar, Esc
ou Começar valem o que está marcado.

Três janelas: o painel (pega clique e foco: a pessoa acabou de ligá-lo), o feixe e o convite
("Clique para ligar", enquanto ele espera desligado). As duas últimas são transparentes ao
mouse: não pegam clique fora do painel.

Peso (§5): `aplicar` devolve se algo animou neste quadro (o motor só corre a 60 q/s nesses);
parada nos ajustes, nada se redesenha.
"""
from __future__ import annotations

import math

from PySide6.QtCore import QPointF, QRect, QRectF, QSize, Qt, QVariantAnimation
from PySide6.QtGui import QColor, QFont, QLinearGradient, QPainter, QPainterPath, QPen, QPolygonF, QRadialGradient
from PySide6.QtWidgets import (
    QButtonGroup, QCheckBox, QComboBox, QHBoxLayout, QLabel, QLayout,
    QPushButton, QRadioButton, QSizePolicy, QStackedLayout, QVBoxLayout, QWidget,
)

from . import primeira_vez as pv
from . import textos
from .config import AGITACOES, Config
from .corpo import COR_BRILHO, COR_OLHOS
from .desenho_logo import desenhar_logo
from .textos import t

# ------------------------------------------------------------------ medidas (px lógicos)
LARGURA = 432          # o painel
BRILHO = 16            # margem da janela em volta do painel (o brilho da borda)
PAD_X, PAD_Y = 34, 28
RAIO = 18
FOLGA = 58             # do topo da cabeça até o painel: o feixe
MARGEM = 8             # da borda da área
LOGO_H = 46            # altura-x da logo
TROCA_S = 0.28         # o conteúdo de uma tela nova aparece
FEIXE_FONTE = 3.0      # meia largura do feixe onde ele sai da cabeça
FEIXE_ABRE = 0.36      # meia largura do feixe no painel, em larguras do painel

# ------------------------------------------------------------------ cores
FUNDO_TOPO, FUNDO_BASE = (17, 25, 42), (10, 15, 27)
COR_TITULO = COR_BRILHO
COR_TEXTO = (186, 198, 218)
COR_APAGADO = (116, 130, 156)
COR_TRILHO = (40, 54, 80)
COR_ESCURO = (10, 15, 27)

_ESTADOS = ("ligando", "logo", "apresentacao", "opcoes", "recolhendo")
_PAGINAS = ("logo", "apresentacao", "opcoes")


def _cor(rgb, a: float = 1.0) -> QColor:
    c = QColor(*rgb)
    c.setAlphaF(max(0.0, min(1.0, a)))
    return c


def _rgba(rgb, a: float = 1.0) -> str:
    return f"rgba({rgb[0]}, {rgb[1]}, {rgb[2]}, {round(255 * a)})"


def _sai(x: float) -> float:
    """Desacelera no fim (ease-out cúbico)."""
    x = max(0.0, min(1.0, x))
    return 1.0 - (1.0 - x) ** 3


def _entra(x: float) -> float:
    """Acelera no começo (ease-in cúbico)."""
    x = max(0.0, min(1.0, x))
    return x * x * x


def fonte(px: int, forte: bool = False, titulo: bool = False) -> QFont:
    """A letra do painel: Segoe UI Variable (Windows 11), Segoe UI no 10."""
    f = QFont()
    if titulo:
        f.setFamilies(["Segoe UI Variable Display Semibold", "Segoe UI Semibold", "Segoe UI"])
    elif forte:
        f.setFamilies(["Segoe UI Variable Text Semibold", "Segoe UI Semibold", "Segoe UI"])
    else:
        f.setFamilies(["Segoe UI Variable Text", "Segoe UI"])
    f.setPixelSize(px)
    f.setHintingPreference(QFont.HintingPreference.PreferVerticalHinting)
    return f


ESTILO = f"""
QLabel#titulo {{ color: {_rgba(COR_TITULO)}; }}
QLabel#corpo {{ color: {_rgba(COR_TEXTO)}; }}
QLabel#nota {{ color: {_rgba(COR_APAGADO)}; }}
QLabel#rotulo {{ color: {_rgba(COR_TITULO, 0.92)}; }}
QPushButton {{ border: 2px solid transparent; border-radius: 10px; padding: 0px 22px; min-height: 32px; }}
QPushButton#primario {{ background: {_rgba(COR_OLHOS)}; color: {_rgba(COR_ESCURO)}; }}
QPushButton#primario:hover {{ background: rgb(156, 232, 255); }}
QPushButton#primario:pressed {{ background: rgb(98, 196, 236); }}
QPushButton#primario:focus {{ border: 2px solid {_rgba(COR_BRILHO, 0.9)}; }}
QPushButton#discreto {{ background: transparent; color: {_rgba(COR_APAGADO)}; padding: 0px 16px; }}
QPushButton#discreto:hover {{ background: {_rgba(COR_OLHOS, 0.10)}; color: {_rgba(COR_TEXTO)}; }}
QPushButton#discreto:focus {{ border: 2px solid {_rgba(COR_OLHOS, 0.55)}; }}
QComboBox {{ color: {_rgba(COR_TITULO)}; background: {_rgba(COR_TRILHO)}; border: none; border-radius: 8px;
  padding: 4px 10px; }}
"""


# ------------------------------------------------------------------ campos desenhados
class Chave(QCheckBox):
    """Uma linha de ajuste: o texto à esquerda e a chave liga/desliga à direita. A linha
    inteira é clicável; continua um QCheckBox para o teclado e o leitor de tela."""

    ALTURA = 38

    def __init__(self, texto: str, dica: str = "", parent=None):
        super().__init__(texto, parent)
        self.setFont(fonte(14))
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setFocusPolicy(Qt.FocusPolicy.TabFocus)
        if dica:
            self.setToolTip(dica)
            self.setAccessibleDescription(dica)
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        self._k = 0.0
        self._anim = QVariantAnimation(self)
        self._anim.setDuration(140)
        self._anim.valueChanged.connect(self._mexeu)
        self.toggled.connect(self._animar)

    def sizeHint(self) -> QSize:
        return QSize(200, self.ALTURA)

    def minimumSizeHint(self) -> QSize:
        return self.sizeHint()

    def hitButton(self, _pos) -> bool:
        return True

    def setChecked(self, sim: bool) -> None:          # o valor inicial chega sem animar
        super().setChecked(sim)
        self._anim.stop()
        self._k = 1.0 if sim else 0.0
        self.update()

    def _animar(self, sim: bool) -> None:
        self._anim.stop()
        self._anim.setStartValue(self._k)
        self._anim.setEndValue(1.0 if sim else 0.0)
        self._anim.start()

    def _mexeu(self, v) -> None:
        self._k = float(v)
        self.update()

    def paintEvent(self, _ev) -> None:
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        w, h = self.width(), self.height()
        tw, th = 38.0, 22.0
        trilho = QRectF(w - tw - 2, (h - th) / 2, tw, th)
        p.setPen(_cor(COR_TITULO, 0.92))
        p.setFont(self.font())
        p.drawText(QRectF(0, 0, trilho.left() - 12, h),
                   Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter, self.text())
        k = self._k
        fundo = QColor.fromRgbF(*(a + (b - a) * k for a, b in zip(
            _cor(COR_TRILHO).getRgbF()[:3], _cor(COR_OLHOS).getRgbF()[:3])))
        p.setPen(Qt.PenStyle.NoPen)
        p.setBrush(fundo)
        p.drawRoundedRect(trilho, th / 2, th / 2)
        if self.hasFocus():
            p.setBrush(Qt.BrushStyle.NoBrush)
            p.setPen(QPen(_cor(COR_BRILHO, 0.85), 2))
            p.drawRoundedRect(trilho.adjusted(-3, -3, 3, 3), th / 2 + 3, th / 2 + 3)
            p.setPen(Qt.PenStyle.NoPen)
        r = th / 2 - 3
        cx = trilho.left() + th / 2 + k * (tw - th)
        p.setBrush(_cor(COR_ESCURO) if k > 0.5 else _cor(COR_TEXTO))
        p.drawEllipse(QPointF(cx, trilho.center().y()), r, r)
        p.end()


class Segmento(QRadioButton):
    """Um pedaço do seletor em segmentos (Calmo | Normal | Agitado). É um QRadioButton: as
    setas andam entre eles e o leitor de tela lê como opção."""

    def __init__(self, texto: str, parent=None):
        super().__init__(texto, parent)
        self.setFont(fonte(13, forte=True))
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setFocusPolicy(Qt.FocusPolicy.TabFocus)

    def sizeHint(self) -> QSize:
        return QSize(self.fontMetrics().horizontalAdvance(self.text()) + 24, 28)

    def hitButton(self, _pos) -> bool:
        return True

    def paintEvent(self, _ev) -> None:
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        r = QRectF(self.rect()).adjusted(2, 2, -2, -2)
        if self.isChecked():
            p.setPen(Qt.PenStyle.NoPen)
            p.setBrush(_cor(COR_OLHOS))
            p.drawRoundedRect(r, 7, 7)
        if self.hasFocus():
            p.setBrush(Qt.BrushStyle.NoBrush)
            p.setPen(QPen(_cor(COR_BRILHO, 0.85), 1.5))
            p.drawRoundedRect(r.adjusted(-1, -1, 1, 1), 8, 8)
        p.setPen(_cor(COR_ESCURO) if self.isChecked() else _cor(COR_TEXTO))
        p.setFont(self.font())
        p.drawText(r, Qt.AlignmentFlag.AlignCenter, self.text())
        p.end()


class Segmentos(QWidget):
    """O trilho escuro em volta dos segmentos."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.linha = QHBoxLayout(self)
        self.linha.setContentsMargins(2, 2, 2, 2)
        self.linha.setSpacing(0)

    def paintEvent(self, _ev) -> None:
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        p.setPen(Qt.PenStyle.NoPen)
        p.setBrush(_cor(COR_TRILHO))
        p.drawRoundedRect(QRectF(self.rect()), 9, 9)
        p.end()


class Pontos(QWidget):
    """As bolinhas de página: em que tela está, de quantas. Só desenho."""

    def __init__(self, total: int, parent=None):
        super().__init__(parent)
        self.total, self.atual = total, 0
        self.setFixedHeight(8)

    def sizeHint(self) -> QSize:
        return QSize(self.total * 18 + 12, 8)

    def marcar(self, i: int) -> None:
        if i != self.atual:
            self.atual = i
            self.update()

    def paintEvent(self, _ev) -> None:
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        p.setPen(Qt.PenStyle.NoPen)
        larg = [20.0 if i == self.atual else 6.0 for i in range(self.total)]
        x = (self.width() - sum(larg) - 6 * (self.total - 1)) / 2
        for i, w in enumerate(larg):
            p.setBrush(_cor(COR_OLHOS) if i == self.atual else _cor(COR_APAGADO, 0.55))
            p.drawRoundedRect(QRectF(x, 1, w, 6), 3, 3)
            x += w + 6
        p.end()


class Veu(QWidget):
    """A tela nova aparece de dentro do painel: um véu da cor do fundo por cima do conteúdo,
    que vai sumindo. (Um QGraphicsOpacityEffect faria o mesmo, mas numa janela transparente do
    Windows ele deixa o fundo do painel vazado enquanto anima.) Não pega clique."""

    def __init__(self, parent):
        super().__init__(parent)
        self.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents)
        self.k = 1.0
        self.hide()

    def paintEvent(self, _ev) -> None:
        a = 1.0 - self.k
        if a <= 0:
            return
        jan = self.parentWidget()
        topo, base = BRILHO - self.y(), jan.height() - BRILHO - self.y()
        g = QLinearGradient(0, topo, 0, base)                # o mesmo fundo do painel
        g.setColorAt(0.0, _cor(FUNDO_TOPO, a))
        g.setColorAt(1.0, _cor(FUNDO_BASE, a))
        p = QPainter(self)
        p.fillRect(self.rect(), g)
        p.end()


# ------------------------------------------------------------------ o feixe e o convite
class _Camada(QWidget):
    """Janela de luz: sem moldura, por cima, transparente ao mouse e sem foco."""

    def __init__(self):
        super().__init__(None, Qt.WindowType.FramelessWindowHint | Qt.WindowType.Tool
                         | Qt.WindowType.WindowStaysOnTopHint | Qt.WindowType.WindowTransparentForInput
                         | Qt.WindowType.WindowDoesNotAcceptFocus)
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self.setAttribute(Qt.WidgetAttribute.WA_ShowWithoutActivating)

    def _por(self, r: QRect) -> bool:
        mudou = False
        if self.geometry() != r:
            self.setGeometry(r)
            mudou = True
        if not self.isVisible():
            self.show()
            mudou = True
        return mudou

    def _tirar(self) -> None:
        if self.isVisible():
            self.hide()


class Feixe(_Camada):
    """O feixe de luz da cabeça até o painel: um cone de bordas macias, um brilho onde sai da
    cabeça e outro onde bate no painel."""

    def __init__(self):
        super().__init__()
        self._k = -1.0
        self._fonte = QPointF()
        self._abre = 0.0

    def aplicar(self, fonte_px: QPointF, topo: float, meia_topo: float, k: float) -> bool:
        if k <= 0 or fonte_px.y() - topo < 4:
            self._tirar()
            self._k = -1.0
            return False
        folga, maior = 18, FEIXE_ABRE * LARGURA          # a janela tem o tamanho do feixe aberto
        r = QRect(math.floor(fonte_px.x() - maior - folga), math.floor(topo - 6),
                  math.ceil(2 * (maior + folga)), math.ceil(fonte_px.y() - topo) + 6 + folga)
        mudou = self._por(r)
        if mudou or abs(k - self._k) > 1e-4 or abs(meia_topo - self._abre) > 0.05:
            self._k, self._abre = k, meia_topo
            self._fonte = QPointF(fonte_px.x() - r.x(), fonte_px.y() - r.y())
            self.update()
            return True
        return False

    def paintEvent(self, _ev) -> None:
        if self._k <= 0:
            return
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        p.setPen(Qt.PenStyle.NoPen)
        fx, fy = self._fonte.x(), self._fonte.y()
        alcance = fy - 6.0                             # até a borda de baixo do painel
        k = _sai(self._k)
        topo = fy - alcance * k
        meia = FEIXE_FONTE + (self._abre - FEIXE_FONTE) * k
        # cone em camadas: o miolo acumula, a borda fica macia
        for i in range(6):
            f = 1.0 - i * 0.15
            g = QLinearGradient(0, topo, 0, fy)
            g.setColorAt(0.0, _cor(COR_OLHOS, 0.020))
            g.setColorAt(0.7, _cor(COR_OLHOS, 0.045))
            g.setColorAt(1.0, _cor(COR_OLHOS, 0.085))
            p.setBrush(g)
            m = FEIXE_FONTE + (meia - FEIXE_FONTE) * f
            p.drawPolygon(QPolygonF([QPointF(fx - FEIXE_FONTE * f, fy), QPointF(fx + FEIXE_FONTE * f, fy),
                                     QPointF(fx + m, topo), QPointF(fx - m, topo)]))
        # onde sai da cabeça
        g = QRadialGradient(QPointF(fx, fy), 15)
        g.setColorAt(0.0, _cor(COR_OLHOS, 0.75))
        g.setColorAt(0.3, _cor(COR_OLHOS, 0.30))
        g.setColorAt(1.0, _cor(COR_OLHOS, 0.0))
        p.setBrush(g)
        p.drawEllipse(QPointF(fx, fy), 15, 15)
        p.setBrush(_cor(COR_BRILHO, 0.95))
        p.drawEllipse(QPointF(fx, fy), 2.2, 2.2)
        # onde bate no painel
        if k > 0.98:
            p.save()
            p.translate(fx, topo)
            p.scale(1.0, 0.16)
            g = QRadialGradient(QPointF(0, 0), meia)
            g.setColorAt(0.0, _cor(COR_OLHOS, 0.30))
            g.setColorAt(1.0, _cor(COR_OLHOS, 0.0))
            p.setBrush(g)
            p.drawEllipse(QPointF(0, 0), meia, meia)
            p.restore()
        p.end()


class Convite(_Camada):
    """"Clique para ligar": uma etiqueta pequena acima dele, enquanto espera desligado."""

    def __init__(self):
        super().__init__()
        self._a = -1.0
        self.texto = t("primeira.convite")
        self.setFont(fonte(12, forte=True))

    def aplicar(self, cabeca, a: float) -> bool:
        if a <= 0:
            self._tirar()
            self._a = -1.0
            return False
        fm = self.fontMetrics()
        w, h = fm.horizontalAdvance(self.texto) + 44, 28 + 6     # +6: sobe um pouco ao aparecer
        x, y, cw, _ch = cabeca
        r = QRect(round(x + cw / 2 - w / 2), round(y - 16 - h), w, h)
        mudou = self._por(r)
        if mudou or abs(a - self._a) > 1e-3:
            self._a = a
            self.update()
            return True
        return False

    def paintEvent(self, _ev) -> None:
        if self._a <= 0:
            return
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        p.setOpacity(_sai(self._a))
        r = QRectF(self.rect()).adjusted(0.5, 0.5, -0.5, -6.5).translated(0, 6 * (1 - _sai(self._a)))
        p.setPen(QPen(_cor(COR_OLHOS, 0.35), 1))
        p.setBrush(_cor(FUNDO_BASE, 0.92))
        p.drawRoundedRect(r, r.height() / 2, r.height() / 2)
        # o símbolo de ligar
        c, raio = QPointF(r.left() + 16, r.center().y()), 5.0
        pen = QPen(_cor(COR_OLHOS), 1.6, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap)
        p.setPen(pen)
        p.setBrush(Qt.BrushStyle.NoBrush)
        p.drawArc(QRectF(c.x() - raio, c.y() - raio, 2 * raio, 2 * raio), 120 * 16, -240 * 16)
        p.drawLine(QPointF(c.x(), c.y() - raio - 1), QPointF(c.x(), c.y() - 1))
        p.setPen(_cor(COR_TITULO))
        p.setFont(self.font())
        p.drawText(r.adjusted(28, 0, -10, 0), Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter, self.texto)
        p.end()


# ------------------------------------------------------------------ o painel
class JanelaProjecao(QWidget):
    def __init__(self, cfg: Config, ao_mudar, parent=None):
        super().__init__(parent, Qt.WindowType.FramelessWindowHint | Qt.WindowType.Tool
                         | Qt.WindowType.WindowStaysOnTopHint)
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self.setWindowTitle(t("primeira.titulo"))
        self.setAccessibleName(t("primeira.titulo"))
        self.setStyleSheet(ESTILO)
        self.setFocusPolicy(Qt.FocusPolicy.StrongFocus)
        self._cfg, self._ao_mudar = cfg, ao_mudar
        self.feixe = Feixe()
        self.convite = Convite()
        self._p: pv.PrimeiraVez | None = None
        self.pagina = ""
        self._tela = 0
        self._abertura = 0.0
        self._t_logo = -1.0
        self._t_troca = TROCA_S
        self._ancora_x = 0.0
        self._altura = 0

        raiz = QVBoxLayout(self)
        raiz.setContentsMargins(BRILHO + PAD_X, BRILHO + PAD_Y, BRILHO + PAD_X, BRILHO + PAD_Y)
        raiz.setSizeConstraint(QLayout.SizeConstraint.SetNoConstraint)
        self._conteudo = QWidget(self)
        raiz.addWidget(self._conteudo)
        self._pilha = QStackedLayout(self._conteudo)
        self._paginas = {"logo": self._pagina_logo(), "apresentacao": self._pagina_apresentacao(),
                         "opcoes": self._pagina_opcoes()}
        for nome in _PAGINAS:
            self._pilha.addWidget(self._paginas[nome])
        self.veu = Veu(self)                                 # por cima do conteúdo

    # ------------------------------------------------------------ páginas
    def _pagina_logo(self) -> QWidget:
        w = QWidget()
        w.setAccessibleName(t("primeira.logo"))       # a logo é desenho: o leitor de tela lê o nome
        w.setCursor(Qt.CursorShape.PointingHandCursor)
        return w

    def _rodape(self, v: QVBoxLayout, indice: int, botoes: list[QPushButton]) -> Pontos:
        pontos = Pontos(pv.TELAS + 1)
        pontos.marcar(indice)
        v.addWidget(pontos)
        v.addSpacing(20)
        linha = QHBoxLayout()
        linha.setSpacing(8)
        linha.addStretch(1)
        for b in botoes:
            linha.addWidget(b)
        linha.addStretch(1)
        v.addLayout(linha)
        return pontos

    def _botao(self, chave: str, primario: bool, acao) -> QPushButton:
        b = QPushButton(t(chave))
        b.setObjectName("primario" if primario else "discreto")
        b.setFont(fonte(14, forte=True))
        b.setCursor(Qt.CursorShape.PointingHandCursor)
        b.setAutoDefault(False)
        b.clicked.connect(acao)
        return b

    def _pagina_apresentacao(self) -> QWidget:
        w = QWidget()
        v = QVBoxLayout(w)
        v.setContentsMargins(0, 0, 0, 0)
        v.setSpacing(0)
        v.addStretch(1)
        self.titulo_apresentacao = QLabel()
        self.titulo_apresentacao.setObjectName("titulo")
        self.titulo_apresentacao.setFont(fonte(22, titulo=True))
        self.titulo_apresentacao.setAlignment(Qt.AlignmentFlag.AlignHCenter)
        v.addWidget(self.titulo_apresentacao)
        v.addSpacing(12)
        self.texto_apresentacao = QLabel()
        self.texto_apresentacao.setObjectName("corpo")
        self.texto_apresentacao.setFont(fonte(15))
        self.texto_apresentacao.setWordWrap(True)
        self.texto_apresentacao.setAlignment(Qt.AlignmentFlag.AlignHCenter | Qt.AlignmentFlag.AlignTop)
        self.texto_apresentacao.setTextFormat(Qt.TextFormat.PlainText)
        v.addWidget(self.texto_apresentacao)
        v.addStretch(1)
        self.botao_pular = self._botao("primeira.pular", False, self._pular)
        self.botao_avancar = self._botao("primeira.avancar", True, self._avancar)
        self.botao_avancar.setDefault(True)
        self.pontos_apresentacao = self._rodape(v, 0, [self.botao_pular, self.botao_avancar])
        return w

    def _pagina_opcoes(self) -> QWidget:
        cfg = self._cfg
        w = QWidget()
        v = QVBoxLayout(w)
        v.setContentsMargins(0, 0, 0, 0)
        v.setSpacing(0)
        titulo = QLabel(t("primeira.regras"))
        titulo.setObjectName("titulo")
        titulo.setFont(fonte(22, titulo=True))
        titulo.setAlignment(Qt.AlignmentFlag.AlignHCenter)
        v.addWidget(titulo)
        v.addSpacing(16)
        self.campo_idioma = QComboBox()
        self.campo_idioma.setFont(fonte(14))
        for i in textos.idiomas():
            self.campo_idioma.addItem(t(f"idioma.{i}"), i)
        self.campo_idioma.setCurrentIndex(max(0, self.campo_idioma.findData(cfg.idioma)))
        self.campo_idioma.currentIndexChanged.connect(
            lambda _i: self._ao_mudar("idioma", self.campo_idioma.currentData()))
        if self.campo_idioma.count() > 1:
            v.addLayout(self._linha(t("opcoes.idioma"), self.campo_idioma))
        self.campo_programa = self._chave(v, "primeira.programa", "ler_programa", "opcoes.ler_programa_dica")
        self.campo_agitacao: dict[str, QRadioButton] = {}
        seg = Segmentos()
        grupo = QButtonGroup(seg)
        for a in AGITACOES:
            r = Segmento(t(f"opcoes.agitacao.{a}"))
            r.setChecked(cfg.agitacao == a)
            r.toggled.connect(lambda sim, a=a: sim and self._ao_mudar("agitacao", a))
            grupo.addButton(r)
            seg.linha.addWidget(r)
            self.campo_agitacao[a] = r
        v.addLayout(self._linha(t("primeira.mexer"), seg))
        self.campo_rede = self._chave(v, "primeira.rede", "rede_ligada", "opcoes.rede_dica")
        self.campo_procurar = self._chave(v, "primeira.procurar", "procurar_versao", "opcoes.procurar_versao_dica")
        v.addSpacing(14)
        nota = QLabel(t("primeira.depois"))
        nota.setObjectName("nota")
        nota.setFont(fonte(12))
        nota.setAlignment(Qt.AlignmentFlag.AlignHCenter)
        nota.setWordWrap(True)
        v.addWidget(nota)
        v.addStretch(1)
        v.addSpacing(18)
        self.botao_pronto = self._botao("primeira.pronto", True, self._pronto)
        self.botao_pronto.setDefault(True)
        self.pontos_opcoes = self._rodape(v, pv.TELAS, [self.botao_pronto])
        return w

    def _linha(self, texto: str, campo: QWidget) -> QHBoxLayout:
        linha = QHBoxLayout()
        linha.setContentsMargins(0, 0, 0, 0)
        rot = QLabel(texto)
        rot.setObjectName("rotulo")
        rot.setFont(fonte(14))
        rot.setBuddy(campo)
        rot.setFixedHeight(Chave.ALTURA)
        linha.addWidget(rot)
        linha.addStretch(1)
        linha.addWidget(campo, 0, Qt.AlignmentFlag.AlignVCenter)
        return linha

    def _chave(self, v: QVBoxLayout, chave: str, campo: str, dica: str) -> Chave:
        c = Chave(t(chave), t(dica))
        c.setChecked(bool(getattr(self._cfg, campo)))
        c.toggled.connect(lambda sim: self._ao_mudar(campo, sim))
        v.addWidget(c)
        return c

    # ------------------------------------------------------------ ações
    def _pular(self) -> None:
        if self._p is not None:
            self._p.pular()

    def _avancar(self) -> None:
        if self._p is not None:
            self._p.avancar()

    def _pronto(self) -> None:
        if self._p is not None:
            self._p.pronto()

    def _fechar(self) -> None:
        """Fechar ou Esc nos ajustes: vale o que está marcado (de qualquer tela)."""
        p = self._p
        if p is None:
            return
        while p.estado in ("logo", "apresentacao"):
            p.pular()
        p.pronto()

    def mousePressEvent(self, ev) -> None:
        if self.pagina == "logo" and ev.button() == Qt.MouseButton.LeftButton:
            self._pular()                              # a logo inteira é o "pular"
            return
        super().mousePressEvent(ev)

    def keyPressEvent(self, ev) -> None:
        k = ev.key()
        if k == Qt.Key.Key_Escape:
            if self.pagina == "opcoes":
                self._pronto()
            else:
                self._pular()
        elif k in (Qt.Key.Key_Return, Qt.Key.Key_Enter):
            foco = self.focusWidget()
            if isinstance(foco, QPushButton) and foco.isVisible():
                foco.click()                               # Enter no botão com foco (Tab até ele)
            elif self.pagina == "opcoes":
                self._pronto()
            elif self.pagina == "apresentacao":
                self._avancar()
            else:
                self._pular()
        elif k == Qt.Key.Key_Space and self.pagina == "logo":
            self._pular()
        else:
            super().keyPressEvent(ev)

    def closeEvent(self, ev) -> None:
        ev.ignore()                                  # quem esconde é o estado (recolhendo)
        self._fechar()

    # ------------------------------------------------------------ quadro
    def aplicar(self, primeira, cabeca, area, dt: float) -> bool:
        """Põe as janelas no estado da `PrimeiraVez`. Devolve se algo animou (redesenhou)."""
        estado = primeira.estado if primeira is not None else None
        anima = False
        if estado == "desligado" and primeira is not None:
            anima |= self.convite.aplicar(cabeca, primeira.convite())
        else:
            self.convite.aplicar(cabeca, 0.0)
        if estado not in _ESTADOS:
            self._esconder()
            return anima
        self._p = primeira
        prog = primeira.progresso()
        if estado == "ligando":
            abertura, kf = 0.0, _sai(max(0.0, (prog - 0.25) / 0.75))
        elif estado == "logo":
            abertura, kf = min(1.0, primeira.tempo() / pv.ABRIR_S), 1.0
        elif estado == "recolhendo":
            fecha = min(1.0, prog / 0.7)                # o painel fecha; depois o feixe desce
            abertura, kf = 1.0 - fecha, 1.0 - max(0.0, (prog - 0.55) / 0.45)
        else:
            abertura, kf = 1.0, 1.0
        pagina = "logo" if estado == "ligando" else (self.pagina if estado == "recolhendo" else estado)
        if pagina != self.pagina or (pagina == "apresentacao" and primeira.tela != self._tela):
            self._mostrar_pagina(pagina, primeira.tela)
            anima = True
        r, painel = self._retangulo(cabeca, area)
        if self.geometry() != r:
            self.setGeometry(r)
        x, y, w, _h = cabeca
        fonte_px = QPointF(x + w / 2, y + 1)
        self._ancora_x = min(max(fonte_px.x(), painel.left() + RAIO), painel.right() - RAIO) - r.x()
        if estado != "ligando" and not self.isVisible():
            self.show()
            self.raise_()
            self.activateWindow()
            anima = True
        elif estado == "ligando" and self.isVisible():
            self.hide()
        aberto = abertura >= 1.0 and estado != "recolhendo"
        if self._conteudo.isVisible() != aberto:
            self._conteudo.setVisible(aberto)
            if aberto:
                self._t_troca = 0.0 if self.pagina != "logo" else TROCA_S
                self._focar()
            else:
                self.veu.hide()
            anima = True
        anima |= self._passo_troca(dt if aberto else 0.0)
        t_logo = primeira.tempo() - pv.ABRIR_S if estado == "logo" else -1.0
        if abertura != self._abertura or (pagina == "logo" and t_logo != self._t_logo):
            anima = True
            if self.isVisible():
                self.update()
        self._abertura, self._t_logo = abertura, t_logo
        meia = FEIXE_ABRE * LARGURA * (0.25 + 0.75 * _sai(min(1.0, abertura / 0.45))) if abertura > 0 \
            else FEIXE_ABRE * LARGURA * 0.25
        anima |= self.feixe.aplicar(fonte_px, painel.bottom() - 1, meia, kf)
        return anima or estado in ("ligando", "recolhendo")      # (o LED acende antes do feixe)

    def _passo_troca(self, dt: float) -> bool:
        """O conteúdo de uma tela nova aparece devagar (o véu some), sem letra a letra."""
        if self._t_troca >= TROCA_S:
            return False
        self._t_troca = min(TROCA_S, self._t_troca + dt)
        k = _sai(self._t_troca / TROCA_S)
        v = self.veu
        if k >= 1.0:
            v.hide()                                   # parado: nada por cima
            return True
        folga = 8                                      # cobre também o anel de foco das bordas
        r = QRect(BRILHO + PAD_X - folga, BRILHO + PAD_Y - folga,
                  self.width() - 2 * (BRILHO + PAD_X - folga), self.height() - 2 * (BRILHO + PAD_Y - folga))
        if v.geometry() != r:
            v.setGeometry(r)
        v.k = k
        if not v.isVisible():
            v.show()
            v.raise_()
        v.update()
        return True

    def _esconder(self) -> None:
        if self.isVisible():
            self.hide()
        self.feixe.aplicar(QPointF(), 0.0, 0.0, 0.0)
        self._p = None

    def _focar(self) -> None:
        if self.pagina == "apresentacao":
            self.botao_avancar.setFocus()
        elif self.pagina == "opcoes":
            self.botao_pronto.setFocus()
        else:
            self.setFocus()

    def _mostrar_pagina(self, pagina: str, tela: int) -> None:
        self.pagina = pagina
        self._pilha.setCurrentWidget(self._paginas[pagina])
        if pagina == "apresentacao":
            self._tela = tela
            self.titulo_apresentacao.setText(t(f"primeira.apresenta.{tela}.titulo"))
            self.texto_apresentacao.setText(t(f"primeira.apresenta.{tela}"))
            self.pontos_apresentacao.marcar(tela - 1)
            self._paginas[pagina].layout().activate()  # o texto novo pode ter outra altura: já
        self._t_troca = 0.0 if pagina != "logo" else TROCA_S
        self._passo_troca(0.0)
        self._focar()

    def _medir(self) -> int:
        """A altura do painel: a da tela mais alta (todas do mesmo tamanho, nada pula)."""
        if not self._altura:
            self.ensurePolished()                      # o min-height dos botões vem do estilo
            larg = LARGURA - 2 * PAD_X
            alto = 0
            for pag in self._paginas.values():
                lay = pag.layout()
                if lay is None:
                    continue
                lay.activate()
                h = lay.totalHeightForWidth(larg) if lay.hasHeightForWidth() else lay.sizeHint().height()
                alto = max(alto, h)
            self._altura = alto + 2 * PAD_Y
        return self._altura

    def _retangulo(self, cabeca, area) -> tuple[QRect, QRect]:
        """A janela (com a margem do brilho) e o painel dentro dela, em coordenadas da tela."""
        alto = self._medir()
        x, y, w, _h = cabeca
        ax, ay, aw, _ah = area
        meio = x + w / 2
        px = min(max(meio - LARGURA / 2, ax + MARGEM), ax + aw - MARGEM - LARGURA)
        py = max(ay + MARGEM, y - FOLGA - alto)
        painel = QRect(round(px), round(py), LARGURA, round(min(alto, y - FOLGA - py)))
        return painel.adjusted(-BRILHO, -BRILHO, BRILHO, BRILHO), painel

    # ------------------------------------------------------------ desenho
    def _forma(self) -> QRectF | None:
        """O retângulo do painel agora: abre como uma linha que cresce na ponta do feixe e
        depois sobe; recolhe ao contrário."""
        a = self._abertura
        if a <= 0:
            return None
        cheio = QRectF(self.rect()).adjusted(BRILHO, BRILHO, -BRILHO, -BRILHO)
        fase_l, fase_a = min(1.0, a / 0.45), max(0.0, (a - 0.45) / 0.55)
        kl, ka = _sai(fase_l), _sai(fase_a)
        meio = self._ancora_x + (cheio.center().x() - self._ancora_x) * kl
        w = 6 + (cheio.width() - 6) * kl
        h = 3 + (cheio.height() - 3) * ka
        return QRectF(meio - w / 2, cheio.bottom() - h, w, h)

    def paintEvent(self, _ev) -> None:
        r = self._forma()
        if r is None:
            return
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        raio = min(RAIO, r.height() / 2, r.width() / 2)
        caminho = QPainterPath()
        caminho.addRoundedRect(r, raio, raio)
        # o brilho em volta (luz, não contorno): camadas largas e fracas
        p.setBrush(Qt.BrushStyle.NoBrush)
        for larg, alfa in ((14, 0.025), (9, 0.04), (5, 0.06)):
            p.setPen(QPen(_cor(COR_OLHOS, alfa), larg))
            p.drawPath(caminho)
        g = QLinearGradient(0, r.top(), 0, r.bottom())
        g.setColorAt(0.0, _cor(FUNDO_TOPO, 0.97))
        g.setColorAt(1.0, _cor(FUNDO_BASE, 0.97))
        p.setPen(Qt.PenStyle.NoPen)
        p.fillPath(caminho, g)
        # a borda: mais acesa embaixo, onde o feixe bate
        borda = QLinearGradient(0, r.top(), 0, r.bottom())
        borda.setColorAt(0.0, _cor(COR_OLHOS, 0.22))
        borda.setColorAt(1.0, _cor(COR_OLHOS, 0.55))
        p.setPen(QPen(borda, 1.2))
        p.setBrush(Qt.BrushStyle.NoBrush)
        p.drawPath(caminho)
        if self.pagina == "logo" and self._t_logo >= 0 and self._abertura >= 1.0:
            conteudo = r.adjusted(PAD_X, PAD_Y, -PAD_X, -PAD_Y)
            desenhar_logo(p, conteudo.center().x(), conteudo.center().y() - 6, LOGO_H, self._t_logo)
        p.end()


# ------------------------------------------------------------------ folha.py
_FOLHA: JanelaProjecao | None = None


def desenhar_na_tela(p: QPainter, comp, primeira, dt: float = 0.1) -> None:
    """Para a `folha.py`: a projeção (fora da tela) desenhada no pintor da tela inteira."""
    from PySide6.QtCore import QPoint
    global _FOLHA
    if _FOLHA is None:
        _FOLHA = JanelaProjecao(Config(), lambda c, v: None)
        for w in (_FOLHA, _FOLHA.feixe, _FOLHA.convite):
            w.setAttribute(Qt.WidgetAttribute.WA_DontShowOnScreen)
    j = _FOLHA
    j.aplicar(primeira, comp.cabeca(), comp.area, dt)
    for w in (j.feixe, j, j.convite):
        if w.isVisible():
            w.render(p, QPoint(w.x(), w.y()))
