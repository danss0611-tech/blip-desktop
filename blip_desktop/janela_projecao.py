"""A projeção da primeira vez: um painel de luz acima dele (a logo, a apresentação na voz dele e
as configurações), ligado ao LED por um feixe. Janela Qt de verdade, com campos Qt de verdade
dentro: Tab, Enter, Esc e leitor de tela funcionam. Ela pode pegar o foco: foi a pessoa que
clicou para ligá-lo.

Quem manda é a `PrimeiraVez` (primeira_vez.py): o app chama `aplicar(primeira, cabeça, área,
dt)` a cada quadro; a janela só desenha o estado e chama `pular`, `avancar` e `pronto`. Cada
escolha passa pelo `ao_mudar` (o `Aplicador.mudar`: grava e aplica na hora), então Fechar, Esc
ou Pronto valem o que está marcado — e o marcado já é o seguro.

O feixe é outra janelinha, transparente ao mouse: não pega clique fora do painel.

Peso (§5): só redesenha enquanto anima (feixe subindo, logo, painel abrindo ou recolhendo,
texto aparecendo); parada nas configurações, nada.
"""
from __future__ import annotations

import math

from PySide6.QtCore import QPointF, QRect, QRectF, Qt
from PySide6.QtGui import QColor, QFont, QLinearGradient, QPainter, QPen, QPolygonF
from PySide6.QtWidgets import (
    QButtonGroup, QCheckBox, QComboBox, QFormLayout, QHBoxLayout, QLabel, QLayout, QPushButton, QRadioButton,
    QStackedLayout, QVBoxLayout, QWidget,
)

from . import primeira_vez as pv
from . import textos
from .config import AGITACOES, Config
from .corpo import COR_BRILHO, COR_OLHOS, COR_PENSA, COR_VISOR
from .desenho_logo import desenhar_logo
from .textos import t

LARGURA = 470          # px lógicos
ALTURA_MIN = 230
FOLGA = 36             # do topo da cabeça até o painel: o feixe
MARGEM = 8             # da borda da área
PAD = 22
LETRA_S = 0.036        # como o balão
ABRIR_S = 0.25         # o painel abre no começo da logo
LOGO_H = 44            # altura-x da logo
FEIXE_MEIA = 0.28 * LARGURA

_ESTADOS = ("ligando", "logo", "apresentacao", "opcoes", "recolhendo")
_PAGINAS = ("logo", "apresentacao", "opcoes")


def _rgb(c, a: float = 1.0) -> str:
    return f"rgba({c[0]}, {c[1]}, {c[2]}, {round(255 * a)})"


ESTILO = f"""
QLabel, QCheckBox, QRadioButton {{ color: {_rgb(COR_BRILHO)}; font-family: "Segoe UI"; font-size: 10pt; }}
QLabel#dica {{ color: {_rgb(COR_PENSA)}; font-size: 9pt; }}
QLabel#titulo {{ font-size: 13pt; font-weight: 600; }}
QLabel#fala {{ font-size: 13pt; }}
QPushButton {{ color: {_rgb(COR_BRILHO)}; background: {_rgb(COR_OLHOS, 0.12)};
  border: 1px solid {_rgb(COR_OLHOS, 0.7)}; border-radius: 6px; padding: 5px 16px;
  font-family: "Segoe UI"; font-size: 10pt; }}
QPushButton:default {{ background: {_rgb(COR_OLHOS, 0.3)}; }}
QPushButton:focus {{ border: 2px solid {_rgb(COR_OLHOS)}; }}
QPushButton:hover {{ background: {_rgb(COR_OLHOS, 0.4)}; }}
QComboBox {{ font-family: "Segoe UI"; font-size: 10pt; }}
"""


def _cor(rgb, a: float = 1.0) -> QColor:
    c = QColor(*rgb)
    c.setAlphaF(max(0.0, min(1.0, a)))
    return c


