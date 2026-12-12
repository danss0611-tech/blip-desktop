"""Desenho dos chapéus do Blip em Qt.

`desenhar_chapeu(p, id)` desenha em u (u = lado / 26) com a origem no topo central da
cabeça: a aba do chapéu em y = 0 e o resto para cima (y negativo). A cabeça tem uns 22 u
de largura; os chapéus têm de 12 a 18 u de largura e de 5 a 10 u de altura.
`CAIXA[id]` é o retângulo (x, y, w, h) do chapéu na mesma origem.

Todos seguem o guia (`docs/estilo-visual.md`, `estilo.py`), o mesmo do corpo: contorno
`LINHA` por fora de cada peça, na cor do contorno do Blip; cada área com a cor base e um
tom de `sombra` embaixo e à direita (luz de cima, um pouco da esquerda); detalhe de dentro
com `LINHA_DETALHE`. A coroa tem o único ponto de brilho.
"""
from __future__ import annotations

import math

from PySide6.QtCore import QPointF, QRectF, Qt
from PySide6.QtGui import QColor, QPainter, QPainterPath, QPen, QPolygonF

from .estilo import BRILHO, COR_CONTORNO, LINHA, LINHA_DETALHE, PALETA, linha, sombra

COR_VERMELHO, COR_BRANCO = PALETA["coral"], PALETA["papel"]
COR_CONE, COR_CONE_FAIXA = PALETA["roxo"], PALETA["amarelo"]
# boné e touca são escuros de propósito (contraste com o aro claro da cabeça): a base é a
# sombra de uma cor da paleta, e a aba do boné, embaixo da cúpula, mais um tom
COR_BONE = sombra(PALETA["azul"])
COR_BONE_ABA = sombra(COR_BONE)
COR_TOUCA, COR_TOUCA_FAIXA = sombra(PALETA["roxo"]), PALETA["roxo"]
COR_OURO, COR_JOIA, COR_JOIA_B = PALETA["amarelo"], PALETA["coral"], PALETA["azul"]
COR_OURO_ESC = sombra(COR_OURO)

CAIXA: dict[str, tuple[float, float, float, float]] = {
    "gorro_natal": (-7.8, -9.0, 16.9, 9.6),
    "cone_ano_novo": (-6.0, -9.6, 12.0, 9.9),
    "bone_cutuque": (-7.1, -7.6, 16.4, 8.0),
    "touca": (-12.1, -8.6, 18.8, 9.6),
    "coroa": (-7.2, -9.2, 14.4, 9.6),
}

FRANJA_L = 0.42          # as tirinhas de papel na ponta do cone: o traço é a própria forma


# ------------------------------------------------------------------ cores e pincéis
def _cor(rgb, alfa: float = 1.0) -> QColor:
    c = QColor(*rgb)
    c.setAlphaF(max(0.0, min(1.0, alfa)))
    return c


def _caneta(rgb, largura: float, alfa: float = 1.0) -> QPen:
    return QPen(_cor(rgb, alfa), largura, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap,
                Qt.PenJoinStyle.RoundJoin)


def _lw(p: QPainter, largura: float = LINHA) -> float:
    """A largura em u na escala de agora, nunca abaixo de 1 px (o chapéu não sabe o lado)."""
    t = p.worldTransform()
    return linha(largura, math.sqrt(abs(t.determinant())) or 1.0)


def _peca(p: QPainter, forma: QPainterPath, rgb, sombra_em: QPainterPath | None = None,
          contorno: bool = True) -> None:
    """Uma peça chapada: contorno `LINHA` todo por fora (como o do corpo), a cor base e,
    se `sombra_em`, o tom de sombra nessa área (cortada pela forma)."""
    if contorno:
        p.setBrush(Qt.BrushStyle.NoBrush)
        p.setPen(_caneta(COR_CONTORNO, 2 * _lw(p)))      # a metade de dentro some sob a cor
        p.drawPath(forma)
    p.setPen(Qt.PenStyle.NoPen)
    p.setBrush(_cor(rgb))
    p.drawPath(forma)
    if sombra_em is not None:
        _sombrear(p, forma, sombra_em, rgb)


def _sombrear(p: QPainter, forma: QPainterPath, area: QPainterPath, rgb) -> None:
    p.save()
    p.setClipPath(forma, Qt.ClipOperation.IntersectClip)
    p.setPen(Qt.PenStyle.NoPen)
    p.setBrush(_cor(sombra(rgb)))
    p.drawPath(area)
    p.restore()


