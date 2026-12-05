"""Desenho dos chapéus do Blip em Qt.

`desenhar_chapeu(p, id)` desenha em u (u = lado / 26) com a origem no topo central da
cabeça: a aba do chapéu em y = 0 e o resto para cima (y negativo). A cabeça tem uns 22 u
de largura; os chapéus têm de 12 a 18 u de largura e de 5 a 10 u de altura.
`CAIXA[id]` é o retângulo (x, y, w, h) do chapéu na mesma origem.
"""
from __future__ import annotations

from PySide6.QtCore import QPointF, QRectF, Qt
from PySide6.QtGui import QBrush, QColor, QPainter, QPainterPath, QPen, QPolygonF

COR_CONTORNO = (52, 58, 74)
COR_VERMELHO, COR_BRANCO = (226, 84, 70), (250, 246, 240)
COR_CONE, COR_CONE_FAIXA = (190, 120, 230), (250, 208, 76)
COR_BONE, COR_BONE_ABA = (70, 110, 190), (50, 82, 150)
COR_TOUCA, COR_TOUCA_FAIXA = (110, 100, 200), (190, 184, 240)
COR_OURO, COR_OURO_ESC, COR_JOIA = (250, 208, 76), (214, 160, 40), (226, 84, 70)
COR_JOIA_B = (84, 160, 236)

CAIXA: dict[str, tuple[float, float, float, float]] = {
    "gorro_natal": (-7.5, -9.0, 16.0, 9.5),
    "cone_ano_novo": (-5.5, -8.8, 11.0, 8.8),
    "bone_cutuque": (-7.0, -7.6, 16.0, 8.0),
    "touca": (-11.9, -8.6, 18.3, 9.4),
    "coroa": (-7.0, -8.7, 14.0, 9.2),
}


def _cor(rgb, alfa: float = 1.0) -> QColor:
    c = QColor(*rgb)
    c.setAlphaF(max(0.0, min(1.0, alfa)))
    return c


def _forma(p: QPainter, rgb, contorno: bool = True) -> None:
    """Preenchimento cheio com contorno fino."""
    p.setBrush(QBrush(_cor(rgb)))
    if contorno:
        p.setPen(QPen(_cor(COR_CONTORNO), 0.55, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap,
                      Qt.PenJoinStyle.RoundJoin))
    else:
        p.setPen(Qt.PenStyle.NoPen)


def _traco(p: QPainter, rgb, largura: float) -> None:
    p.setBrush(Qt.BrushStyle.NoBrush)
    p.setPen(QPen(_cor(rgb), largura, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap,
                  Qt.PenJoinStyle.RoundJoin))


def _pompom(p: QPainter, x: float, y: float, r: float, rgb=COR_BRANCO) -> None:
    _forma(p, rgb)
    p.drawEllipse(QPointF(x, y), r, r)


def _poligono(p: QPainter, *pts) -> None:
    p.drawPolygon(QPolygonF([QPointF(x, y) for x, y in pts]))


def _faixa(p: QPainter, x: float, y: float, w: float, h: float, rgb) -> None:
    _forma(p, rgb)
    p.drawRoundedRect(QRectF(x, y, w, h), h / 2.2, h / 2.2)


def _gorro_natal(p: QPainter) -> None:
    corpo = QPainterPath(QPointF(-6.2, -1.2))
    corpo.cubicTo(QPointF(-6.5, -6.0), QPointF(-2.5, -8.6), QPointF(1.0, -7.8))
    corpo.cubicTo(QPointF(4.0, -7.4), QPointF(6.0, -5.6), QPointF(6.8, -3.4))   # ponta cai de lado
    corpo.lineTo(6.2, -1.2)
    corpo.closeSubpath()
    _forma(p, COR_VERMELHO)
    p.drawPath(corpo)
    _faixa(p, -7.2, -2.6, 14.4, 3.0, COR_BRANCO)
    _pompom(p, 7.0, -3.0, 1.7)


