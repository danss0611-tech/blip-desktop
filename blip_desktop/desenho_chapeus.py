"""Desenho dos chapéus do Blip em Qt.

`desenhar_chapeu(p, id)` desenha em u (u = lado / 26) com a origem no topo central da
cabeça: a aba do chapéu em y = 0 e o resto para cima (y negativo). A cabeça tem uns 22 u
de largura; os chapéus têm de 12 a 18 u de largura e de 5 a 10 u de altura.
`CAIXA[id]` é o retângulo (x, y, w, h) do chapéu na mesma origem.

Todos seguem a mesma luz (de cima, um pouco da esquerda): degradê do claro para o escuro,
um brilho curvo no alto e uma sombra suave embaixo, onde o chapéu encosta na cabeça.
"""
from __future__ import annotations

import math

from PySide6.QtCore import QPointF, QRectF, Qt
from PySide6.QtGui import (QBrush, QColor, QLinearGradient, QPainter, QPainterPath, QPen,
                           QPolygonF, QRadialGradient)

COR_CONTORNO = (52, 58, 74)
COR_VERMELHO, COR_BRANCO = (226, 84, 70), (250, 246, 240)
COR_CONE, COR_CONE_FAIXA = (190, 120, 230), (250, 208, 76)
COR_BONE, COR_BONE_ABA = (70, 110, 190), (50, 82, 150)
COR_TOUCA, COR_TOUCA_FAIXA = (110, 100, 200), (190, 184, 240)
COR_OURO, COR_OURO_ESC, COR_JOIA = (250, 208, 76), (214, 160, 40), (226, 84, 70)
COR_JOIA_B = (84, 160, 236)

CAIXA: dict[str, tuple[float, float, float, float]] = {
    "gorro_natal": (-7.8, -9.0, 16.9, 9.6),
    "cone_ano_novo": (-6.0, -9.6, 12.0, 9.9),
    "bone_cutuque": (-7.1, -7.6, 16.4, 8.0),
    "touca": (-12.1, -8.6, 18.8, 9.6),
    "coroa": (-7.2, -9.2, 14.4, 9.6),
}

CONTORNO_L = 0.5


# ------------------------------------------------------------------ cores e pincéis
def _cor(rgb, alfa: float = 1.0) -> QColor:
    c = QColor(*rgb)
    c.setAlphaF(max(0.0, min(1.0, alfa)))
    return c


def _tom(rgb, f: float) -> tuple[int, int, int]:
    """f > 0 clareia (para o branco), f < 0 escurece (para um azul bem escuro, não o preto)."""
    alvo = (255, 255, 255) if f > 0 else (24, 22, 48)
    f = min(1.0, abs(f))
    return tuple(round(c + (a - c) * f) for c, a in zip(rgb, alvo))


def _caneta(rgb=COR_CONTORNO, largura: float = CONTORNO_L, alfa: float = 1.0) -> QPen:
    return QPen(_cor(rgb, alfa), largura, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap,
                Qt.PenJoinStyle.RoundJoin)


def _vertical(rgb, y0: float, y1: float, claro: float = 0.28, escuro: float = 0.22) -> QBrush:
    """Degradê de cima (claro) para baixo (escuro)."""
    g = QLinearGradient(QPointF(0, y0), QPointF(0, y1))
    g.setColorAt(0.0, _cor(_tom(rgb, claro)))
    g.setColorAt(0.45, _cor(rgb))
    g.setColorAt(1.0, _cor(_tom(rgb, -escuro)))
    return QBrush(g)


def _redondo(rgb, cx: float, cy: float, r: float) -> QBrush:
    """Volume de bolinha: luz no alto à esquerda."""
    g = QRadialGradient(QPointF(cx - 0.35 * r, cy - 0.4 * r), 1.35 * r)
    g.setColorAt(0.0, _cor(_tom(rgb, 0.55)))
    g.setColorAt(0.5, _cor(rgb))
    g.setColorAt(1.0, _cor(_tom(rgb, -0.25)))
    return QBrush(g)