def _lua(forma: QPainterPath, dx: float, dy: float) -> QPainterPath:
    """A borda de baixo e da direita: a forma menos ela mesma puxada para cima e a esquerda."""
    return forma.subtracted(forma.translated(-dx, -dy))


def _detalhe(p: QPainter, caminho: QPainterPath, dentro: QPainterPath | None = None,
             rgb=COR_CONTORNO) -> None:
    """Linha de dentro (costura, dobra): `LINHA_DETALHE`; com `dentro`, não sai da forma."""
    p.save()
    if dentro is not None:
        p.setClipPath(dentro, Qt.ClipOperation.IntersectClip)
    p.setBrush(Qt.BrushStyle.NoBrush)
    p.setPen(_caneta(rgb, _lw(p, LINHA_DETALHE)))
    p.drawPath(caminho)
    p.restore()


def _curva(*pts) -> QPainterPath:
    """Caminho por pontos: o primeiro, depois trincas (c1, c2, fim) de Bézier."""
    c = QPainterPath(QPointF(*pts[0]))
    resto = pts[1:]
    for i in range(0, len(resto) - 2, 3):
        c.cubicTo(QPointF(*resto[i]), QPointF(*resto[i + 1]), QPointF(*resto[i + 2]))
    return c


def _poligono(*pts) -> QPainterPath:
    c = QPainterPath()
    c.addPolygon(QPolygonF([QPointF(x, y) for x, y in pts]))
    c.closeSubpath()
    return c


def _pelucia(cx: float, cy: float, w: float, h: float, bolhas: int) -> QPainterPath:
    """Faixa fofa (barra de pelúcia): um retângulo arredondado com a borda em ondinhas."""
    r = h / 2
    caminho = QPainterPath()
    caminho.addRoundedRect(QRectF(cx - w / 2, cy - r * 0.8, w, h * 0.8), r * 0.8, r * 0.8)
    passo = (w - h) / max(1, bolhas - 1)
    for i in range(bolhas):
        x = cx - w / 2 + r + i * passo
        for dy in (-r * 0.5, r * 0.5):
            bolha = QPainterPath()
            bolha.addEllipse(QPointF(x, cy + dy * (0.85 if i % 2 else 1.0)), r * 0.55, r * 0.55)
            caminho = caminho.united(bolha)
    return caminho


def _pompom(p: QPainter, x: float, y: float, r: float, rgb=COR_BRANCO, fofo: bool = True) -> None:
    if fofo:                                   # borda em tufinhos
        forma = QPainterPath()
        forma.addEllipse(QPointF(x, y), r * 0.82, r * 0.82)
        for i in range(9):
            a = i * 2 * math.pi / 9 + 0.3
            tufo = QPainterPath()
            tufo.addEllipse(QPointF(x + math.cos(a) * r * 0.66, y + math.sin(a) * r * 0.66),
                            r * 0.36, r * 0.36)
            forma = forma.united(tufo)
    else:
        forma = QPainterPath()
        forma.addEllipse(QPointF(x, y), r, r)
    _peca(p, forma, rgb, _lua(forma, 0.35 * r, 0.35 * r))


# ------------------------------------------------------------------ os chapéus
def _gorro_natal(p: QPainter) -> None:
    corpo = _curva((-6.2, -1.2),
                   (-6.6, -6.2), (-2.6, -8.9), (1.2, -8.0),
                   (4.2, -7.5), (6.1, -5.8), (6.9, -3.6),        # a ponta cai de lado
                   (6.4, -2.6), (6.3, -1.8), (6.2, -1.2))
    corpo.closeSubpath()
    _peca(p, corpo, COR_VERMELHO, _lua(corpo, 1.6, 1.2))
    _detalhe(p, _curva((1.6, -6.6), (3.4, -6.2), (4.8, -5.0), (5.6, -3.6)), corpo)   # dobra
    barra = _pelucia(0.0, -1.15, 14.6, 2.9, 8)
    _peca(p, barra, COR_BRANCO, _lua(barra, 0.0, 0.8))
    _pompom(p, 7.0, -3.4, 1.85)


