"""A logo da primeira vez, desenhada em código (sem imagem nem vídeo): a palavra **blip** em
minúsculas, geométrica e arredondada. O pingo do **i** é o LED dele: acende primeiro, solta um
anel de radar (o "blip") e as letras aparecem da esquerda para a direita com uma escala leve;
seguram e dissolvem. Contorno único e luz chapada (docs/estilo-visual.md).

Só desenho: `desenhar_logo(p, cx, cy, h, t)` com `t` em segundos desde o começo da logo
(0 … primeira_vez.LOGO_S).
"""
from __future__ import annotations

from PySide6.QtCore import QPointF, QRectF, Qt
from PySide6.QtGui import QColor, QPainter, QPen

from .corpo import COR_BRILHO, COR_OLHOS
from .estilo import COR_CONTORNO

PINGO_S = 0.3                 # o LED acende
RADAR = (0.25, 0.95)          # o anel sai do pingo e some
LETRA_0, LETRA_PASSO, LETRA_S = 0.35, 0.12, 0.25
SEGURA_ATE, SOME_S = 1.6, 0.4  # segura ~0,6 s depois da última letra; dissolve em 0,4 s
TRACO = 0.30                  # largura do traço, em alturas-x
ESPACO = 0.30                 # vão entre as letras (de traço a traço), em alturas-x


def _f(t: float, t0: float, d: float) -> float:
    return max(0.0, min(1.0, (t - t0) / d))


def _suave(x: float) -> float:
    return x * x * (3 - 2 * x)


def _cor(rgb, a: float = 1.0) -> QColor:
    c = QColor(*rgb)
    c.setAlphaF(max(0.0, min(1.0, a)))
    return c


def largura(h: float) -> float:
    """Largura da palavra (h = altura-x): b (1) + l (0) + i (0) + p (1), os traços e os vãos."""
    return (2.0 + TRACO * 4 + ESPACO * 3) * h


def _letras(h: float) -> list[tuple[str, float]]:
    """Cada letra e o x do seu traço vertical, com a palavra começando em 0."""
    x, saida = TRACO * h / 2, []
    for c in "blip":
        saida.append((c, x))
        x += (1.0 if c in "bp" else 0.0) * h + (TRACO + ESPACO) * h
    return saida


def _letra(p: QPainter, c: str, x: float, h: float) -> None:
    """Uma letra com a linha de base em y = 0 (só o traço; a caneta já está escolhida)."""
    r = 0.5 * h
    if c == "b":
        p.drawLine(QPointF(x, -1.75 * h), QPointF(x, 0))
        p.drawEllipse(QPointF(x + r, -r), r, r)
    elif c == "l":
        p.drawLine(QPointF(x, -1.75 * h), QPointF(x, 0))
    elif c == "i":
        p.drawLine(QPointF(x, -1.0 * h), QPointF(x, 0))
    elif c == "p":
        p.drawLine(QPointF(x, -1.0 * h), QPointF(x, 0.75 * h))
        p.drawEllipse(QPointF(x + r, -r), r, r)


def desenhar_logo(p: QPainter, cx: float, cy: float, h: float, t: float) -> None:
    """A logo centrada em (cx, cy) (meio da altura-x), com altura-x `h`, no instante `t`."""
    alfa = 1.0 - _f(t, SEGURA_ATE, SOME_S)
    if alfa <= 0:
        return
    p.save()
    p.setRenderHint(QPainter.RenderHint.Antialiasing, True)
    w = largura(h)
    p.translate(cx - w / 2, cy + h / 2)           # linha de base
    letras = _letras(h)
    for i, (c, x) in enumerate(letras):
        k = _suave(_f(t, LETRA_0 + i * LETRA_PASSO, LETRA_S))
        if k <= 0:
            continue
        p.save()
        meio = x + (0.5 * h if c in "bp" else 0.0)
        p.translate(meio, -0.5 * h)
        s = 0.82 + 0.18 * k
        p.scale(s, s)
        p.translate(-meio, 0.5 * h)
        p.setBrush(Qt.BrushStyle.NoBrush)
        for rgb, larg in ((COR_CONTORNO, TRACO * h + max(2.0, 0.12 * h)), (COR_BRILHO, TRACO * h)):
            pen = QPen(_cor(rgb, alfa * k), larg, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap,
                       Qt.PenJoinStyle.RoundJoin)
            p.setPen(pen)
            _letra(p, c, x, h)
        p.restore()
    # o pingo do i: o LED dele
    xi = next(x for c, x in letras if c == "i")
    pingo = QPointF(xi, -1.55 * h)
    luz = _suave(_f(t, 0.0, PINGO_S))
    rr = 0.21 * h
    p.setPen(QPen(_cor(COR_CONTORNO, alfa * max(luz, 0.4)), max(2.0, 0.12 * h)))
    p.setBrush(_cor(COR_OLHOS, alfa * luz))
    p.drawEllipse(pingo, rr, rr)
    # o anel de radar
    k = _f(t, RADAR[0], RADAR[1] - RADAR[0])
    if 0 < k < 1:
        p.setBrush(Qt.BrushStyle.NoBrush)
        p.setPen(QPen(_cor(COR_OLHOS, alfa * (1 - k) * 0.9), max(1.5, 0.08 * h)))
        raio = rr + k * 2.6 * h
        p.drawEllipse(QRectF(pingo.x() - raio, pingo.y() - raio, 2 * raio, 2 * raio))
    p.restore()