class _Feixe(QWidget):
    """O feixe de luz do LED até o painel. Transparente ao mouse e sem foco."""

    def __init__(self):
        super().__init__(None, Qt.WindowType.FramelessWindowHint | Qt.WindowType.Tool
                         | Qt.WindowType.WindowStaysOnTopHint | Qt.WindowType.WindowTransparentForInput
                         | Qt.WindowType.WindowDoesNotAcceptFocus)
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self.setAttribute(Qt.WidgetAttribute.WA_ShowWithoutActivating)
        self._k = -1.0
        self._led = QPointF()

    def aplicar(self, led: QPointF, topo: float, k: float) -> bool:
        if k <= 0 or led.y() - topo < 4:
            if self.isVisible():
                self.hide()
            self._k = -1.0
            return False
        r = QRect(math.floor(led.x() - FEIXE_MEIA), math.floor(topo), math.ceil(2 * FEIXE_MEIA),
                  math.ceil(led.y() - topo) + 2)
        mudou = False
        if self.geometry() != r:
            self.setGeometry(r)
            mudou = True
        if not self.isVisible():
            self.show()
            mudou = True
        if mudou or abs(k - self._k) > 1e-4:
            self._k, self._led = k, QPointF(led.x() - r.x(), led.y() - r.y())
            self.update()
            return True
        return False

    def paintEvent(self, _ev) -> None:
        if self._k <= 0:
            return
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        lx, ly = self._led.x(), self._led.y()
        topo = ly - ly * self._k                         # sobe do LED até o painel
        meia = FEIXE_MEIA * (0.25 + 0.75 * self._k)
        g = QLinearGradient(0, topo, 0, ly)
        g.setColorAt(0.0, _cor(COR_OLHOS, 0.10))
        g.setColorAt(1.0, _cor(COR_OLHOS, 0.45))
        p.setPen(Qt.PenStyle.NoPen)
        p.setBrush(g)
        p.drawPolygon(QPolygonF([QPointF(lx - 2.5, ly), QPointF(lx + 2.5, ly),
                                 QPointF(lx + meia, topo), QPointF(lx - meia, topo)]))
        p.end()