def _cone_ano_novo(p: QPainter) -> None:
    cone = _curva((-5.0, 0.0), (-3.4, -2.6), (-1.4, -6.0), (-0.3, -8.0),
                  (0.0, -8.4), (0.0, -8.4), (0.3, -8.0),
                  (1.4, -6.0), (3.4, -2.6), (5.0, 0.0))
    cone.cubicTo(QPointF(2.0, 0.8), QPointF(-2.0, 0.8), QPointF(-5.0, 0.0))   # base curva (é redondo)
    lado = _poligono((0.9, -9.0), (7.0, -9.0), (7.0, 1.5), (2.2, 1.5))        # o lado direito na sombra
    _peca(p, cone, COR_CONE, lado)
    faixas = QPainterPath()
    for y in (-1.6, -4.6):                                   # faixas em espiral
        faixa = _curva((-6.5, y + 0.9), (-2.0, y + 0.2), (2.5, y - 1.6), (6.5, y - 2.4))
        faixa.lineTo(6.5, y - 0.9)
        faixa.cubicTo(QPointF(2.5, y - 0.1), QPointF(-2.0, y + 1.7), QPointF(-6.5, y + 2.4))
        faixa.closeSubpath()
        faixas = faixas.united(faixa)
    faixas = faixas.intersected(cone)
    _peca(p, faixas, COR_CONE_FAIXA, lado, contorno=False)
    p.save()
    p.setClipPath(cone, Qt.ClipOperation.IntersectClip)
    p.setPen(Qt.PenStyle.NoPen)
    p.setBrush(_cor(COR_BRANCO))
    for x, y in ((-2.0, -3.0), (2.3, -5.6), (1.2, -1.2)):    # confetes (DETALHE_MIN de diâmetro)
        p.drawEllipse(QPointF(x, y), 0.6, 0.6)
    p.restore()
    # franjinha de papel na ponta
    p.setPen(_caneta(COR_OURO_ESC, FRANJA_L))
    for a in (-60, -30, 0, 30, 60):
        r = math.radians(a - 90)
        p.drawLine(QPointF(0.0, -8.5), QPointF(math.cos(r) * 1.5, -8.5 + math.sin(r) * 1.3))
    _pompom(p, 0.0, -8.5, 0.85, COR_CONE_FAIXA, fofo=False)


def _bone_cutuque(p: QPainter) -> None:
    # aba para a frente (direita), por baixo da cúpula
    aba = _curva((2.0, -0.6), (4.5, -2.2), (8.6, -1.9), (9.3, -0.6),
                 (9.6, 0.1), (8.0, 0.6), (5.0, 0.4))
    aba.lineTo(2.0, 0.3)
    aba.closeSubpath()
    _peca(p, aba, COR_BONE_ABA)
    _detalhe(p, _curva((4.6, -1.1), (6.2, -1.6), (8.0, -1.4), (8.7, -0.5)), aba, PALETA["azul"])   # pesponto
    cupula = _curva((-6.6, 0.3), (-6.8, -7.9), (6.8, -7.9), (6.6, 0.3))
    cupula.cubicTo(QPointF(2.5, 0.8), QPointF(-2.5, 0.8), QPointF(-6.6, 0.3))
    _peca(p, cupula, COR_BONE, _lua(cupula, 1.6, 1.4))
    for x0 in (-3.4, 3.4):                                   # gomos (costuras)
        _detalhe(p, _curva((0.0, -5.9), (x0 * 0.5, -4.6), (x0, -2.0), (x0 * 1.1, 0.6)), cupula)
    _pompom(p, 0.0, -5.95, 0.85, COR_BONE_ABA, fofo=False)                  # botãozinho
    # estrelinha clara (o X vermelho lembrava fechar/alerta)
    pontas = []
    for k in range(10):
        r = 2.0 if k % 2 == 0 else 0.85
        a = math.radians(-90 + 36 * k)
        pontas.append((math.cos(a) * r, -3.0 + math.sin(a) * r))
    estrela = _poligono(*pontas)
    p.setPen(_caneta(COR_CONTORNO, _lw(p, LINHA_DETALHE)))
    p.setBrush(_cor(COR_BRANCO))
    p.drawPath(estrela)


