"""Desenho do Blip em Qt, porte de roboDesenhar (mascote.cpp), suavizado.

O quadro tem 26 x 26 u (u = lado / 26) com origem no canto de cima à
esquerda; efeitos (Z, corações, notas) podem sair para y < 0. Tudo em
coordenadas fracionárias: nada "anda de pixel em pixel".
"""
from __future__ import annotations

import math

from PySide6.QtCore import QPointF, QRectF, Qt
from PySide6.QtGui import QBrush, QColor, QLinearGradient, QPainter, QPainterPath, QPen, QPolygonF

from .animacao import Quadro
from .desenho_chapeus import desenhar_chapeu
from .estilo import COR_CONTORNO, CONTORNO_U
from .giro import CENTRO as CENTRO_GIRO, fundo, largura
from .rosto import (
    BASE_U, BORDA, CAB_BASE, CAB_L, CAB_A, CAB_R, CAB_Y, CENTRO_X, MAO_R, OLHAR_AX,
    OLHAR_AY, OLHO_ESC, OLHO_Y, VIRAR_DX, Forma, Humor, Olho, Rosto, base_antena_u, olho_virado,
    palp_cobre, ponta_antena_u,
)

COR_CABECA = (200, 206, 220)
COR_CABECA_BAIXO = (168, 176, 194)      # o aro escurece para baixo: volume, não brilho
COR_MEMBROS = (150, 158, 178)
COR_MAO = (186, 194, 212)                # entre o aro e as hastes: a mão lê no escuro e no claro
COR_VISOR = (10, 14, 24)
COR_ROSA = (255, 86, 150)
COR_OLHOS = (120, 220, 255)
COR_LED_APAGADO = (100, 110, 134)
COR_BRILHO = (235, 240, 250)
COR_PENSA = (150, 158, 175)
COR_NOTA = (190, 196, 210)

LED_R = 1.2
RODINHA_TRILHO = 0.22                   # o trilho da rodinha: quanto da cor dos olhos (o resto é visor)

RUBOR_DX, RUBOR_Y = 7.0, 19.9                   # centro das bochechas (u)
SOMBRA_ALFA, SOMBRA_L, SOMBRA_A = 0.16, 0.70, 1.2   # sombra de contato: alfa, largura (× cabeça), altura (u)
SOMBRA_Y = BASE_U - 0.45                           # quase toda acima do chão (embaixo é a barra de tarefas)
SOMBRA_FOLGA_U, SOMBRA_PULO_U = 0.6, 4.0            # abaixo disso (respirar) a sombra não muda; pulo cheio

ZZZ_CICLO_S = 3.6
CORACAO_CICLO_S = 2.4


def _cor(rgb, alfa: float = 1.0) -> QColor:
    c = QColor(*rgb)
    c.setAlphaF(max(0.0, min(1.0, alfa)))
    return c


def _misturar(a, b, f: float) -> tuple[int, int, int]:
    """f = 1 -> a; f = 0 -> b."""
    f = max(0.0, min(1.0, f))
    return tuple(round(b[i] + (a[i] - b[i]) * f) for i in range(3))


def _cheio(p: QPainter, rgb, alfa: float = 1.0) -> None:
    p.setPen(Qt.PenStyle.NoPen)
    p.setBrush(QBrush(_cor(rgb, alfa)))


def _traco(p: QPainter, rgb, largura: float, alfa: float = 1.0) -> None:
    p.setBrush(Qt.BrushStyle.NoBrush)
    p.setPen(QPen(_cor(rgb, alfa), largura, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap,
                  Qt.PenJoinStyle.RoundJoin))


def _ret(p: QPainter, x, y, w, h, r) -> None:
    r = max(0.0, min(r, w / 2, h / 2))
    p.drawRoundedRect(QRectF(x, y, max(0.0, w), max(0.0, h)), r, r)


# ---------------------------------------------------------------- geometria
def _geo_cabeca(R: Rosto):
    v = max(-1.0, min(1.0, R.virar))
    l, a = CAB_L * R.sx, CAB_A * R.sy
    x, y = CENTRO_X - l / 2, CAB_BASE - a
    vl, va = l - 2 * BORDA - 0.6 * abs(v), a - 2 * BORDA
    vx, vy = CENTRO_X - vl / 2 + v * 0.6, y + BORDA
    return x, y, l, a, vx, vy, vl, va


def base_antena(R: Rosto, s: int) -> QPointF:
    return QPointF(*base_antena_u(R, s))


