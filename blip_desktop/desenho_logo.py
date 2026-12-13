"""A logo da primeira vez, desenhada em código (sem imagem nem vídeo): a palavra **blip** em
minúsculas, geométrica e arredondada. O pingo do **i** é o LED dele: acende primeiro e solta
um anel de radar (o "blip"); as letras sobem um pouco e aparecem da esquerda para a direita;
seguram e somem juntas.

Cada letra é **uma forma só**: a haste e a barriga viram um contorno único
(`QPainterPathStroker` + `simplified`), preenchido de uma vez. Nada de traço por cima de traço,
então não aparece emenda nem sobreposição quando a logo fica transparente. É luz projetada:
sem o contorno escuro dos desenhos dele, com um halo ciano fraco em volta.

Só desenho: `desenhar_logo(p, cx, cy, h, t)` com `t` em segundos desde o começo da logo
(0 … primeira_vez.LOGO_ANIM_S).
"""
from __future__ import annotations

import math
from functools import lru_cache

from PySide6.QtCore import QPointF, QRectF, QSize, Qt
from PySide6.QtGui import QColor, QImage, QPainter, QPainterPath, QPainterPathStroker, QPen, QRadialGradient

from .corpo import COR_BRILHO, COR_OLHOS

PINGO_S = 0.35                # o LED acende
RADAR = (0.2, 1.0)            # o anel sai do pingo e some
LETRA_0, LETRA_PASSO, LETRA_S = 0.3, 0.09, 0.45
SOME_EM, SOME_S = 1.85, 0.45  # segura até aqui e some
SOBE = 0.18                   # quanto (em alturas-x) cada letra sobe ao aparecer
TRACO = 0.30                  # largura do traço, em alturas-x
ESPACO = 0.30                 # vão entre as letras (de traço a traço), em alturas-x
PINGO_R = 0.22                # raio do pingo do i, em alturas-x
HALO_ALFA = 0.55              # o brilho em volta das letras (desfocado, não é contorno)
HALO_PASSOS = 3               # quantas vezes reduz pela metade antes de ampliar de volta


def _f(t: float, t0: float, d: float) -> float:
    return max(0.0, min(1.0, (t - t0) / d))


def _sai(x: float) -> float:
    """Desacelera no fim (ease-out cúbico)."""
    return 1.0 - (1.0 - x) ** 3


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


def _esqueleto(c: str, x: float, h: float) -> QPainterPath:
    """O caminho do meio do traço de uma letra, com a linha de base em y = 0."""
    r = 0.5 * h
    s = QPainterPath()
    if c == "b":
        s.moveTo(x, -1.75 * h); s.lineTo(x, 0)
        s.addEllipse(QPointF(x + r, -r), r, r)
    elif c == "l":
        s.moveTo(x, -1.75 * h); s.lineTo(x, 0)
    elif c == "i":
        s.moveTo(x, -1.0 * h); s.lineTo(x, 0)
    elif c == "p":
        s.moveTo(x, -1.0 * h); s.lineTo(x, 0.75 * h)
        s.addEllipse(QPointF(x + r, -r), r, r)
    return s


@lru_cache(maxsize=16)
def _formas(h: float) -> tuple[tuple[str, float, QPainterPath], ...]:
    """Cada letra já como uma forma só (contorno do traço, unido e sem sobreposição)."""
    st = QPainterPathStroker()
    st.setWidth(TRACO * h)
    st.setCapStyle(Qt.PenCapStyle.RoundCap)
    st.setJoinStyle(Qt.PenJoinStyle.RoundJoin)
    saida = []
    for c, x in _letras(h):
        saida.append((c, x, st.createStroke(_esqueleto(c, x, h)).simplified()))   # par-ímpar: a barriga fica oca
    return tuple(saida)