def _cone_ano_novo(p: QPainter) -> None:
    cone = QPainterPath(QPointF(-5.0, 0.0))
    cone.lineTo(0.0, -7.4)
    cone.lineTo(5.0, 0.0)
    cone.closeSubpath()
    _forma(p, COR_CONE)
    p.drawPath(cone)
    p.save()
    p.setClipPath(cone)
    _forma(p, COR_CONE_FAIXA, contorno=False)
    for y in (-2.0, -4.8):                      # faixas inclinadas
        _poligono(p, (-6.0, y + 0.6), (6.0, y - 1.6), (6.0, y + 0.2), (-6.0, y + 2.4))
    p.restore()
    _traco(p, COR_CONTORNO, 0.55)
    p.drawPath(cone)
    _pompom(p, 0.0, -7.6, 1.15, COR_CONE_FAIXA)


def _bone_cutuque(p: QPainter) -> None:
    # aba para a frente (direita), por baixo da cúpula
    _forma(p, COR_BONE_ABA)
    p.drawEllipse(QRectF(1.0, -2.2, 8.0, 2.6))
    cupula = QPainterPath(QPointF(-6.6, 0.3))
    cupula.cubicTo(QPointF(-6.8, -7.8), QPointF(6.8, -7.8), QPointF(6.6, 0.3))
    cupula.closeSubpath()
    _forma(p, COR_BONE)
    p.drawPath(cupula)
    _pompom(p, 0.0, -5.9, 0.8, COR_BONE_ABA)                    # botãozinho
    # "X" de "não cutuque"
    _traco(p, COR_BRANCO, 0.9)
    p.drawLine(QPointF(-1.7, -4.6), QPointF(1.7, -1.4))
    p.drawLine(QPointF(-1.7, -1.4), QPointF(1.7, -4.6))


def _touca(p: QPainter) -> None:
    corpo = QPainterPath(QPointF(-6.4, -1.0))
    corpo.cubicTo(QPointF(-6.4, -6.4), QPointF(-1.5, -8.6), QPointF(1.5, -7.0))
    corpo.cubicTo(QPointF(-1.0, -8.2), QPointF(-6.0, -8.0), QPointF(-8.4, -4.6))   # longa, cai para a esquerda
    corpo.cubicTo(QPointF(-9.8, -3.2), QPointF(-10.0, -2.6), QPointF(-10.2, -2.2))
    corpo.cubicTo(QPointF(-7.0, -3.4), QPointF(-1.0, -6.0), QPointF(3.0, -6.2))
    corpo.cubicTo(QPointF(5.5, -5.6), QPointF(6.4, -3.0), QPointF(6.4, -1.0))
    corpo.closeSubpath()
    _forma(p, COR_TOUCA)
    p.drawPath(corpo)
    _faixa(p, -7.0, -2.4, 14.0, 2.9, COR_TOUCA_FAIXA)
    _pompom(p, -10.3, -1.6, 1.6)


def _coroa(p: QPainter) -> None:
    _forma(p, COR_OURO)
    _poligono(p, (-6.0, 0.0), (-6.4, -7.0), (-3.0, -4.2), (0.0, -7.8), (3.0, -4.2), (6.4, -7.0), (6.0, 0.0))
    _faixa(p, -6.2, -2.6, 12.4, 3.0, COR_OURO_ESC)
    for x, cor in ((-3.6, COR_JOIA), (0.0, COR_JOIA_B), (3.6, COR_JOIA)):
        _forma(p, cor)
        p.drawEllipse(QPointF(x, -1.1), 0.9, 0.9)
    for x, y in ((-6.4, -7.0), (0.0, -7.8), (6.4, -7.0)):       # bolinhas nas pontas
        _forma(p, COR_BRANCO)
        p.drawEllipse(QPointF(x, y), 0.8, 0.8)
    _traco(p, COR_BRANCO, 0.7)                                  # brilho
    p.drawLine(QPointF(-4.6, -5.4), QPointF(-3.8, -4.0))
    p.drawLine(QPointF(1.2, -5.8), QPointF(2.0, -4.6))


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