def _pintar(p: QPainter, forma: QPainterPath, pincel: QBrush, contorno: bool = True) -> None:
    p.setBrush(pincel)
    p.setPen(_caneta() if contorno else Qt.PenStyle.NoPen)
    p.drawPath(forma)


def _sombra_embaixo(p: QPainter, forma: QPainterPath, y0: float, y1: float, alfa: float = 0.35) -> None:
    """Escurece a parte de baixo da forma (onde ela encosta)."""
    g = QLinearGradient(QPointF(0, y0), QPointF(0, y1))
    g.setColorAt(0.0, _cor((20, 18, 40), 0.0))
    g.setColorAt(1.0, _cor((20, 18, 40), alfa))
    p.save()
    p.setClipPath(forma, Qt.ClipOperation.IntersectClip)
    p.fillRect(forma.boundingRect().adjusted(-1, -1, 1, 1), QBrush(g))
    p.restore()


def _brilho(p: QPainter, caminho: QPainterPath, largura: float = 0.9, alfa: float = 0.55,
            dentro: QPainterPath | None = None) -> None:
    """Risco de luz; com `dentro`, não sai da forma."""
    p.save()
    if dentro is not None:
        p.setClipPath(dentro, Qt.ClipOperation.IntersectClip)
    p.setBrush(Qt.BrushStyle.NoBrush)
    p.setPen(_caneta((255, 255, 255), largura, alfa))
    p.drawPath(caminho)
    p.restore()


def _curva(*pts) -> QPainterPath:
    """Caminho por pontos: o primeiro, depois trincas (c1, c2, fim) de Bézier."""
    c = QPainterPath(QPointF(*pts[0]))
    resto = pts[1:]
    for i in range(0, len(resto) - 2, 3):
        c.cubicTo(QPointF(*resto[i]), QPointF(*resto[i + 1]), QPointF(*resto[i + 2]))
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
    _pintar(p, forma, _redondo(rgb, x, y, r))
    _brilho(p, _curva((x - 0.55 * r, y - 0.05 * r), (x - 0.55 * r, y - 0.45 * r),
                      (x - 0.25 * r, y - 0.62 * r), (x + 0.05 * r, y - 0.6 * r)),
            largura=0.32 * r + 0.2, alfa=0.7)


def _poligono(*pts) -> QPainterPath:
    c = QPainterPath()
    c.addPolygon(QPolygonF([QPointF(x, y) for x, y in pts]))
    c.closeSubpath()
    return c


def _sombra_contato(p: QPainter, w: float) -> None:
    """Sombrinha do chapéu na cabeça, logo abaixo da aba."""
    g = QRadialGradient(QPointF(0, 0.15), w / 2)
    g.setColorAt(0.0, _cor((0, 0, 0), 0.22))
    g.setColorAt(1.0, _cor((0, 0, 0), 0.0))
    p.setPen(Qt.PenStyle.NoPen)
    p.setBrush(QBrush(g))
    p.save()
    p.scale(1.0, 0.16)
    p.drawEllipse(QPointF(0, 0.6), w / 2, w / 2)
    p.restore()


# ------------------------------------------------------------------ os chapéus
def _gorro_natal(p: QPainter) -> None:
    _sombra_contato(p, 14.0)
    corpo = _curva((-6.2, -1.2),
                   (-6.6, -6.2), (-2.6, -8.9), (1.2, -8.0),
                   (4.2, -7.5), (6.1, -5.8), (6.9, -3.6),        # a ponta cai de lado
                   (6.4, -2.6), (6.3, -1.8), (6.2, -1.2))
    corpo.closeSubpath()
    _pintar(p, corpo, _vertical(COR_VERMELHO, -8.9, -1.0, 0.22, 0.28))
    _sombra_embaixo(p, corpo, -5.0, -1.2, 0.25)
    # dobra do tecido
    p.setBrush(Qt.BrushStyle.NoBrush)
    p.setPen(_caneta(_tom(COR_VERMELHO, -0.35), 0.45, 0.8))
    p.drawPath(_curva((1.6, -6.6), (3.4, -6.2), (4.8, -5.0), (5.6, -3.6)))
    _brilho(p, _curva((-4.8, -3.6), (-4.8, -5.8), (-3.0, -7.5), (-0.6, -7.8)), 0.85, 0.5, corpo)
    barra = _pelucia(0.0, -1.15, 14.6, 2.9, 8)
    _pintar(p, barra, _vertical(COR_BRANCO, -2.7, 0.3, 0.1, 0.16))
    _sombra_embaixo(p, barra, -1.3, 0.3, 0.18)
    _pompom(p, 7.0, -3.4, 1.85)


