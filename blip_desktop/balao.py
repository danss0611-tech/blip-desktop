"""Balão de fala numa janela própria (não muda a janela do Blip), no estilo "Visor".

O tamanho é calculado uma vez por fala (pelo texto inteiro) e fica fixo
enquanto ela dura; o texto vai aparecendo dentro do lugar já reservado, sem
pular de linha. O movimento (pop, seguir, letras, saída) vem do AnimBalao;
aqui só se desenha: o corpo com bico curvo apontando para a cabeça; pensamento é
nuvem com bolinhas e texto em itálico. O material segue o tema (PALETAS): no escuro,
vidro leve (tinta escura quase opaca e um aro de luz fino em cima); no claro, liso e
opaco com um contorno de 1 px. O inventário e o balão de conversa pintam igual.
"""
from __future__ import annotations

import math
from dataclasses import dataclass, field
from typing import Callable

from PySide6.QtCore import QPoint, QPointF, QRect, QRectF, QSize, Qt
from PySide6.QtGui import (QBrush, QColor, QFont, QFontMetricsF, QLinearGradient, QPainter,
                           QPainterPath, QPen, QPixmap, QTextLayout)
from PySide6.QtWidgets import QWidget

from .balao_anim import ATRASO_MAX, AnimBalao, lado
from .corpo import CONTORNO_U, LED_R
from .rosto import ANT_LEN, BASE_U, CAB_Y

GAP = 10                 # entre o balão e a cabeça (cabe o bico)
MARGEM = 26              # folga da janela em volta da caixa: bico, pop e sombra
LARGURA_MAX = 250
RAIO = 12
FOLGA = (12, 9)          # do texto à borda: lados, cima/embaixo
ENTRELINHA = 1.06
BICO_BASE, BICO_COMPR = 18.0, 9.0
NUVEM_RAIO = 16
NUVEM_FOLGA = (18, 14)
NUVEM_ANEL = 26          # em volta da nuvem, dentro da caixa: os calombos e as bolinhas
CALOMBO = 8.0            # quanto os calombos passam do corpo da nuvem
BOLINHAS = ((5.0, 0.25), (3.4, 0.62), (2.2, 0.9))   # raio, onde (dos calombos 0 até a cabeça 1)
ARO_ALFA = (0.40, 0.08, 0.03, 0.10)       # aro de luz (só no escuro): em cima, 30%, 70%, embaixo
ARO_LARG = 1.0
SOMBRA_ALFA, SOMBRA_DY = 0.22, 1.5        # sombra curta e nítida
FOLGA_ANTENAS = 3                         # px entre o topo do LED e a ponta do bico (+1 do GAP)


@dataclass(frozen=True)
class Paleta:
    fundo: tuple[int, int, int]
    alfa: float                           # < 1: o que está atrás aparece um pouco (vidro)
    texto: tuple[int, int, int]
    pensa: tuple[int, int, int]           # pensamento (itálico) e textos secundários
    contorno_alfa: float                  # contorno preto por fora
    contorno_larg: float
    aro: bool                             # aro de luz fino em cima (o charme do vidro)
    tinta: tuple[int, int, int] = field(default=(255, 255, 255))   # realces e controles por cima
    realce: tuple[int, int, int] = field(default=(200, 206, 220))  # item sob o mouse, foco


PALETAS = {
    "escuro": Paleta(fundo=(24, 28, 40), alfa=0.88, texto=(238, 241, 248), pensa=(205, 212, 228),
                     contorno_alfa=0.30, contorno_larg=2.2, aro=True),
    "claro": Paleta(fundo=(248, 249, 252), alfa=0.97, texto=(24, 28, 40), pensa=(70, 78, 96),
                    contorno_alfa=0.18, contorno_larg=1.0, aro=False,
                    tinta=(0, 0, 0), realce=(70, 82, 110)),
}
_tema = "escuro"


def definir_tema(nome: str) -> None:
    """Tema do balão, do inventário e do balão de conversa (o app decide: opção + Windows)."""
    global _tema
    _tema = nome if nome in PALETAS else "escuro"


def tema() -> str:
    return _tema


def paleta() -> Paleta:
    return PALETAS[_tema]