def ponta_antena(q: Quadro, s: int) -> QPointF:
    return QPointF(*ponta_antena_u(q.rosto, q.balanco[0] if s < 0 else q.balanco[1], s))


# ---------------------------------------------------------------- desenho
def desenhar_blip(p: QPainter, q: Quadro, lado: float, na_mao=None) -> None:
    """`na_mao(p)` desenha o adereço segurado, em u, por cima do rosto e por
    baixo das mãos que agem (a mão fica por cima do que segura)."""
    u = lado / 26.0
    p.save()
    p.setRenderHint(QPainter.RenderHint.Antialiasing, True)
    p.scale(u, u)                       # daqui pra frente, tudo em u
    R = q.rosto
    if q.no_chao and q.helice <= 0:
        if q.angulo == 0.0:
            _sombra_contato(p, q.bob, R.sx)
        elif q.chao_u is not None:
            _sombra_girado(p, q.angulo, q.chao_u)
    p.save()                            # o corpo gira em volta do centro; os efeitos, não
    if q.angulo:
        p.translate(*CENTRO_GIRO)
        p.rotate(math.degrees(q.angulo))
        p.translate(-CENTRO_GIRO[0], -CENTRO_GIRO[1])
    p.translate(0, q.bob)
    cx_, cy_, cl, ca, vx, vy, vl, va = _geo_cabeca(R)
    c = max(CONTORNO_U, 1.0 / u)        # nunca menos de 1 px (tamanho Pequeno)
    presa = q.presa if q.presa is not None and q.presa[0] == "antena" else None

    # antenas (atrás da cabeça)
    if q.helice > 0:
        _helice(p, q, cy_, c)
    elif q.antenas > 0:
        for s in (-1, 1):
            b = base_antena(R, s)
            if presa is not None and presa[1] == s:          # a do mouse: vai até a mão dele
                t = QPointF(presa[2], presa[3])
            else:
                t = ponta_antena(q, s)
                t = QPointF(b.x() + (t.x() - b.x()) * q.antenas, b.y() + (t.y() - b.y()) * q.antenas)
            _traco(p, COR_CONTORNO, 0.8 + 2 * c)
            p.drawLine(b, t)
            _traco(p, COR_MEMBROS, 0.8)
            p.drawLine(b, t)
            _cheio(p, COR_CONTORNO)
            p.drawEllipse(t, LED_R + c, LED_R + c)
            _cheio(p, _misturar(q.cor_olhos, COR_LED_APAGADO, q.led))
            p.drawEllipse(t, LED_R, LED_R)

    # mãos em repouso (atrás da cabeça, só a ponta espia)
    _maos(p, [m for m in q.maos if m[1] >= CAB_BASE - 1], c)

    # cabeça = visor quase total, com contorno por fora e o aro em dois tons
    raio = CAB_R * min(R.sx, R.sy)
    _cheio(p, COR_CONTORNO)
    _ret(p, cx_ - c, cy_ - c, cl + 2 * c, ca + 2 * c, raio + c)
    aro = QLinearGradient(0, cy_, 0, cy_ + ca)
    aro.setColorAt(0, _cor(COR_CABECA))
    aro.setColorAt(1, _cor(COR_CABECA_BAIXO))
    p.setPen(Qt.PenStyle.NoPen)
    p.setBrush(QBrush(aro))
    _ret(p, cx_, cy_, cl, ca, raio)
    _cheio(p, COR_VISOR)
    _ret(p, vx, vy, vl, va, raio - BORDA)

    # olhos
    oy = CAB_BASE - (CAB_BASE - OLHO_Y) * R.sy - R.pop * 1.5 + q.olhar[1] * OLHAR_AY
    pop = 1 + 0.35 * max(0.0, min(1.0, R.pop))
    p.save()
    p.setClipRect(QRectF(vx, vy, vl, va))
    if q.corar:                         # bochechas: elipses embaixo e por fora dos olhos (não é boca)
        _cheio(p, _misturar(COR_ROSA, COR_VISOR, 150 / 255))
        by = CAB_BASE - (CAB_BASE - RUBOR_Y) * R.sy
        for s in (-1, 1):
            p.drawEllipse(QPointF(CENTRO_X + s * RUBOR_DX * R.sx + R.virar * 1.5, by), 1.7, 1.05)
    for i, lado_olho in enumerate((-1, 1)):
        o = R.olhos[i]
        if o.forma == Forma.CARREGANDO:     # a rodinha é uma só, no meio: vira com a cabeça, não olha
            ox, y, esc = CENTRO_X + R.virar * VIRAR_DX * R.sx, oy - q.olhar[1] * OLHAR_AY, pop
        else:
            gcx, gesc = olho_virado(lado_olho, R.virar)
            ox, y, esc = CENTRO_X + gcx * R.sx + q.olhar[0] * OLHAR_AX, oy, gesc * pop
        _olho(p, ox, y, lado_olho, o, esc, R.sx, R.sy, q.abertura, q.cor_olhos)
    p.restore()

    if q.chapeu and q.chapeu_lugar == "cabeca":
        p.save()
        p.translate(CENTRO_X + R.virar, cy_ + q.chapeu_dy)
        p.rotate(math.degrees(q.chapeu_ang))
        p.scale(R.sx, R.sy)
        desenhar_chapeu(p, q.chapeu)
        p.restore()
    elif q.chapeu and q.chapeu_lugar == "mao":
        mx, my = q.maos[1]
        p.save()
        p.translate(mx, my)
        p.scale(0.8, 0.8)
        p.translate(0, 4.0)             # centra o chapéu (a caixa vai de y = -10 a 0) na mão
        desenhar_chapeu(p, q.chapeu)
        p.restore()

    if na_mao is not None:
        p.save()
        na_mao(p)
        p.restore()

    # mãos agindo (na frente da cabeça)
    _maos(p, [m for m in q.maos if m[1] < CAB_BASE - 1], c)
    p.restore()
    p.translate(0, q.bob)

    # efeitos (não giram com ele: o coração sobe para cima)
    if q.humor == Humor.DORMINDO:
        _zzz(p, q.t, q.cor_olhos)
        if q.bolha_t is not None:
            _bolha(p, q.bolha_t, q.cor_olhos)
    if q.humor == Humor.PENSANDO:
        _bolinhas(p, q.t)
    if q.coracoes_t is not None:
        _coracoes(p, q.coracoes_t)
    if q.notas_t is not None:
        _notas(p, q.notas_t)
    p.restore()