def _cone_ano_novo(p: QPainter) -> None:
    _sombra_contato(p, 11.0)
    cone = _curva((-5.0, 0.0), (-3.4, -2.6), (-1.4, -6.0), (-0.3, -8.0),
                  (0.0, -8.4), (0.0, -8.4), (0.3, -8.0),
                  (1.4, -6.0), (3.4, -2.6), (5.0, 0.0))
    cone.cubicTo(QPointF(2.0, 0.8), QPointF(-2.0, 0.8), QPointF(-5.0, 0.0))   # base curva (é redondo)
    _pintar(p, cone, _vertical(COR_CONE, -8.4, 0.6, 0.25, 0.25), contorno=False)
    p.save()
    p.setClipPath(cone, Qt.ClipOperation.IntersectClip)
    p.setPen(Qt.PenStyle.NoPen)
    p.setBrush(_vertical(COR_CONE_FAIXA, -8.4, 0.6, 0.25, 0.2))
    for y in (-1.6, -4.6):                                   # faixas em espiral
        faixa = _curva((-6.5, y + 0.9), (-2.0, y + 0.2), (2.5, y - 1.6), (6.5, y - 2.4))
        faixa.lineTo(6.5, y - 0.9)
        faixa.cubicTo(QPointF(2.5, y - 0.1), QPointF(-2.0, y + 1.7), QPointF(-6.5, y + 2.4))
        faixa.closeSubpath()
        p.drawPath(faixa)
    for x, y in ((-2.0, -3.0), (2.3, -5.6), (1.2, -1.2)):    # confetes
        p.setBrush(_cor(COR_BRANCO, 0.85))
        p.drawEllipse(QPointF(x, y), 0.42, 0.42)
    lado = QLinearGradient(QPointF(-5, 0), QPointF(5, 0))    # volume: o lado direito na sombra
    lado.setColorAt(0.0, _cor((255, 255, 255), 0.12))
    lado.setColorAt(0.55, _cor((0, 0, 0), 0.0))
    lado.setColorAt(1.0, _cor((20, 10, 40), 0.3))
    p.fillRect(QRectF(-6, -9, 12, 10), QBrush(lado))
    p.restore()
    p.setBrush(Qt.BrushStyle.NoBrush)
    p.setPen(_caneta())
    p.drawPath(cone)
    _brilho(p, _curva((-3.0, -1.2), (-2.4, -3.0), (-1.4, -5.2), (-0.7, -6.6)), 0.7, 0.55, cone)
    # franjinha de papel na ponta
    p.setPen(_caneta(_tom(COR_CONE_FAIXA, -0.15), 0.42))
    for a in (-60, -30, 0, 30, 60):
        r = math.radians(a - 90)
        p.drawLine(QPointF(0.0, -8.5), QPointF(math.cos(r) * 1.5, -8.5 + math.sin(r) * 1.3))
    _pompom(p, 0.0, -8.5, 0.85, COR_CONE_FAIXA, fofo=False)