def acima_da_cabeca(blip: QRect) -> int:
    """Quanto o balão em cima sobe além do GAP para o bico não encostar nas antenas: a altura
    do LED mais alto (antenas de pé) sobre o topo da cabeça, mais a folga. `blip` é o
    retângulo da cabeça até os pés, como o comportamento dá."""
    u = blip.height() / (BASE_U - CAB_Y)
    antenas = ANT_LEN * math.cos(math.radians(18)) + LED_R + CONTORNO_U - 0.4
    return round(antenas * u + FOLGA_ANTENAS)

# borda voltada para a cabeça, na volta horária (0 em cima, 1 direita, 2 embaixo, 3 esquerda)
_BORDA = {"baixo": 0, "esquerda": 1, "cima": 2, "direita": 3}


def posicao_balao(blip: QRect, balao: QSize, tela: QRect, preferido: str | None = None,
                  acima: int = 0) -> QPoint:
    """Canto superior esquerdo do balão (coordenadas de tela), sempre dentro da
    tela: em cima, senão embaixo, senão à direita, senão à esquerda. `preferido`
    (o lado em que o balão já está) vale primeiro enquanto couber: sem isso, a
    cabeça tremendo 1 px no limite de caber faria o balão ir e voltar. `acima`: o
    quanto subir a mais em cima (as antenas, ver `acima_da_cabeca`)."""
    w, h = balao.width(), balao.height()
    x_c = min(max(blip.center().x() - w // 2, tela.left()), tela.right() - w + 1)
    y_c = min(max(blip.center().y() - h // 2, tela.top()), tela.bottom() - h + 1)
    candidatos = {
        "cima": QPoint(x_c, blip.top() - acima - GAP - h),
        "baixo": QPoint(x_c, blip.bottom() + GAP + 1),
        "direita": QPoint(blip.right() + GAP + 1, y_c),
        "esquerda": QPoint(blip.left() - GAP - w, y_c),
    }
    ordem = list(candidatos.values())
    if preferido in candidatos:
        ordem.insert(0, candidatos[preferido])
    for pt in ordem:
        r = QRect(pt, balao)
        if tela.contains(r) and not r.intersects(blip):
            return pt
    return QPoint(x_c, min(max(candidatos["cima"].y(), tela.top()), tela.bottom() - h + 1))


Letra = tuple[str, bool, int]            # caractere, é pensamento, posição no texto


def quebrar(completo: list[tuple[str, bool]], medir: Callable[[list[Letra]], float],
            largura_max: float) -> list[list[Letra]]:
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
            if len(atual) > 1 and medir(atual) > largura_max:
                esp = max((j for j, l in enumerate(atual) if l[0] == " "), default=-1)
                if esp > 0:
                    saida.append(atual[:esp])
                    atual = atual[esp + 1:]
                else:
                    saida.append(atual[:-1])
                    atual = atual[-1:]
        saida.append(atual)
    return saida


@dataclass
class _Trecho:
    """Letras seguidas de uma linha com a mesma fonte (os índices são seguidos)."""
    i0: int
    texto: str
    pensa: bool
    xs: list[float]          # x de cada letra
    y: float                 # linha de base


# ------------------------------------------------------------ formas
def _bordas(r: QRectF, raio: float):
    """As 4 bordas retas em volta horária: (início, direção, comprimento)."""
    x0, y0, x1, y1 = r.left(), r.top(), r.right(), r.bottom()
    w, h = r.width() - 2 * raio, r.height() - 2 * raio
    return (((x0 + raio, y0), (1.0, 0.0), w), ((x1, y0 + raio), (0.0, 1.0), h),
            ((x1 - raio, y1), (-1.0, 0.0), w), ((x0, y1 - raio), (0.0, -1.0), h))


def _base(r: QRectF, raio: float, ld: str, alvo: QPointF, meia: float):
    """Ponto da borda voltada para a cabeça mais perto do alvo (a pelo menos raio + 8 px
    dos cantos), a direção da borda, a normal para fora e a inclinação até o alvo (-1..1)."""
    (sx, sy), (ex, ey), comp = _bordas(r, raio)[_BORDA[ld]]
    nx, ny = ey, -ex
    folga = max(8.0, meia)
    u = (alvo.x() - sx) * ex + (alvo.y() - sy) * ey
    u = comp / 2 if 2 * folga > comp else min(max(u, folga), comp - folga)
    bx, by = sx + ex * u, sy + ey * u
    du = (alvo.x() - bx) * ex + (alvo.y() - by) * ey
    dv = (alvo.x() - bx) * nx + (alvo.y() - by) * ny
    return QPointF(bx, by), (ex, ey), (nx, ny), max(-1.0, min(1.0, du / max(dv, 1.0)))


def _contorno_fala(r: QRectF, ld: str, cabeca: QPointF) -> tuple[QPainterPath, QPointF]:
    """Corpo arredondado com o bico curvo (duas cúbicas) já fundido na borda voltada
    para a cabeça. Devolve o contorno e a ponta do bico."""
    bordas = _bordas(r, RAIO)
    i_bico = _BORDA[ld]
    meia = min(BICO_BASE / 2, bordas[i_bico][2] / 2)
    b, (ex, ey), (nx, ny), incl = _base(r, RAIO, ld, cabeca, meia)

    def pt(u: float, v: float) -> QPointF:
        return QPointF(b.x() + ex * u + nx * v, b.y() + ey * u + ny * v)

    tu, tv = incl * BICO_COMPR, BICO_COMPR
    ponta = pt(tu, tv)
    x0, y0, x1, y1, d = r.left(), r.top(), r.right(), r.bottom(), 2 * RAIO
    cantos = ((QRectF(x1 - d, y0, d, d), 90), (QRectF(x1 - d, y1 - d, d, d), 0),
              (QRectF(x0, y1 - d, d, d), 270), (QRectF(x0, y0, d, d), 180))
    c = QPainterPath(QPointF(x0 + RAIO, y0))
    for i, ((sx, sy), (dx, dy), comp) in enumerate(bordas):
        if i == i_bico:
            c.lineTo(pt(-meia, 0))
            c.cubicTo(pt(-meia * 0.55, tv * 0.1), pt(tu * 0.6 - 2.6, tv * 0.6), ponta)
            c.cubicTo(pt(tu * 0.6 + 2.6, tv * 0.6), pt(meia * 0.55, tv * 0.1), pt(meia, 0))
        c.lineTo(sx + dx * comp, sy + dy * comp)
        c.arcTo(cantos[i][0], cantos[i][1], -90)
    c.closeSubpath()
    return c, ponta


def _forma_nuvem(r: QRectF) -> QPainterPath:
    """Retângulo arredondado com bolhas em volta (um contorno só)."""
    p = QPainterPath()
    p.setFillRule(Qt.FillRule.WindingFill)
    p.addRoundedRect(r, NUVEM_RAIO, NUVEM_RAIO)
    cx, cy, rx, ry = r.center().x(), r.center().y(), r.width() / 2, r.height() / 2
    n = max(10, int((r.width() + r.height()) / 13))
    for i in range(n):
        t = 2 * math.pi * i / n
        rr = 9.5 + 2.5 * math.sin(i * 2.3)
        p.addEllipse(QPointF(cx + rx * 0.97 * math.cos(t), cy + ry * 0.93 * math.sin(t)), rr, rr * 0.9)
    return p.simplified()


def _meio_da_borda(r: QRectF, ld: str) -> QPointF:
    c = r.center()
    return {"cima": QPointF(c.x(), r.bottom()), "baixo": QPointF(c.x(), r.top()),
            "direita": QPointF(r.left(), c.y()), "esquerda": QPointF(r.right(), c.y())}[ld]


def _cor(rgb, alfa: float = 1.0) -> QColor:
    c = QColor(*rgb)
    c.setAlphaF(alfa)
    return c


def _faixa(r: QRectF, paradas) -> QBrush:
    """Branco em degradê vertical na altura de r: paradas = ((onde 0..1, alfa), ...)."""
    g = QLinearGradient(0, r.top(), 0, r.bottom())
    for onde, alfa in paradas:
        g.setColorAt(onde, _cor((255, 255, 255), alfa))
    return QBrush(g)


# regra do projeto: estética do balão de fala = estética do inventário (os dois usam isto)
def pintar_vidro(p: QPainter, forma: QPainterPath, r: QRectF) -> None:
    """O corpo no tema atual. Escuro: contorno escuro fino por fora, tinta quase opaca e o
    aro de luz fino (forte em cima). Claro: liso e opaco, com um contorno só de 1 px.
    `r` é o retângulo de referência da luz (o corpo, sem o bico)."""
    pal = paleta()
    p.save()
    contorno = QPen(_cor((0, 0, 0), pal.contorno_alfa), pal.contorno_larg)
    if pal.aro:                          # vidro: o contorno vai por baixo da tinta
        p.setBrush(Qt.BrushStyle.NoBrush)
        p.setPen(contorno)
        p.drawPath(forma)
    p.setPen(Qt.PenStyle.NoPen)
    p.setBrush(_cor(pal.fundo, pal.alfa))
    p.drawPath(forma)
    p.setBrush(Qt.BrushStyle.NoBrush)
    if pal.aro:
        a0, a1, a2, a3 = ARO_ALFA
        p.setPen(QPen(_faixa(r, ((0.0, a0), (0.3, a1), (0.7, a2), (1.0, a3))), ARO_LARG))
    else:
        p.setPen(contorno)
    p.drawPath(forma)
    p.restore()


def pintar_sombra(p: QPainter, forma: QPainterPath) -> None:
    """Sombra curta e nítida: a forma deslocada um pouco para baixo, preta e fraca."""
    p.save()
    p.translate(0, SOMBRA_DY)
    p.setPen(Qt.PenStyle.NoPen)
    p.setBrush(_cor((0, 0, 0), SOMBRA_ALFA))
    p.drawPath(forma)
    p.restore()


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
        fonte = QFont()
        fonte.setFamilies(["Segoe UI Variable Text", "Segoe UI"])
        fonte.setPointSizeF(10)
        italico = QFont(fonte)
        italico.setItalic(True)
        self._fonte = {False: fonte, True: italico}
        self._fm = {False: QFontMetricsF(fonte), True: QFontMetricsF(italico)}
        self._tema_fundo = ""                # o tema em que o fundo da fala foi pintado
        self._anim = AnimBalao()
        self._id: int | None = None
        self._balao = None
        self._linhas: list[list[Letra]] = []
        self._trechos: list[_Trecho] = []
        self._tam = QSize()                  # a caixa (o que posicao_balao posiciona)
        self._corpo = QRectF()               # o corpo dentro da caixa
        self._forma = QPainterPath()         # corpo sem bico, ou a nuvem
        self._fundo = QPixmap()              # sombra (e, no pensamento, a nuvem inteira)
        self._fundo_em = QPointF()
        self._cab = QRectF()                 # a cabeça, na tela
        self._alvo = (0.0, 0.0)
        self._lado_alvo = ""
        self._n = 0                          # letras visíveis
        self._cheias = 0                     # letras que já acabaram de entrar (um começo do texto)
        self._chave = None                   # o que foi desenhado por último

    # ------------------------------------------------------------ fala nova
    def _medir_linha(self, ln: list[Letra]) -> float:
        total, run, pz = 0.0, "", False
        for c, p, _ in ln:
            if run and p != pz:
                total += self._fm[pz].horizontalAdvance(run)
                run = ""
            run, pz = run + c, p
        return total + (self._fm[pz].horizontalAdvance(run) if run else 0.0)

    def _montar(self, balao) -> None:
        """Mede a fala inteira e guarda o que não muda enquanto ela dura: tamanho,
        lugar de cada letra, forma da nuvem, degradê e sombra."""
        pensa = balao.pensamento
        completo = [(t, p or pensa) for t, p in (balao.completo or balao.trechos)]
        self._linhas = quebrar(completo, self._medir_linha, LARGURA_MAX)
        larguras = [self._medir_linha(ln) for ln in self._linhas]
        fx, fy = NUVEM_FOLGA if pensa else FOLGA
        fm = self._fm[False]
        passo = fm.lineSpacing() * ENTRELINHA
        alto = (len(self._linhas) - 1) * passo + fm.ascent() + fm.descent()
        w = max(44, math.ceil(max(larguras, default=0.0) + 2 * fx))
        h = math.ceil(alto + 2 * fy)
        anel = NUVEM_ANEL if pensa else 0
        self._corpo = QRectF(anel, anel, w, h)
        self._tam = QSize(w + 2 * anel, h + 2 * anel)
        self.resize(self._tam.width() + 2 * MARGEM, self._tam.height() + 2 * MARGEM)

        self._trechos = []
        y = anel + (h - alto) / 2 + fm.ascent()
        for ln, larg in zip(self._linhas, larguras):
            x = anel + ((w - larg) / 2 if pensa else fx)
            j = 0
            while j < len(ln):
                k = j
                while k < len(ln) and ln[k][1] == ln[j][1]:
                    k += 1
                texto = "".join(c for c, _, _ in ln[j:k])
                pz = ln[j][1]
                self._trechos.append(_Trecho(ln[j][2], texto, pz, self._xs(texto, pz, x), y))
                x += self._fm[pz].horizontalAdvance(texto)
                j = k
            y += passo

        if pensa:
            self._forma = _forma_nuvem(self._corpo)
        else:
            self._forma = QPainterPath()
            self._forma.addRoundedRect(self._corpo, RAIO, RAIO)
        self._fundo, self._fundo_em = self._pintar_fundo(self._forma, pensa)

    def _xs(self, texto: str, pensa: bool, x: float) -> list[float]:
        """x de cada letra como o drawText do trecho inteiro põe, com o kerning (a largura
        do começo do texto não serve: deixa de fora o par com a letra anterior, e a letra
        pularia de lado ao acabar de entrar)."""
        lay = QTextLayout(texto, self._fonte[pensa])
        lay.beginLayout()
        linha = lay.createLine()
        linha.setLineWidth(1e6)
        lay.endLayout()
        return [x + linha.cursorToX(m)[0] for m in range(len(texto))]

    def _pintar_fundo(self, forma: QPainterPath, com_corpo: bool) -> tuple[QPixmap, QPointF]:
        """Sombra do corpo, pintada uma vez por fala. A nuvem não muda durante a fala: vai
        inteira junto (corpo e borda), que traçar o contorno dela a cada quadro custa caro."""
        self._tema_fundo = tema()
        ret = forma.boundingRect().adjusted(-4, -4, 4, 4 + SOMBRA_DY).toAlignedRect()
        dpr = self.devicePixelRatioF()
        pm = QPixmap(math.ceil(ret.width() * dpr), math.ceil(ret.height() * dpr))
        pm.setDevicePixelRatio(dpr)
        pm.fill(Qt.GlobalColor.transparent)
        p = QPainter(pm)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        p.translate(-ret.x(), -ret.y())
        pintar_sombra(p, forma)
        if com_corpo:
            pintar_vidro(p, forma, self._corpo)
        p.end()
        return pm, QPointF(ret.topLeft())

    # ------------------------------------------------------------ quadro a quadro
    def mostrar(self, balao, blip: QRect, tela: QRect, dt: float = 1 / 60) -> None:
        novo = balao.id != self._id
        if novo:
            self._id = balao.id
            self._montar(balao)
        # na mesma fala, fica do lado em que está enquanto couber; fala nova: em cima primeiro
        p = posicao_balao(blip, self._tam, tela, None if novo else self._lado_alvo,
                          acima_da_cabeca(blip))
        alvo = (float(p.x()), float(p.y()))
        lado_alvo = lado((alvo[0], alvo[1], self._tam.width(), self._tam.height()),
                         (blip.x(), blip.y(), blip.width(), blip.height()))
        if novo or self._anim.saindo:            # fala nova, ou a mesma voltando no meio da saída
            self._anim.comecar(alvo)
            self._cheias, self._chave = 0, None
        elif lado_alvo != self._lado_alvo and math.dist(alvo, self._alvo) > ATRASO_MAX:
            self._anim.deslizar()                # trocou de lado: desliza até lá, sem o limite
        self._alvo, self._lado_alvo, self._cab = alvo, lado_alvo, QRectF(blip)
        self._n = sum(len(t) for t, _ in balao.trechos)
        self._balao = balao
        self._anim.passo(dt, alvo, self._n)
        self._aplicar()

    def esconder(self, dt: float = 0.0, ja: bool = True) -> None:
        """ja: some na hora (tela cheia, escondido); senão encolhe e apaga até acabar."""
        if self._balao is not None and not ja:
            self._anim.sair()
            self._anim.passo(dt, None, self._n)
            if not self._anim.acabou:
                self._aplicar()
                return
        self._id = None
        self._balao = None
        if self.isVisible():
            self.hide()

    @property
    def saindo(self) -> bool:
        return self._balao is not None and self._anim.saindo

    @property
    def caixa(self) -> QRectF:
        """A caixa na tela, onde a mola está agora (sem a escala do pop)."""
        x, y = self._anim.pos
        return QRectF(x, y, self._tam.width(), self._tam.height())

    def _aplicar(self) -> None:
        """Janela no pixel inteiro (a fração vai para o desenho); só repinta se algo mudou."""
        a = self._anim
        x, y = a.pos
        ox, oy = math.floor(x), math.floor(y)
        destino = QPoint(ox - MARGEM, oy - MARGEM)
        if self.pos() != destino:
            self.move(destino)
        while self._cheias < self._n and a.letra(self._cheias)[0] >= 1.0:
            self._cheias += 1
        if not self.isVisible():
            self.show()
        cab = self._cab
        chave = (ox, oy, round(x - ox, 2), round(y - oy, 2), round(a.escala, 3), round(a.opacidade, 3),
                 self._n, self._cheias, round(cab.x() - x, 2), round(cab.y() - y, 2),
                 round(a.bolinha(len(BOLINHAS) - 1), 3))
        if chave != self._chave or self._cheias < self._n:     # letras entrando mudam a cada quadro
            self._chave = chave
            self.update()

    # ------------------------------------------------------------ desenho
    def paintEvent(self, _ev) -> None:
        b = self._balao
        if b is None:
            return
        a = self._anim
        x, y = a.pos
        cab = self._cab.translated(-x, -y)               # a cabeça nas coordenadas da caixa
        ld = lado((0.0, 0.0, self._tam.width(), self._tam.height()),
                  (cab.x(), cab.y(), cab.width(), cab.height()))
        if b.pensamento:
            forma, pivo = None, _meio_da_borda(self._corpo, ld)
        else:
            forma, pivo = _contorno_fala(self._corpo, ld, cab.center())
        if self._fundo.devicePixelRatio() != self.devicePixelRatioF() or self._tema_fundo != tema():
            self._fundo, self._fundo_em = self._pintar_fundo(self._forma, b.pensamento)
        p = QPainter(self)
        p.setRenderHints(QPainter.RenderHint.Antialiasing | QPainter.RenderHint.TextAntialiasing
                         | QPainter.RenderHint.SmoothPixmapTransform)
        p.translate(MARGEM + x - math.floor(x), MARGEM + y - math.floor(y))
        op = a.opacidade
        p.setOpacity(op)
        p.save()
        s = a.escala
        if abs(s - 1.0) > 1e-4:                          # em 1 o texto e o fundo vão mais rápido
            p.translate(pivo)
            p.scale(s, s)
            p.translate(-pivo)
        p.drawPixmap(self._fundo_em, self._fundo)
        if forma is not None:
            pintar_vidro(p, forma, self._corpo)
        self._texto(p, op)
        p.restore()
        if b.pensamento:
            self._bolinhas(p, ld, cab)
        p.end()

    def _texto(self, p: QPainter, op: float) -> None:
        """As letras inteiras saem num drawText por trecho; as que estão entrando, com
        alfa e subida (juntas as que entraram no mesmo instante)."""
        a, n, cheias = self._anim, self._n, self._cheias
        pal = paleta()
        cores = {False: QColor(*pal.texto), True: QColor(*pal.pensa)}
        for t in self._trechos:
            if t.i0 >= n:
                break
            p.setFont(self._fonte[t.pensa])
            p.setPen(cores[t.pensa])
            fim = min(len(t.texto), n - t.i0)
            j = min(fim, max(0, cheias - t.i0))
            if j:
                p.drawText(QPointF(t.xs[0], t.y), t.texto[:j])
            while j < fim:
                alfa, dy = a.letra(t.i0 + j)
                k = j + 1
                while k < fim and a.letra(t.i0 + k) == (alfa, dy):
                    k += 1
                p.setOpacity(op * alfa)
                p.drawText(QPointF(t.xs[j], t.y + dy), t.texto[j:k])
                j = k
            p.setOpacity(op)

    def _bolinhas(self, p: QPainter, ld: str, cab: QRectF) -> None:
        """3 bolinhas da borda da nuvem até a cabeça, cada uma crescendo na sua vez."""
        r = self._corpo
        b, (ex, ey), (nx, ny), incl = _base(r, NUVEM_RAIO, ld, cab.center(), 0.0)
        longe = {"cima": cab.top() - r.bottom(), "baixo": r.top() - cab.bottom(),
                 "direita": r.left() - cab.right(), "esquerda": cab.left() - r.right()}[ld]
        for k, (raio, onde) in enumerate(BOLINHAS):
            s = self._anim.bolinha(k)
            if s <= 0.0:
                continue
            v = CALOMBO + (longe - CALOMBO) * onde
            c = QPointF(b.x() + (ex * incl + nx) * v, b.y() + (ey * incl + ny) * v)
            gota = QPainterPath()
            gota.addEllipse(c, raio * s, raio * s)
            pintar_sombra(p, gota)
            pintar_vidro(p, gota, gota.boundingRect())