def _maos(p: QPainter, maos, c: float) -> None:
    """Mãos com contorno escuro por fora."""
    for rgb, r in ((COR_CONTORNO, MAO_R + c), (COR_MAO, MAO_R)):
        _cheio(p, rgb)
        for mx, my in maos:
            p.drawEllipse(QPointF(mx, my), r, r)


def _sombra_contato(p: QPainter, bob: float, sx: float) -> None:
    """Elipse escura sutil no chão (não segue o corpo): encolhe e clareia no pulo. A
    respiração (|bob| ≤ RESPIRA_U) não mexe nela, para nada pulsar no canto do olho."""
    alt = min(1.0, max(0.0, -bob - SOMBRA_FOLGA_U) / SOMBRA_PULO_U)
    k = 1.0 - 0.45 * alt
    p.setPen(Qt.PenStyle.NoPen)
    p.setBrush(QColor(0, 0, 0, round(255 * SOMBRA_ALFA * (1.0 - 0.6 * alt))))
    p.drawEllipse(QPointF(CENTRO_X, SOMBRA_Y), SOMBRA_L * CAB_L * sx * k / 2, SOMBRA_A / 2 * k)


def _sombra_girado(p: QPainter, ang: float, chao_u: float) -> None:
    """Girado e encostado (deitado, levantando): a sombra no chão, da largura do corpo
    deitado naquele ângulo; encolhe e clareia com o corpo longe do chão (o pulinho)."""
    baixo = CENTRO_GIRO[1] + fundo(ang, 1.0)
    alt = min(1.0, max(0.0, chao_u - baixo - SOMBRA_FOLGA_U) / SOMBRA_PULO_U)
    k = 1.0 - 0.45 * alt
    p.setPen(Qt.PenStyle.NoPen)
    p.setBrush(QColor(0, 0, 0, round(255 * SOMBRA_ALFA * (1.0 - 0.6 * alt))))
    p.drawEllipse(QPointF(CENTRO_GIRO[0], chao_u - (BASE_U - SOMBRA_Y)),
                  SOMBRA_L * largura(ang) * k / 2, SOMBRA_A / 2 * k)