def _desfocar(img: QImage, passos: int) -> QImage:
    """Desfoque barato e liso: reduz pela metade `passos` vezes e amplia de volta (suave)."""
    tams: list[QSize] = []
    atual = img
    for _ in range(passos):
        tams.append(atual.size())
        atual = atual.scaled(max(1, atual.width() // 2), max(1, atual.height() // 2),
                             Qt.AspectRatioMode.IgnoreAspectRatio, Qt.TransformationMode.SmoothTransformation)
    for t in reversed(tams):
        atual = atual.scaled(t, Qt.AspectRatioMode.IgnoreAspectRatio, Qt.TransformationMode.SmoothTransformation)
    return atual


@lru_cache(maxsize=4)
def _halos(h: float) -> tuple[tuple[QImage, QPointF], ...]:
    """O brilho de cada letra: a forma em ciano, desfocada uma vez só (fica no cache)."""
    saida = []
    folga = 0.6 * h
    for _c, _x, forma in _formas(h):
        r = forma.boundingRect().adjusted(-folga, -folga, folga, folga)
        m = 2 ** HALO_PASSOS                                # múltiplo: as metades não arredondam
        r.setWidth(math.ceil(r.width() / m) * m)
        r.setHeight(math.ceil(r.height() / m) * m)
        img = QImage(round(r.width()), round(r.height()), QImage.Format.Format_ARGB32_Premultiplied)
        img.fill(Qt.GlobalColor.transparent)
        p = QPainter(img)
        p.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        p.translate(-r.left(), -r.top())
        p.setPen(QPen(_cor(COR_OLHOS), 0.12 * h))
        p.setBrush(_cor(COR_OLHOS))
        p.drawPath(forma)
        p.end()
        saida.append((_desfocar(img, HALO_PASSOS), r.topLeft()))
    return tuple(saida)


def pingo(h: float) -> QPointF:
    """Onde fica o pingo do i (o LED), com a palavra começando em 0 e a base em 0."""
    xi = next(x for c, x in _letras(h) if c == "i")
    return QPointF(xi, -1.55 * h)


def alfa_total(t: float) -> float:
    return 1.0 - _sai(_f(t, SOME_EM, SOME_S))


def desenhar_logo(p: QPainter, cx: float, cy: float, h: float, t: float) -> None:
    """A logo centrada em (cx, cy) (meio da altura-x), com altura-x `h`, no instante `t`."""
    if t < 0:
        return
    alfa = alfa_total(t)
    if alfa <= 0:
        return
    h = round(h, 1)
    p.save()
    p.setRenderHint(QPainter.RenderHint.Antialiasing, True)
    p.translate(cx - largura(h) / 2, cy + h / 2)           # linha de base
    p.setPen(Qt.PenStyle.NoPen)
    for i, ((c, x, forma), (halo, canto)) in enumerate(zip(_formas(h), _halos(h))):
        k = _sai(_f(t, LETRA_0 + i * LETRA_PASSO, LETRA_S))
        if k <= 0:
            continue
        p.save()
        p.translate(0, SOBE * h * (1.0 - k))
        p.setOpacity(HALO_ALFA * alfa * k)
        p.drawImage(canto, halo)
        p.setOpacity(1.0)
        p.fillPath(forma, _cor(COR_BRILHO, alfa * k))
        p.restore()
    # o pingo do i: o LED dele (acende antes das letras, com brilho próprio)
    c = pingo(h)
    luz = _sai(_f(t, 0.0, PINGO_S))
    if luz > 0:
        r = PINGO_R * h
        g = QRadialGradient(c, r * 3.2)
        g.setColorAt(0.0, _cor(COR_OLHOS, 0.55 * alfa * luz))
        g.setColorAt(0.35, _cor(COR_OLHOS, 0.22 * alfa * luz))
        g.setColorAt(1.0, _cor(COR_OLHOS, 0.0))
        p.setBrush(g)
        p.drawEllipse(c, r * 3.2, r * 3.2)
        p.setBrush(_cor(COR_OLHOS, alfa * luz))
        p.drawEllipse(c, r * (0.6 + 0.4 * luz), r * (0.6 + 0.4 * luz))
    # o anel de radar
    k = _f(t, RADAR[0], RADAR[1] - RADAR[0])
    if 0 < k < 1:
        p.setBrush(Qt.BrushStyle.NoBrush)
        p.setPen(QPen(_cor(COR_OLHOS, alfa * (1 - k) ** 1.5 * 0.8), max(1.5, 0.07 * h)))
        raio = PINGO_R * h + _sai(k) * 2.4 * h
        p.drawEllipse(QRectF(c.x() - raio, c.y() - raio, 2 * raio, 2 * raio))
    p.restore()