def _bone_cutuque(p: QPainter) -> None:
    _sombra_contato(p, 13.0)
    # aba para a frente (direita), por baixo da cúpula
    aba = _curva((2.0, -0.6), (4.5, -2.2), (8.6, -1.9), (9.3, -0.6),
                 (9.6, 0.1), (8.0, 0.6), (5.0, 0.4))
    aba.lineTo(2.0, 0.3)
    aba.closeSubpath()
    _pintar(p, aba, _vertical(COR_BONE_ABA, -2.2, 0.6, 0.18, 0.3))
    p.setPen(_caneta(_tom(COR_BONE_ABA, 0.35), 0.35, 0.7))                 # pesponto da aba
    p.setBrush(Qt.BrushStyle.NoBrush)
    p.drawPath(_curva((4.6, -1.1), (6.2, -1.6), (8.0, -1.4), (8.7, -0.5)))
    cupula = _curva((-6.6, 0.3), (-6.8, -7.9), (6.8, -7.9), (6.6, 0.3))
    cupula.cubicTo(QPointF(2.5, 0.8), QPointF(-2.5, 0.8), QPointF(-6.6, 0.3))
    _pintar(p, cupula, _vertical(COR_BONE, -7.6, 0.6, 0.3, 0.25))
    _sombra_embaixo(p, cupula, -2.0, 0.6, 0.25)
    p.save()                                                                # gomos (costuras)
    p.setClipPath(cupula, Qt.ClipOperation.IntersectClip)
    p.setBrush(Qt.BrushStyle.NoBrush)
    p.setPen(_caneta(_tom(COR_BONE, -0.3), 0.35, 0.8))
    for x0 in (-3.4, 3.4):
        p.drawPath(_curva((0.0, -5.9), (x0 * 0.5, -4.6), (x0, -2.0), (x0 * 1.1, 0.6)))
    p.restore()
    _brilho(p, _curva((-5.0, -2.2), (-5.0, -4.6), (-3.4, -6.0), (-1.4, -6.4)), 0.85, 0.45, cupula)
    _pompom(p, 0.0, -5.95, 0.85, COR_BONE_ABA, fofo=False)                  # botãozinho
    # estrelinha na cor do boné, mais clara (o X vermelho lembrava fechar/alerta)
    pontas = []
    for k in range(10):
        r = 2.0 if k % 2 == 0 else 0.85
        a = math.radians(-90 + 36 * k)
        pontas.append((math.cos(a) * r, -3.0 + math.sin(a) * r))
    p.setPen(_caneta(_tom(COR_BONE, -0.3), 0.3, 0.6))
    p.setBrush(_cor(_tom(COR_BONE, 0.62)))
    p.drawPath(_poligono(*pontas))


def _touca(p: QPainter) -> None:
    _sombra_contato(p, 13.0)
    corpo = _curva((-6.4, -1.0),
                   (-6.4, -6.4), (-1.5, -8.6), (1.5, -7.0),
                   (-1.0, -8.2), (-6.0, -8.0), (-8.4, -4.6),         # longa, cai para a esquerda
                   (-9.8, -3.2), (-10.0, -2.6), (-10.2, -2.2),
                   (-7.0, -3.4), (-1.0, -6.0), (3.0, -6.2),
                   (5.5, -5.6), (6.4, -3.0), (6.4, -1.0))
    corpo.closeSubpath()
    _pintar(p, corpo, _vertical(COR_TOUCA, -8.6, -1.0, 0.3, 0.28))
    p.save()                                                     # tricô: carreiras curvas
    p.setClipPath(corpo, Qt.ClipOperation.IntersectClip)
    p.setBrush(Qt.BrushStyle.NoBrush)
    p.setPen(_caneta(_tom(COR_TOUCA, -0.28), 0.32, 0.55))
    for i in range(4):
        y = -3.0 - 1.3 * i
        p.drawPath(_curva((-10.5, y + 2.4 - 0.2 * i), (-5.0, y - 0.6), (1.0, y - 1.0), (7.0, y + 0.5)))
    p.restore()
    _brilho(p, _curva((3.5, -5.4), (1.0, -6.2), (-2.0, -6.4), (-4.6, -5.6)), 0.75, 0.4, corpo)
    # barra canelada
    barra = QPainterPath()
    barra.addRoundedRect(QRectF(-7.0, -2.65, 14.0, 3.1), 1.35, 1.35)
    _pintar(p, barra, _vertical(COR_TOUCA_FAIXA, -2.65, 0.45, 0.25, 0.22))
    p.save()
    p.setClipPath(barra, Qt.ClipOperation.IntersectClip)
    p.setPen(_caneta(_tom(COR_TOUCA_FAIXA, -0.25), 0.38, 0.7))
    x = -6.1
    while x < 6.5:
        p.drawLine(QPointF(x, -2.2), QPointF(x, 0.1))
        x += 1.1
    p.restore()
    p.setBrush(Qt.BrushStyle.NoBrush)
    p.setPen(_caneta())
    p.drawPath(barra)
    _pompom(p, -10.3, -1.6, 1.75)