def _helice(p: QPainter, q: Quadro, topo: float, c: float) -> None:
    cx = CENTRO_X + q.rosto.virar
    meia = 6.5 * abs(math.cos(q.helice))
    for rgb, extra in ((COR_CONTORNO, 2 * c), (COR_MEMBROS, 0.0)):
        _traco(p, rgb, 0.8 + extra)
        p.drawLine(QPointF(cx, topo + 0.4), QPointF(cx, topo - 2.4))
        _traco(p, rgb, 1.1 + extra)
        p.drawLine(QPointF(cx - meia, topo - 2.6), QPointF(cx + meia, topo - 2.6))
    _cheio(p, COR_CONTORNO)
    p.drawEllipse(QPointF(cx, topo - 2.6), 1.0 + c, 1.0 + c)
    _cheio(p, _misturar(q.cor_olhos, COR_LED_APAGADO, q.led))
    p.drawEllipse(QPointF(cx, topo - 2.6), 1.0, 1.0)


def _coracao(p: QPainter, cx: float, cy: float, s: float) -> None:
    r = 0.95 * s
    p.drawEllipse(QPointF(cx - 0.85 * s, cy - 0.5 * s), r, r)
    p.drawEllipse(QPointF(cx + 0.85 * s, cy - 0.5 * s), r, r)
    p.drawPolygon(QPolygonF([QPointF(cx - 1.85 * s, cy - 0.2 * s), QPointF(cx + 1.85 * s, cy - 0.2 * s),
                             QPointF(cx, cy + 1.7 * s)]))


def _olho(p: QPainter, cx: float, cy: float, lado: int, o: Olho, esc: float,
          sx: float, sy: float, ab: float, cor) -> None:
    ue = OLHO_ESC * esc                 # "unidade de olho" em u
    w, h = o.w * ue * sx, o.h * ue * sy
    cx += o.dx * ue
    cy += o.dy * ue
    tam = o.w / 3.0

    if o.forma == Forma.ARCO:           # ^
        x0, y0 = cx - w / 2, cy - 0.35 * h
        r = min(ue, w / 3)
        _cheio(p, cor)
        _ret(p, x0, y0, w, 0.75 * h, r)
        _cheio(p, COR_VISOR)
        _ret(p, x0 - 0.4, y0 + 0.325 * h, w + 0.8, 0.75 * h, r)
        return
    if o.forma in (Forma.CURVA, Forma.CONTENTE):    # ‿ (dormindo: apagado; contente: aceso)
        x0, y0 = cx - w / 2, cy - 0.4 * h
        r = min(ue, w / 3)
        _cheio(p, cor if o.forma == Forma.CONTENTE else _misturar(cor, COR_VISOR, 140 / 255))
        _ret(p, x0, y0, w, 0.75 * h, r)
        _cheio(p, COR_VISOR)
        _ret(p, x0 - 0.4, y0 - 0.325 * h, w + 0.8, 0.75 * h, r)
        return
    if o.forma == Forma.ESPIRAL:        # @ (tonto): os dois olhos giram para lados opostos
        rmax, voltas, n = 0.55 * w, 2.0, 48
        cam = QPainterPath(QPointF(cx, cy))
        for k in range(1, n + 1):
            f = k / n
            a = lado * f * voltas * 2 * math.pi
            cam.lineTo(QPointF(cx + math.cos(a) * rmax * f, cy + math.sin(a) * rmax * f * ab))
        _traco(p, cor, max(0.5, 0.6 * ue))
        p.drawPath(cam)
        return
    if o.forma == Forma.CORACAO:
        _cheio(p, cor)
        _coracao(p, cx, cy, ue * tam)
        return
    if o.forma == Forma.NENHUM:
        return
    if o.forma == Forma.CARREGANDO:     # rodinha: trilho apagado e arco de 270° começando no giro
        raio = 0.5 * min(w, h) - 0.35 * ue
        caixa = QRectF(cx - raio, cy - raio, 2 * raio, 2 * raio)
        largura = max(0.5, 0.7 * ue)
        _traco(p, _misturar(cor, COR_VISOR, RODINHA_TRILHO), largura)
        p.drawEllipse(caixa)
        _traco(p, cor, largura)
        inicio = -math.degrees(o.giro)              # Qt: graus anti-horário; o giro anda no horário
        p.drawArc(caixa, int(inicio * 16), int(270 * 16))
        return

    # pílula (ou redondo); piscar: a altura cai e a largura sobe ~14%
    hh = max(0.25, h * ab)
    ww = w * (1 + 0.14 * (1 - ab))
    x0, y0 = cx - ww / 2, cy - hh / 2
    _cheio(p, cor)
    canto = min(ww, hh) / 2 if o.forma == Forma.REDONDO else min(ue, ww / 2, hh / 2)
    _ret(p, x0, y0, ww, hh, canto)
    if o.brilho and ab > 0.6:
        b = 0.8 * ue
        _cheio(p, COR_BRILHO)
        p.drawRect(QRectF(x0 + 0.5 * ue, y0 + 0.5 * ue, b, b))
        if o.brilho >= 2:               # o segundo, menor, no canto oposto
            p.drawEllipse(QPointF(x0 + ww - 0.85 * ue, y0 + hh - 1.0 * ue), 0.32 * ue, 0.32 * ue)

    # pálpebras na cor do visor; lado de dentro do esquerdo é o direito
    ce = palp_cobre(o.palp_cima, o.inclina, lado > 0)
    cd = palp_cobre(o.palp_cima, o.inclina, lado < 0)
    xa, xb, yt = x0 - 0.3, x0 + ww + 0.3, y0 - 0.3
    alt = hh + 0.6
    _cheio(p, COR_VISOR)
    if ce > 0.01 or cd > 0.01:
        p.drawPolygon(QPolygonF([QPointF(xa, yt), QPointF(xb, yt),
                                 QPointF(xb, yt + cd * alt), QPointF(xa, yt + ce * alt)]))
    if o.palp_baixo > 0.01:
        yb = y0 + hh + 0.3
        p.drawRect(QRectF(xa, yb - o.palp_baixo * alt, xb - xa, o.palp_baixo * alt))