class JanelaProjecao(QWidget):
    def __init__(self, cfg: Config, ao_mudar, parent=None):
        super().__init__(parent, Qt.WindowType.FramelessWindowHint | Qt.WindowType.Tool
                         | Qt.WindowType.WindowStaysOnTopHint)
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self.setWindowTitle(t("primeira.titulo"))
        self.setAccessibleName(t("primeira.titulo"))
        self.setStyleSheet(ESTILO)
        self._cfg, self._ao_mudar = cfg, ao_mudar
        self.feixe = _Feixe()
        self._p: pv.PrimeiraVez | None = None
        self.pagina = ""
        self._tela = 0
        self.texto_inteiro = ""
        self._t_letras = 0.0
        self._n = 0
        self._abertura = 0.0
        self._t_logo = 0.0
        self._led_x = 0.0

        raiz = QVBoxLayout(self)
        raiz.setContentsMargins(PAD, PAD, PAD, PAD)
        raiz.setSizeConstraint(QLayout.SizeConstraint.SetNoConstraint)   # cada página tem a sua altura
        self._conteudo = QWidget(self)
        raiz.addWidget(self._conteudo)
        self._pilha = QStackedLayout(self._conteudo)
        self._paginas = {"logo": self._pagina_logo(), "apresentacao": self._pagina_apresentacao(),
                         "opcoes": self._pagina_opcoes()}
        for nome in _PAGINAS:
            self._pilha.addWidget(self._paginas[nome])

    # ------------------------------------------------------------ páginas
    def _pagina_logo(self) -> QWidget:
        w = QWidget()
        w.setAccessibleName(t("primeira.logo"))       # a logo é desenho: o leitor de tela lê o nome
        v = QVBoxLayout(w)
        v.setContentsMargins(0, 0, 0, 0)
        v.addStretch(1)
        linha = QHBoxLayout()
        linha.addStretch(1)
        self.botao_pular = QPushButton(t("primeira.pular"))
        self.botao_pular.clicked.connect(self._pular)
        linha.addWidget(self.botao_pular)
        v.addLayout(linha)
        return w

    def _pagina_apresentacao(self) -> QWidget:
        w = QWidget()
        v = QVBoxLayout(w)
        v.setContentsMargins(0, 0, 0, 0)
        self.texto_apresentacao = QLabel()
        self.texto_apresentacao.setObjectName("fala")
        self.texto_apresentacao.setWordWrap(True)
        self.texto_apresentacao.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignTop)
        self.texto_apresentacao.setMinimumHeight(110)
        v.addWidget(self.texto_apresentacao)
        v.addStretch(1)
        linha = QHBoxLayout()
        pular = QPushButton(t("primeira.pular"))
        pular.clicked.connect(self._pular)
        linha.addWidget(pular)
        linha.addStretch(1)
        self.botao_avancar = QPushButton(t("primeira.avancar"))
        self.botao_avancar.setDefault(True)
        self.botao_avancar.clicked.connect(self._avancar)
        linha.addWidget(self.botao_avancar)
        v.addLayout(linha)
        return w

    def _pagina_opcoes(self) -> QWidget:
        cfg = self._cfg
        w = QWidget()
        v = QVBoxLayout(w)
        v.setContentsMargins(0, 0, 0, 0)
        v.setSpacing(4)
        titulo = QLabel(t("primeira.regras"))
        titulo.setObjectName("titulo")
        v.addWidget(titulo)
        self.campo_idioma = QComboBox()
        for i in textos.idiomas():
            self.campo_idioma.addItem(t(f"idioma.{i}"), i)
        self.campo_idioma.setCurrentIndex(max(0, self.campo_idioma.findData(cfg.idioma)))
        self.campo_idioma.currentIndexChanged.connect(
            lambda _i: self._ao_mudar("idioma", self.campo_idioma.currentData()))
        if self.campo_idioma.count() > 1:
            forma = QFormLayout()
            forma.addRow(t("opcoes.idioma"), self.campo_idioma)
            v.addLayout(forma)
        self.campo_programa = self._marcar(v, "primeira.programa", "ler_programa", "opcoes.ler_programa_dica")
        v.addSpacing(4)
        v.addWidget(QLabel(t("primeira.mexer")))
        linha = QHBoxLayout()
        grupo = QButtonGroup(w)
        self.campo_agitacao: dict[str, QRadioButton] = {}
        for a in AGITACOES:
            col = QVBoxLayout()
            r = QRadioButton(t(f"opcoes.agitacao.{a}"))
            r.setChecked(cfg.agitacao == a)
            r.toggled.connect(lambda sim, a=a: sim and self._ao_mudar("agitacao", a))
            grupo.addButton(r)
            col.addWidget(r)
            frase = QLabel(t(f"primeira.mexer.{a}"))
            frase.setObjectName("dica")
            frase.setWordWrap(True)
            frase.setIndent(22)
            col.addWidget(frase)
            linha.addLayout(col, 1)
            self.campo_agitacao[a] = r
        v.addLayout(linha)
        v.addSpacing(4)
        self.campo_rede = self._marcar(v, "primeira.rede", "rede_ligada", "opcoes.rede_dica")
        self.campo_procurar = self._marcar(v, "primeira.procurar", "procurar_versao",
                                           "opcoes.procurar_versao_dica")
        v.addSpacing(6)
        for chave in ("primeira.dica_atalho", "primeira.dica_clique", "primeira.depois"):
            d = QLabel(t(chave))
            d.setObjectName("dica")
            d.setWordWrap(True)
            v.addWidget(d)
        v.addSpacing(6)
        rodape = QHBoxLayout()
        rodape.addStretch(1)
        self.botao_pronto = QPushButton(t("primeira.pronto"))
        self.botao_pronto.setDefault(True)
        self.botao_pronto.clicked.connect(self._pronto)
        rodape.addWidget(self.botao_pronto)
        v.addLayout(rodape)
        return w

    def _marcar(self, v: QVBoxLayout, chave: str, campo: str, dica: str) -> QCheckBox:
        c = QCheckBox(t(chave))
        c.setChecked(bool(getattr(self._cfg, campo)))
        c.toggled.connect(lambda sim: self._ao_mudar(campo, sim))
        v.addWidget(c)
        d = QLabel(t(dica))
        d.setObjectName("dica")
        d.setWordWrap(True)
        d.setIndent(22)
        v.addWidget(d)
        return c

    # ------------------------------------------------------------ ações
    def _pular(self) -> None:
        if self._p is not None:
            self._p.pular()

    def _avancar(self) -> None:
        """Com o texto ainda aparecendo, completa; senão, a próxima tela."""
        if self._p is None:
            return
        if self.pagina == "apresentacao" and self._n < len(self.texto_inteiro):
            self._n = len(self.texto_inteiro)
            self.texto_apresentacao.setText(self.texto_inteiro)
            return
        self._p.avancar()

    def _pronto(self) -> None:
        if self._p is not None:
            self._p.pronto()

    def _fechar(self) -> None:
        """Fechar ou Esc nas opções: vale o que está marcado (de qualquer tela)."""
        p = self._p
        if p is None:
            return
        while p.estado in ("logo", "apresentacao"):
            p.pular()
        p.pronto()

    def keyPressEvent(self, ev) -> None:
        k = ev.key()
        if k == Qt.Key.Key_Escape:
            if self.pagina == "opcoes":
                self._pronto()
            else:
                self._pular()
        elif k in (Qt.Key.Key_Return, Qt.Key.Key_Enter):
            if self.pagina == "opcoes":
                self._pronto()
            elif self.pagina == "apresentacao":
                self._avancar()
            else:
                self._pular()
        else:
            super().keyPressEvent(ev)

    def closeEvent(self, ev) -> None:
        ev.ignore()                                  # quem esconde é o estado (recolhendo)
        self._fechar()

    # ------------------------------------------------------------ quadro
    def aplicar(self, primeira, cabeca, area, dt: float) -> bool:
        """Põe a janela no estado da `PrimeiraVez`. Devolve se redesenhou algo."""
        estado = primeira.estado if primeira is not None else None
        if estado not in _ESTADOS:
            self._esconder()
            return False
        self._p = primeira
        prog = primeira.progresso()
        if estado == "ligando":
            abertura, kf = 0.0, max(0.0, (prog - 0.5) / 0.5)
        elif estado == "logo":
            abertura, kf = min(1.0, prog * pv.LOGO_S / ABRIR_S), 1.0
            self._t_logo = prog * pv.LOGO_S
        elif estado == "recolhendo":
            abertura = kf = 1.0 - prog
        else:
            abertura, kf = 1.0, 1.0
        pintou = False
        pagina = "logo" if estado == "ligando" else (self.pagina if estado == "recolhendo" else estado)
        if pagina != self.pagina or (pagina == "apresentacao" and primeira.tela != self._tela):
            self._mostrar_pagina(pagina, primeira.tela)
            pintou = True
        x, y, w, h = cabeca
        led = QPointF(x + w / 2, y)
        r = self._retangulo(led, area)
        if self.geometry() != r:
            self.setGeometry(r)
        self._led_x = led.x() - r.x()
        if estado != "ligando" and not self.isVisible():
            self.show()
            self.raise_()
            self.activateWindow()
            pintou = True
        elif estado == "ligando" and self.isVisible():
            self.hide()
        aberto = abertura >= 1.0 and estado != "recolhendo"
        if self._conteudo.isVisible() != aberto:
            self._conteudo.setVisible(aberto)
            pintou = True
        if pagina == "apresentacao" and self._n < len(self.texto_inteiro):
            self._t_letras += dt
            n = min(len(self.texto_inteiro), 1 + int(self._t_letras / LETRA_S))
            if n != self._n:
                self._n = n
                self.texto_apresentacao.setText(self.texto_inteiro[:n])
                pintou = True
        anima = estado in ("ligando", "logo", "recolhendo") or abertura != self._abertura
        self._abertura = abertura
        if anima and self.isVisible():
            self.update()
            pintou = True
        pintou |= self.feixe.aplicar(led, r.bottom() + 1, kf)
        return pintou

    def _esconder(self) -> None:
        if self.isVisible():
            self.hide()
        self.feixe.aplicar(QPointF(), 0.0, 0.0)
        self._p = None

    def _mostrar_pagina(self, pagina: str, tela: int) -> None:
        self.pagina = pagina
        self._pilha.setCurrentWidget(self._paginas[pagina])
        if pagina == "apresentacao":
            self._tela = tela
            self.texto_inteiro = t(f"primeira.apresenta.{tela}")
            self.texto_apresentacao.setAccessibleName(self.texto_inteiro)
            self._t_letras, self._n = 0.0, 1
            self.texto_apresentacao.setText(self.texto_inteiro[:1])
            self.botao_avancar.setFocus()
        elif pagina == "opcoes":
            self.botao_pronto.setFocus()
        else:
            self.botao_pular.setFocus()

    def _retangulo(self, led: QPointF, area) -> QRect:
        pag = self._paginas.get(self.pagina) or self._paginas["logo"]
        lay = pag.layout()
        larg = LARGURA - 2 * PAD
        alto = lay.totalHeightForWidth(larg) if lay.hasHeightForWidth() else lay.sizeHint().height()
        alto = max(ALTURA_MIN, alto + 2 * PAD)
        ax, ay, aw, _ah = area
        x = min(max(led.x() - LARGURA / 2, ax + MARGEM), ax + aw - MARGEM - LARGURA)
        y = max(ay + MARGEM, led.y() - FOLGA - alto)
        return QRect(round(x), round(y), LARGURA, round(min(alto, led.y() - FOLGA - y)))

    # ------------------------------------------------------------ desenho
    def paintEvent(self, _ev) -> None:
        a = self._abertura
        if a <= 0:
            return
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        r = QRectF(self.rect()).adjusted(1.5, 1.5, -1.5, -1.5)
        ox, oy = min(max(self._led_x, r.left()), r.right()), r.bottom()
        p.translate(ox, oy)                          # abre e recolhe a partir do feixe
        p.scale(max(0.02, a), max(0.02, a))
        p.translate(-ox, -oy)
        p.setPen(QPen(_cor(COR_OLHOS, 0.85), 1.5))
        p.setBrush(_cor(COR_VISOR, 0.93))
        p.drawRoundedRect(r, 14, 14)
        p.setPen(QPen(_cor(COR_OLHOS, 0.22), 1.0))
        p.setBrush(Qt.BrushStyle.NoBrush)
        p.drawRoundedRect(r.adjusted(4, 4, -4, -4), 11, 11)
        if self.pagina == "logo":
            desenhar_logo(p, r.center().x(), r.center().y() - 18, LOGO_H, self._t_logo)
        p.end()


# ------------------------------------------------------------------ folha.py
_FOLHA: JanelaProjecao | None = None


def desenhar_na_tela(p: QPainter, comp, primeira, dt: float = 0.1) -> None:
    """Para a `folha.py`: a projeção (fora da tela) desenhada no pintor da tela inteira."""
    from PySide6.QtCore import QPoint
    global _FOLHA
    if _FOLHA is None:
        _FOLHA = JanelaProjecao(Config(), lambda c, v: None)
        for w in (_FOLHA, _FOLHA.feixe):
            w.setAttribute(Qt.WidgetAttribute.WA_DontShowOnScreen)
    j = _FOLHA
    j.aplicar(primeira, comp.cabeca(), comp.area, dt)
    for w in (j.feixe, j):
        if w.isVisible():
            w.render(p, QPoint(w.x(), w.y()))