def _gema(p: QPainter, x: float, y: float, r: float, rgb) -> None:
    gema = _poligono((x, y - r), (x + r, y), (x, y + r), (x - r, y))
    _pintar(p, gema, _redondo(rgb, x, y, r))
    p.setPen(Qt.PenStyle.NoPen)
    p.setBrush(_cor((255, 255, 255), 0.75))
    p.drawPath(_poligono((x - 0.15 * r, y - 0.75 * r), (x + 0.2 * r, y - 0.3 * r), (x - 0.45 * r, y - 0.1 * r)))


def _coroa(p: QPainter) -> None:
    _sombra_contato(p, 13.0)
    # o lado de dentro (atrás), mais escuro: dá profundidade
    dentro = _poligono((-5.6, -3.0), (-5.0, -6.2), (5.0, -6.2), (5.6, -3.0))
    _pintar(p, dentro, QBrush(_cor(_tom(COR_OURO_ESC, -0.35))), contorno=False)
    frente = _curva((-6.0, 0.0), (-6.1, -2.4), (-6.3, -4.6), (-6.4, -7.1))
    frente.lineTo(-3.0, -4.4)
    frente.lineTo(0.0, -8.0)
    frente.lineTo(3.0, -4.4)
    frente.lineTo(6.4, -7.1)
    frente.cubicTo(QPointF(6.3, -4.6), QPointF(6.1, -2.4), QPointF(6.0, 0.0))
    frente.cubicTo(QPointF(2.5, 0.6), QPointF(-2.5, 0.6), QPointF(-6.0, 0.0))
    ouro = QLinearGradient(QPointF(-6.4, -8.0), QPointF(6.4, 0.5))     # metal: faixas de luz
    ouro.setColorAt(0.0, _cor(_tom(COR_OURO, 0.45)))
    ouro.setColorAt(0.35, _cor(COR_OURO))
    ouro.setColorAt(0.55, _cor(_tom(COR_OURO, 0.3)))
    ouro.setColorAt(0.8, _cor(COR_OURO_ESC))
    ouro.setColorAt(1.0, _cor(_tom(COR_OURO_ESC, -0.2)))
    _pintar(p, frente, QBrush(ouro))
    faixa = _curva((-6.25, -2.75), (-2.5, -2.25), (2.5, -2.25), (6.25, -2.75))
    faixa.lineTo(6.1, 0.0)
    faixa.cubicTo(QPointF(2.5, 0.6), QPointF(-2.5, 0.6), QPointF(-6.1, 0.0))
    faixa.closeSubpath()
    _pintar(p, faixa, _vertical(COR_OURO_ESC, -2.8, 0.6, 0.2, 0.25))
    p.setPen(_caneta(_tom(COR_OURO, 0.5), 0.3, 0.7))                   # filete de luz na faixa
    p.setBrush(Qt.BrushStyle.NoBrush)
    p.drawPath(_curva((-5.6, -2.2), (-2.5, -1.75), (2.5, -1.75), (5.6, -2.2)))
    for x, cor in ((-3.6, COR_JOIA), (0.0, COR_JOIA_B), (3.6, COR_JOIA)):
        _gema(p, x, -1.15, 1.05 if x == 0 else 0.9, cor)
    for x, y in ((-6.4, -7.1), (0.0, -8.0), (6.4, -7.1)):               # pérolas nas pontas
        _pompom(p, x, y - 0.25, 0.82, COR_BRANCO, fofo=False)
    _brilho(p, _curva((-4.9, -3.4), (-4.9, -4.4), (-4.8, -5.2), (-4.7, -5.6)), 0.6, 0.7, frente)
    _brilho(p, _curva((0.9, -4.0), (1.1, -4.6), (1.3, -5.2), (1.5, -5.7)), 0.5, 0.6, frente)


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