def _touca(p: QPainter) -> None:
    corpo = _curva((-6.4, -1.0),
                   (-6.4, -6.4), (-1.5, -8.6), (1.5, -7.0),
                   (-1.0, -8.2), (-6.0, -8.0), (-8.4, -4.6),         # longa, cai para a esquerda
                   (-9.8, -3.2), (-10.0, -2.6), (-10.2, -2.2),
                   (-7.0, -3.4), (-1.0, -6.0), (3.0, -6.2),
                   (5.5, -5.6), (6.4, -3.0), (6.4, -1.0))
    corpo.closeSubpath()
    _peca(p, corpo, COR_TOUCA, _lua(corpo, 1.4, 1.2))
    for i in range(3):                                           # tricô: carreiras curvas
        y = -3.0 - 1.6 * i
        _detalhe(p, _curva((-10.5, y + 2.4 - 0.2 * i), (-5.0, y - 0.6), (1.0, y - 1.0), (7.0, y + 0.5)),
                 corpo, sombra(COR_TOUCA))
    # barra canelada
    barra = QPainterPath()
    barra.addRoundedRect(QRectF(-7.0, -2.65, 14.0, 3.1), 1.35, 1.35)
    _peca(p, barra, COR_TOUCA_FAIXA, _lua(barra, 0.0, 0.9))
    x = -5.6
    while x < 6.0:                                               # caneluras a cada DETALHE_MIN+
        _detalhe(p, _curva((x, -2.0), (x, -1.3), (x, -0.6), (x, 0.0)), barra, sombra(COR_TOUCA_FAIXA))
        x += 1.6
    _pompom(p, -10.3, -1.6, 1.75)


def _gema(p: QPainter, x: float, y: float, r: float, rgb, brilho: bool = False) -> None:
    gema = _poligono((x, y - r), (x + r, y), (x, y + r), (x - r, y))
    _peca(p, gema, rgb, _poligono((x + r, y), (x, y + r), (x - r, y)))    # a metade de baixo
    if brilho:                                   # o ponto de brilho da coroa
        p.setPen(Qt.PenStyle.NoPen)
        p.setBrush(_cor(BRILHO))
        p.drawEllipse(QPointF(x - 0.3 * r, y - 0.35 * r), 0.3 * r, 0.3 * r)


def _coroa(p: QPainter) -> None:
    # o lado de dentro (atrás), no tom de sombra: dá profundidade
    dentro = _poligono((-5.6, -3.0), (-5.0, -6.2), (5.0, -6.2), (5.6, -3.0))
    _peca(p, dentro, COR_OURO_ESC, contorno=False)
    frente = _curva((-6.0, 0.0), (-6.1, -2.4), (-6.3, -4.6), (-6.4, -7.1))
    frente.lineTo(-3.0, -4.4)
    frente.lineTo(0.0, -8.0)
    frente.lineTo(3.0, -4.4)
    frente.lineTo(6.4, -7.1)
    frente.cubicTo(QPointF(6.3, -4.6), QPointF(6.1, -2.4), QPointF(6.0, 0.0))
    frente.cubicTo(QPointF(2.5, 0.6), QPointF(-2.5, 0.6), QPointF(-6.0, 0.0))
    _peca(p, frente, COR_OURO, _lua(frente, 1.4, 0.0))
    faixa = _curva((-6.25, -2.75), (-2.5, -2.25), (2.5, -2.25), (6.25, -2.75))
    faixa.lineTo(6.1, 0.0)
    faixa.cubicTo(QPointF(2.5, 0.6), QPointF(-2.5, 0.6), QPointF(-6.1, 0.0))
    faixa.closeSubpath()
    _peca(p, faixa, COR_OURO_ESC)
    for x, cor in ((-3.6, COR_JOIA), (0.0, COR_JOIA_B), (3.6, COR_JOIA)):
        _gema(p, x, -1.15, 1.05 if x == 0 else 0.9, cor, brilho=(x == 0))
    for x, y in ((-6.4, -7.1), (0.0, -8.0), (6.4, -7.1)):               # pérolas nas pontas
        _pompom(p, x, y - 0.25, 0.82, COR_BRANCO, fofo=False)


_DESENHOS = {
    "gorro_natal": _gorro_natal,
    "cone_ano_novo": _cone_ano_novo,
    "bone_cutuque": _bone_cutuque,
    "touca": _touca,
    "coroa": _coroa,
}


def desenhar_chapeu(p: QPainter, id: str) -> bool:
    """Desenha o chapéu `id`; False (e nada desenhado) se o id não for conhecido."""
    f = _DESENHOS.get(id)
    if f is None:
        return False
    p.save()
    p.setRenderHint(QPainter.RenderHint.Antialiasing, True)
    f(p)
    p.restore()
    return True
