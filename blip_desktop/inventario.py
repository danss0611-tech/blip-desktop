"""Inventário do botão direito: uma caixinha no estilo do balão de fala (corpo escuro em
degradê, borda fina, bico para a cabeça, pop de mola) com os objetos que o Blip empresta.

Apertar num objeto tira ele do inventário: ele nasce na mão do mouse (o Comportamento
cuida da física) e a caixinha some enquanto o botão está apertado; soltar larga o objeto.
Sem mexer o mouse por perto, a caixinha fecha sozinha.

Os acessórios (chapéus; depois fones e fantasias) não entram no carrossel um a um: entra
o cabide, e clicar nele abre a arara: uma coluna que cresce do próprio inventário, para
cima, em cima do cabide (os dois viram uma forma só, um "T"). A janela cresce para cima o
tanto que a coluna precisa e volta ao tamanho de antes quando ela recolhe.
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
from .arara import CABIDE, Arara, Linha, agrupar, categoria_de, rolagem_max
from .comportamento import ARRASTO_PX
from .desenho_aderecos import desenhar_adereco
from .desenho_arara import desenhar_cabide, forma_com_coluna, icone_acessorio
from .mola import Mola, mola_passo

CELULA = QSize(52, 58)
ENTRE = 4
FOLGA = (10, 8)                      # lados, cima/embaixo
U_ICONE = 3.0
FECHA_S = 5.0                        # sem o mouse por perto, fecha
SETA = 14                            # largura da área de cada seta
VISIVEIS = 3
GIRO_MOLA = (4.0, 0.5)               # a setinha do cabide vira com um quique
COL_LARG = CELULA.width() + 12       # a coluna da arara
COL_TOPO = 18                        # a setinha ^ no alto da coluna
COL_TITULO = 15
COL_PE = 6                           # entre o último item e a borda do inventário
COL_VISIVEIS = 3                     # itens à vista antes de rolar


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
        self._aperto = (0.0, 0.0)
        self._giro = Mola(0.0)                                   # setinha do cabide: 0 cima, 1 baixo
        self.arara = Arara()                                     # a física da coluna
        self._linhas: list[Linha] = []
        self._extra = 0                                          # px que a janela cresceu para cima
        self._col_cx: float | None = None                        # meio da coluna (caixa)
        self._sobre_col = -1
        self._sobre_topo = False
        fonte_t = QFont(fonte)
        fonte_t.setPointSizeF(6.5)
        fonte_t.setBold(True)
        self._fonte_titulo = fonte_t

    # ------------------------------------------------------------ estado
    @property
    def saindo(self) -> bool:
        return self._aberto and self._saindo

    @property
    def aberto(self) -> bool:
        """Mostrando a caixinha (não conta o instante em que o objeto está na mão)."""
        return self._aberto and self._pegado is None

    @property
    def _topo(self) -> int:
        """Onde a caixa começa, dentro da janela (a coluna aberta empurra para baixo)."""
        return MARGEM + self._extra

    def _celula(self, i: int) -> QRectF:
        """A célula na posição i (0..2; fora disso, as que entram e saem deslizando)."""
        x = FOLGA[0] + SETA + i * (CELULA.width() + ENTRE)
        return QRectF(MARGEM + x, self._topo + FOLGA[1], CELULA.width(), CELULA.height())

    def _seta(self, lado: int) -> QRectF:
        x = FOLGA[0] - 4 if lado < 0 else self._tam.width() - FOLGA[0] - SETA + 4
        return QRectF(MARGEM + x, self._topo + FOLGA[1], SETA, CELULA.height())

    # ------------------------------------------------------------ a coluna da arara
    @property
    def arara_aberta(self) -> bool:
        return self.arara.aberta

    @property
    def linhas_arara(self) -> list[Linha]:
        return list(self._linhas)

    def _col_conteudo(self) -> float:
        return sum(COL_TITULO if l.tipo == "titulo" else CELULA.height() for l in self._linhas)

    def _col_visivel(self) -> float:
        teto = COL_VISIVEIS * CELULA.height() + (COL_TITULO if self._linhas else 0)
        return min(self._col_conteudo(), teto)

    def _col_altura_cheia(self) -> float:
        return COL_TOPO + self._col_visivel() + COL_PE

    def _col_rolagem_max(self) -> float:
        return rolagem_max(self._col_conteudo(), self._col_visivel())

    def _col_x(self) -> float | None:
        """O meio da coluna, em coordenadas da caixa: em cima do cabide (segue o deslize do
        carrossel); None se o cabide não está à vista."""
        car = self.carrossel
        for i, j in enumerate(car.indices()):
            if self._itens[j][0] == CABIDE:
                x = FOLGA[0] + SETA + i * (CELULA.width() + ENTRE) + CELULA.width() / 2
                x += car.desliza * (CELULA.width() + ENTRE)
                folga = COL_LARG / 2 + 14
                return max(folga, min(self._tam.width() - folga, x))
        return None

    def _col_rect(self) -> QRectF | None:
        """A coluna agora (com a abertura da mola), em coordenadas da caixa; a base é a
        borda de cima do inventário (y = 0)."""
        cx = self._col_cx
        if cx is None or not self.arara.visivel:
            return None
        h = self._col_altura_cheia() * self.arara.abertura
        return QRectF(cx - COL_LARG / 2, -h, COL_LARG, h)

    def _col_janela(self) -> QRectF | None:
        """A coluna em coordenadas da janela."""
        r = self._col_rect()
        return None if r is None else r.translated(MARGEM, self._topo)

    def caixa_coluna(self) -> QRectF | None:
        """A coluna na tela (None fechada)."""
        r = self._col_rect()
        return None if r is None else r.translated(self._pos.x(), self._pos.y())

    def _col_lista(self) -> QRectF | None:
        """A faixa onde os itens aparecem (janela), sem a setinha do alto."""
        r = self._col_janela()
        if r is None:
            return None
        return QRectF(r.left(), r.top() + COL_TOPO, r.width(), max(0.0, r.height() - COL_TOPO - COL_PE + 2))

    def _col_seta(self) -> QRectF | None:
        r = self._col_janela()
        return None if r is None else QRectF(r.left(), r.top(), r.width(), COL_TOPO + 2)

    def _linha_rect(self, i: int) -> QRectF:
        """A linha i da arara (janela), já com a rolagem; presa ao alto da coluna."""
        r = self._col_janela()
        if r is None:
            return QRectF()
        y = r.top() + COL_TOPO - self.arara.rolagem
        for j, l in enumerate(self._linhas):
            alt = COL_TITULO if l.tipo == "titulo" else CELULA.height()
            if j == i:
                return QRectF(r.left() + (COL_LARG - CELULA.width()) / 2, y, CELULA.width(), alt)
            y += alt
        return QRectF()

    def centro_da_linha(self, i: int) -> QPointF:
        return self._linha_rect(i).center()

    def _linha_em(self, pos: QPointF) -> int:
        lista = self._col_lista()
        if lista is None or not self.arara.aberta or not self._dentro(lista, pos):
            return -1
        for i, l in enumerate(self._linhas):
            if l.tipo == "item" and self._dentro(self._linha_rect(i), pos):
                return i
        return -1

    def _alternar_arara(self) -> None:
        if self.arara.aberta:
            self.arara.fechar()
            return
        self._linhas = agrupar(self._comp.itens_acessorios())
        if not self._linhas:
            return
        self.arara.abrir(sum(1 for l in self._linhas if l.tipo == "item"))
        self.arara.limitar_rolagem(self._col_rolagem_max())
        self._col_cx = self._col_x()
        self._sobre_col = -1
        self._crescer(math.ceil(self._col_altura_cheia() * 1.15) + 4)

    def _crescer(self, extra: int) -> None:
        """A janela ganha `extra` px em cima (a caixa fica no mesmo lugar da tela)."""
        if extra == self._extra:
            return
        self._extra = extra
        self.resize(self._tam.width() + 2 * MARGEM, self._tam.height() + 2 * MARGEM + extra)
        self._aplicar()

    def _subir_coluna(self) -> None:
        """A setinha ^: mostra os próximos (e volta ao começo no fim); sem mais itens, recolhe."""
        maximo = self._col_rolagem_max()
        if maximo <= 0:
            self.arara.fechar()
        elif self.arara.rolagem_alvo >= maximo - 0.5:
            self.arara.rolagem_alvo = 0.0
        else:
            self.arara.rolar(+1, CELULA.height(), maximo)

    @property
    def segurando_objeto(self) -> bool:
        return self._aberto and self._pegado is not None


    def item_na_celula(self, i: int) -> str:
        return self._itens[self.carrossel.indices()[i]][0]

    def _dentro(self, r: QRectF, pos: QPointF) -> bool:
        """r em coordenadas da janela (sem a fração da posição); pos do evento."""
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
        col = self.caixa_coluna()
        if col is not None and self.arara.aberta and col.adjusted(-4, -4, 4, 4).contains(gx, gy):
            return True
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
        self.arara.sumir()
        self._crescer(0)
        self._giro = Mola(0.0)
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
            self.arara.fechar()

    def _esconder(self) -> None:
        self._aberto, self._saindo, self._pegado, self._recebe = False, False, None, False
        self.arara.sumir()
        self._crescer(0)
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
        mola_passo(self._giro, 1.0 if self.arara.aberta else 0.0, dt, *GIRO_MOLA)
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
            cx, cy = int(cursor.x()), int(cursor.y())
            dentro = self.geometry().adjusted(-24, -24, 24, 24).contains(cx, cy)
            self._ocioso = 0.0 if dentro or segurando else self._ocioso + dt
            caixa = QRectF(self._pos, QSize(self._tam))
            col = self.caixa_coluna()
            if col is not None:
                caixa = caixa.united(col)
            longe = longe_demais((caixa.x(), caixa.y(), caixa.width(), caixa.height()),
                                 cursor.x(), cursor.y(), k)
            if self._ocioso >= FECHA_S or (not segurando and longe):
                self.fechar()
        self._passo_arara(dt, tela, fora)
        self._aplicar()
        self.update()

    def _passo_arara(self, dt: float, tela: QRect, fora: set[str]) -> None:
        if not self.arara.visivel and self._extra == 0:
            return
        cx = self._col_x()
        if cx is None and self.arara.aberta:            # o cabide saiu do carrossel: recolhe
            self.arara.fechar()
        if cx is not None:
            self._col_cx = cx
        self.arara.passo(dt)
        if not self.arara.visivel:
            self._crescer(0)
            self._sobre_col = -1

    def _aplicar(self) -> None:
        destino = QRect(math.floor(self._pos.x()) - MARGEM, math.floor(self._pos.y()) - self._topo,
                        self.width(), self.height()).topLeft()
        if self.pos() != destino:
            self.move(destino)

    # ------------------------------------------------------------ mouse
    def pegar(self, nome: str, g: QPointF) -> bool:
        """Tira o objeto `nome` (do carrossel ou da arara): nasce na mão, em g (tela)."""
        ident = self._comp.pegar_do_menu(nome, g.x(), g.y())
        if ident is None:
            return False
        self._pegado = ident
        self._aperto = (g.x(), g.y())
        self.update()
        return True

    def mover_pegado(self, g: QPointF) -> None:
        if self._pegado is None:
            return
        self._comp.mover_solto(self._pegado, g.x(), g.y())
        x0, y0 = self._aperto
        if not self._saindo and math.hypot(g.x() - x0, g.y() - y0) > ARRASTO_PX:
            # levou o item embora: a caixa some (e não guarda mais), mas segue o arrasto
            self._saindo, self._t_saida = True, 0.0

    def soltar_pegado(self, g: QPointF) -> None:
        if self._pegado is None:
            return
        ident, self._pegado = self._pegado, None
        self._esconder()                              # fecha antes: soltar não devolve à caixa
        self._comp.soltar_solto(ident, g.x(), g.y())  # cai no chão de onde soltou

    def mouseMoveEvent(self, ev) -> None:
        if self._pegado is not None:
            self.mover_pegado(ev.globalPosition())
            return
        i = self._qual(ev.position())
        j = self._linha_em(ev.position())
        seta = self._col_seta()
        topo = seta is not None and self.arara.aberta and self._dentro(seta, ev.position())
        if (i, j, topo) != (self._sobre, self._sobre_col, self._sobre_topo):
            self._sobre, self._sobre_col, self._sobre_topo = i, j, topo
            self.update()

    def leaveEvent(self, _ev) -> None:
        if (self._sobre, self._sobre_col, self._sobre_topo) != (-1, -1, False):
            self._sobre, self._sobre_col, self._sobre_topo = -1, -1, False
            self.update()

    def mousePressEvent(self, ev) -> None:
        if ev.button() == Qt.MouseButton.RightButton:
            self.fechar()
            return
        if ev.button() != Qt.MouseButton.LeftButton or self._saindo:
            return
        pos = ev.position()
        col_seta = self._col_seta()
        if col_seta is not None and self.arara.aberta and self._dentro(col_seta, pos):
            self._subir_coluna()
            self._ocioso = 0.0
            self.update()
            return
        j = self._linha_em(pos)
        if j >= 0:
            if self._linhas[j].nome not in self._fora:
                self.pegar(self._linhas[j].nome, ev.globalPosition())
            return
        seta = self._qual_seta(pos)
        if seta:
            self._andar(seta)
            return
        i = self._qual(pos)
        if i >= 0 and self.item_na_celula(i) == CABIDE:
            self._alternar_arara()
            self._ocioso = 0.0
            self.update()
            return
        if i < 0 or self.item_na_celula(i) in self._fora:
            return
        self.pegar(self.item_na_celula(i), ev.globalPosition())

    def wheelEvent(self, ev) -> None:
        d = ev.angleDelta().y() or ev.angleDelta().x()
        if not (self._aberto and not self._saindo and self._pegado is None and d):
            return
        lista = self._col_lista()
        if lista is not None and self.arara.aberta and self._dentro(lista.adjusted(0, -COL_TOPO, 0, 0), ev.position()):
            self.arara.rolar(1 if d < 0 else -1, CELULA.height(), self._col_rolagem_max())
            self._ocioso = 0.0
            self.update()
            return
        self._andar(1 if d < 0 else -1)

    def mouseReleaseEvent(self, ev) -> None:
        if self._pegado is None or ev.button() != Qt.MouseButton.LeftButton:
            return
        self.soltar_pegado(ev.globalPosition())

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
        p.translate(MARGEM + fx, self._topo + fy)
        p.setOpacity(max(0.0, min(1.0, self._opac)))
        cab = self._cab.translated(-self._pos.x(), -self._pos.y())
        ld = lado((0.0, 0.0, self._tam.width(), self._tam.height()),
                  (cab.x(), cab.y(), cab.width(), cab.height()))
        forma, ponta = _contorno_fala(self._corpo, ld, cab.center())
        col = self._col_rect()
        vidro = self._corpo
        if col is not None:
            forma = forma_com_coluna(forma, col.left(), col.right(), col.top(), 0.0)
            vidro = self._corpo.united(col)
        s = SAIDA_ESCALA + (1 - SAIDA_ESCALA) * (1.0 - min(1.0, self._t_saida / SAIDA_S)) \
            if self._saindo else self._pop.x
        p.translate(ponta)
        p.scale(s, s)
        p.translate(-ponta)
        self._sombra(p, forma)
        pintar_vidro(p, forma, vidro)                           # mesma estética do balão de fala
        if self._recebe:                                        # objeto em cima: acende por dentro
            p.setPen(QPen(_cor(COR_CABECA, 0.9), 1.8))
            p.setBrush(_cor(COR_CABECA, 0.14))
            p.drawPath(forma)
        p.translate(-MARGEM, -self._topo)                       # as células já vêm com a margem
        if col is not None:
            self._coluna_desenho(p)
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

    def _coluna_desenho(self, p: QPainter) -> None:
        """Os itens da arara (entram em cascata, subindo de dentro do inventário) e a setinha ^."""
        lista = self._col_lista()
        seta = self._col_seta()
        a = self.arara
        p.save()
        p.setClipRect(lista.adjusted(-2, 0, 2, 0))
        k = 0
        for i, l in enumerate(self._linhas):
            r = self._linha_rect(i)
            f = a.item(k)
            if l.tipo == "item":
                k += 1
            if r.bottom() < lista.top() - 2 or r.top() > lista.bottom() + 2:
                continue
            p.save()
            p.translate(0, (1.0 - f) * 16.0)
            p.setOpacity(p.opacity() * max(0.0, min(1.0, f)))
            if l.tipo == "titulo":
                p.setFont(self._fonte_titulo)
                p.setPen(_cor(COR_TEXTO_PENSA, 0.9))
                p.drawText(r, Qt.AlignmentFlag.AlignCenter, l.rotulo.upper())
            else:
                self._item_desenho(p, r, l.nome, l.rotulo, sobre=(i == self._sobre_col))
            p.restore()
        p.restore()
        # a setinha ^ no alto (a mais: mostra os próximos; sem mais: recolhe)
        alfa = min(1.0, a.abertura * 1.5) * (1.0 if self._sobre_topo else 0.75)
        c = seta.center()
        if self._sobre_topo:
            p.setPen(Qt.PenStyle.NoPen)
            p.setBrush(_cor(COR_CABECA, 0.16))
            p.drawRoundedRect(QRectF(c.x() - 14, c.y() - 7, 28, 14), 7, 7)
        p.setPen(QPen(_cor(COR_TEXTO, alfa), 1.6, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap,
                      Qt.PenJoinStyle.RoundJoin))
        p.setBrush(Qt.BrushStyle.NoBrush)
        caminho = QPainterPath(QPointF(c.x() - 6, c.y() + 2.5))
        caminho.lineTo(QPointF(c.x(), c.y() - 2.5))
        caminho.lineTo(QPointF(c.x() + 6, c.y() + 2.5))
        p.drawPath(caminho)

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
        self._item_desenho(p, self._celula(i), nome, rotulo, sobre)

    def _item_desenho(self, p: QPainter, c: QRectF, nome: str, rotulo: str, sobre: bool = False) -> None:
        fora = nome in self._fora
        if sobre and not fora:
            p.setPen(QPen(_cor(COR_CABECA, 0.55), 1.0))
            p.setBrush(_cor(COR_CABECA, 0.16))
            p.drawRoundedRect(c, 8, 8)
        p.save()
        p.setOpacity(p.opacity() * (0.28 if fora else 1.0))
        p.translate(c.center().x(), c.top() + c.height() * 0.40)
        if nome == CABIDE:
            aceso = 1.0 if self.arara.aberta else (0.5 if sobre else 0.0)
            desenhar_cabide(p, U_ICONE, self._giro.x, aceso)
        elif categoria_de(nome) is not None:
            icone_acessorio(p, nome, U_ICONE)
        elif nome == "livro":
            desenhar_adereco(p, nome, U_ICONE, {"aberto": False, "solto": True})
        else:
            desenhar_adereco(p, nome, U_ICONE, {"lado": 1, "icone": True})
        p.restore()
        p.setFont(self._fonte)
        p.setPen(_cor(COR_TEXTO_PENSA if fora else COR_TEXTO, 1.0))
        p.setOpacity(p.opacity() * (0.5 if fora else 1.0))
        p.drawText(QRectF(c.left(), c.bottom() - 18, c.width(), 16), Qt.AlignmentFlag.AlignCenter, rotulo)