def _subida(f: float) -> float:
    """Aparece rápido, some devagar."""
    return f / 0.12 if f < 0.12 else 1 - (f - 0.12) / 0.88


def _zzz(p: QPainter, t: float, cor) -> None:
    for k in range(3):
        f = math.fmod(t / ZZZ_CICLO_S + k / 3.0, 1.0)
        s = 1.4 + 1.6 * f
        x = 20.5 + 1.5 * f + 0.6 * math.sin(f * 2 * math.pi)
        y = CAB_Y - 1.0 - 7.0 * f - s
        _traco(p, cor, max(0.35, s / 5), 0.75 * _subida(f))
        path = QPainterPath(QPointF(x, y))
        path.lineTo(x + s, y)
        path.lineTo(x, y + s)
        path.lineTo(x + s, y + s)
        p.drawPath(path)


def _coracoes(p: QPainter, t: float) -> None:
    for k in range(3):
        f = math.fmod(t / CORACAO_CICLO_S + k / 3.0, 1.0)
        s = 1.5 + 1.7 * f
        x = 19.5 + 2.0 * f + 0.8 * math.sin(f * 2 * math.pi)
        y = CAB_Y - 1.0 - 7.5 * f - s
        _cheio(p, COR_ROSA, 0.9 * _subida(f))
        _coracao(p, x + s / 2, y + s * 0.45, s * 0.28)


def _bolha(p: QPainter, tb: float, cor) -> None:
    cx, cy = 22.4, 19.6
    if tb < 1.6:
        r = 0.4 + 1.9 * tb / 1.6
        _traco(p, cor, 0.35, 0.7)
        p.drawEllipse(QPointF(cx, cy), r, r)
    else:
        r = 2.6
        _traco(p, cor, 0.35, 0.7)
        for i in range(6):
            a = i * 1.047
            p.drawLine(QPointF(cx + math.cos(a) * r * 0.7, cy + math.sin(a) * r * 0.7),
                       QPointF(cx + math.cos(a) * r, cy + math.sin(a) * r))


def _bolinhas(p: QPainter, t: float) -> None:
    pos = ((22.6, 7.0, 0.45), (23.9, 5.0, 0.65), (24.8, 2.5, 0.9))
    n = 1 + int(math.fmod(t, 1.5) / 0.5)
    _traco(p, COR_PENSA, 0.35)
    for x, y, r in pos[:n]:
        p.drawEllipse(QPointF(x, y), r, r)


def _notas(p: QPainter, ts: float) -> None:
    for k in range(2):
        f = math.fmod(ts / 1.2 + k * 0.5, 1.0)
        lado = 1 if k else -1
        x = 13 + lado * (7.5 + 1.5 * f)
        y = CAB_Y + 1 - 6.0 * f
        a = f / 0.15 if f < 0.15 else 1 - (f - 0.15) / 0.85
        _cheio(p, COR_NOTA, a)
        p.drawEllipse(QPointF(x, y), 0.55, 0.55)
        _traco(p, COR_NOTA, 0.3, a)
        hx = x + 0.5
        p.drawLine(QPointF(hx, y), QPointF(hx, y - 2.0))
        p.drawLine(QPointF(hx, y - 2.0), QPointF(hx + 1.0, y - 1.3))
