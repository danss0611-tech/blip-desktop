"""Giro do Blip no próprio eixo (Python puro): o casco do corpo, pendurado por um ponto (a
antena ou a patinha) e o corpo solto que gira no ar, bate, rola e para deitado.

O mundo trabalha em px e guarda `x, y` como a linha dos pés *sem girar*; o corpo gira em
volta de `CENTRO` (u do quadro, o meio do corpo com as patinhas), que fica `DC_U` acima dessa
linha. Assim o canto do quadro na tela (o `_canto` do Comportamento) não muda com o giro: o
desenho só gira em volta do `CENTRO`. Ângulo em radianos, + no sentido horário da tela.

Quem usa precisa de um objeto com `cx`, `cy` (o centro em px), `vx`, `vy`, `ang` e `giro`
(o `Mundo`): as funções daqui mexem nesses campos.
"""
from __future__ import annotations

import math

from .rosto import (BASE_U, CAB_BASE, CAB_L, CAB_R, CAB_Y, CENTRO_X, MAO_R,
                    MAO_REPOUSO_DX, MAO_REPOUSO_Y, QUADRO_U)

CENTRO = (CENTRO_X, 16.0)          # u: o eixo do giro (meio do corpo, contando as patinhas)
DC_U = BASE_U - CENTRO[1]          # u: do centro até a linha dos pés, em pé
RAIO_GIRO_U = 7.0                  # u: raio de giração do corpo (inércia = raio²)

# corpo solto (rolando no chão)
QUIQUE = 0.28                      # o que sobra da velocidade de batida (quina no chão)
QUIQUE_MIN = 140.0                 # × k: abaixo disso não quica
ATRITO = 0.7                       # atrito de escorregar no chão
ROLA = 2.2                         # 1/s: freio do giro encostado (não rola para sempre)
ESCORREGA = 1.2                    # 1/s: freio do deslize encostado
FACE = math.pi / 2

# pendurado
AR = 0.9                           # 1/s: o balanço do pêndulo morre devagar
ARRASTA_CHAO = 0.85                # o que sobra do deslize por subpasso com o corpo no chão
ESTICA_MAX_U = 7.0                 # u: o ponto preso longe disso do corpo (chão no meio): escapa
VEL_MAX_U = 900.0                  # u/s: o centro pendurado não passa disso


def rodar(x: float, y: float, a: float) -> tuple[float, float]:
    """O vetor (x, y) girado de `a` (horário na tela, y para baixo)."""
    c, s = math.cos(a), math.sin(a)
    return x * c - y * s, x * s + y * c


def perto(a: float, ref: float) -> float:
    """O ângulo `a` mais a volta inteira que deixa ele mais perto de `ref` (sem salto)."""
    return a + 2 * math.pi * round((ref - a) / (2 * math.pi))


def normal(a: float) -> float:
    """Em (-pi, pi]."""
    r = math.remainder(a, 2 * math.pi)
    return math.pi if r <= -math.pi + 1e-12 else r


def _casco() -> tuple[tuple[float, float], ...]:
    """Pontos do contorno do corpo, em u a partir do CENTRO: a cabeça (retângulo de cantos
    redondos, 4 pontos por canto: cada face reta tem duas pontas para assentar) e a metade de
    baixo das patinhas. As antenas ficam de fora: elas dobram."""
    x0, x1 = CENTRO_X - CAB_L / 2, CENTRO_X + CAB_L / 2
    y0, y1, r = CAB_Y, CAB_BASE, CAB_R
    pts = []
    for cx, cy, a0 in ((x1 - r, y1 - r, 0), (x0 + r, y1 - r, 90), (x0 + r, y0 + r, 180), (x1 - r, y0 + r, 270)):
        for k in range(4):
            a = math.radians(a0 + 30 * k)
            pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    for s in (-1, 1):
        fx = CENTRO_X + s * MAO_REPOUSO_DX
        for g in (0, 45, 90, 135, 180):
            a = math.radians(g)
            pts.append((fx + MAO_R * math.cos(a), MAO_REPOUSO_Y + MAO_R * math.sin(a)))
    return tuple((x - CENTRO[0], y - CENTRO[1]) for x, y in pts)


CASCO = _casco()


def casco(ang: float, u: float) -> list[tuple[float, float]]:
    """O casco girado, em px a partir do centro."""
    c, s = math.cos(ang), math.sin(ang)
    return [((x * c - y * s) * u, (x * s + y * c) * u) for x, y in CASCO]


def fundo(ang: float, u: float) -> float:
    """px: do centro até o ponto mais baixo do corpo girado (em pé: DC_U × u)."""
    c, s = math.cos(ang), math.sin(ang)
    return max(x * s + y * c for x, y in CASCO) * u


def extremos(ang: float, u: float) -> tuple[float, float, float, float]:
    """px a partir do centro: (esquerda, cima, direita, baixo) do corpo girado."""
    pts = casco(ang, u)
    xs, ys = [p[0] for p in pts], [p[1] for p in pts]
    return min(xs), min(ys), max(xs), max(ys)


def largura(ang: float) -> float:
    """u: a largura do corpo deitado no ângulo (a sombra de contato)."""
    c, s = abs(math.cos(ang)), abs(math.sin(ang))
    return CAB_L * c + (BASE_U - CAB_Y) * s


def para_quadro(ux: float, uy: float, ang: float) -> tuple[float, float]:
    """Um ponto do quadro sem girar (u) para o quadro do corpo girado: desfaz o giro em volta
    do CENTRO. Com `ang` = 0, o mesmo ponto."""
    if not ang:
        return ux, uy
    x, y = rodar(ux - CENTRO[0], uy - CENTRO[1], -ang)
    return x + CENTRO[0], y + CENTRO[1]


def do_quadro(ux: float, uy: float, ang: float) -> tuple[float, float]:
    """O contrário de `para_quadro`: um ponto do corpo (u) no quadro sem girar."""
    if not ang:
        return ux, uy
    x, y = rodar(ux - CENTRO[0], uy - CENTRO[1], ang)
    return x + CENTRO[0], y + CENTRO[1]


def pega_em(ux: float, uy: float, ponto: str | None) -> tuple[str, int]:
    """Por onde a pessoa pegou, num clique em (ux, uy) (u do corpo): ("antena", lado),
    ("pe", lado) ou ("cabeca", 0). `ponto` é o de `brincadeiras.ponto_secreto` (a mesma conta
    do clique); o lado é o mais perto (-1 esquerda, 1 direita, na tela, em pé)."""
    lado = -1 if ux < CENTRO_X else 1
    if ponto == "antena":
        return "antena", lado
    if ponto == "patinha":
        return "pe", lado
    return "cabeca", 0


# ------------------------------------------------------------------ pendurado
class Pendulo:
    """Pendurado por um ponto do corpo (`presa`, u do quadro): o centro é uma massa num fio
    rígido até o ponto preso (o cursor), por Verlet. Pegou pela antena esquerda: o centro cai
    embaixo da ponta e ele pende para um lado; pela direita, para o outro; pela patinha, fica
    de cabeça para baixo. O chão e as bordas empurram o corpo (aí o ponto preso estica)."""

    def __init__(self, corpo, presa: tuple[float, float], u: float):
        self.u = u
        bx, by = presa[0] - CENTRO[0], presa[1] - CENTRO[1]
        self.b = (bx * u, by * u)                  # px, do centro ao ponto preso (no corpo)
        self.comp = math.hypot(*self.b)
        self._ab = math.atan2(-self.b[1], -self.b[0])
        self.ant = (corpo.cx, corpo.cy)
        self.esticado = 0.0                        # px: quanto o ponto preso ficou longe do corpo

    def ponto(self, corpo) -> tuple[float, float]:
        """Onde está o ponto preso do corpo, no mundo."""
        rx, ry = rodar(*self.b, corpo.ang)
        return corpo.cx + rx, corpo.cy + ry

    def passo(self, corpo, h: float, px: float, py: float, g: float, limites) -> None:
        """Um subpasso com o ponto preso em (px, py). `limites` = (x0, x1, topo, chão) da
        área, em px: o corpo girado fica dentro."""
        cx, cy = corpo.cx, corpo.cy
        f = max(0.0, 1.0 - AR * h)
        vx, vy = (cx - self.ant[0]) * f, (cy - self.ant[1]) * f
        teto = VEL_MAX_U * self.u * h                  # um puxão do mouse não vira hélice
        mod = math.hypot(vx, vy)
        if mod > teto:
            vx, vy = vx * teto / mod, vy * teto / mod
        self.ant = (cx, cy)
        cx, cy = cx + vx, cy + vy + g * h * h
        dx, dy = cx - px, cy - py
        d = math.hypot(dx, dy)
        if self.comp > 1e-6 and d > 1e-9:
            cx, cy = px + dx / d * self.comp, py + dy / d * self.comp
            corpo.ang = perto(math.atan2(dy, dx) - self._ab, corpo.ang)
        x0, x1, topo, chao = limites
        e, c, di, b = extremos(corpo.ang, self.u)
        ax, ay = self.ant
        if cy + b > chao:                          # o chão empurra: sem quique, arrastando
            cy = chao - b
            ay = cy
            ax = cx - (cx - ax) * ARRASTA_CHAO
        elif cy + c < topo:
            cy = topo - c
            ay = cy
        if cx + e < x0:
            cx = x0 - e
            ax = cx
        elif cx + di > x1:
            cx = x1 - di
            ax = cx
        self.ant = (ax, ay)
        corpo.cx, corpo.cy = cx, cy
        qx, qy = self.ponto(corpo)
        self.esticado = math.hypot(px - qx, py - qy)

    @property
    def escapou(self) -> bool:
        return self.esticado > ESTICA_MAX_U * self.u


# ------------------------------------------------------------------ corpo solto
def _impulso(corpo, rx: float, ry: float, nx: float, ny: float, inercia: float, quique: float,
             quique_min: float) -> float:
    """Batida do ponto (rx, ry) (px a partir do centro) numa superfície de normal (nx, ny):
    o impulso na direção da normal (com quique) e o atrito de lado. Devolve o impulso."""
    vpx, vpy = corpo.vx - corpo.giro * ry, corpo.vy + corpo.giro * rx
    vn = vpx * nx + vpy * ny
    if vn >= 0:
        return 0.0
    rn = rx * ny - ry * nx
    e = quique if -vn > quique_min else 0.0
    j = -(1 + e) * vn / (1 + rn * rn / inercia)
    corpo.vx += j * nx
    corpo.vy += j * ny
    corpo.giro += rn * j / inercia
    tx, ty = -ny, nx
    vpx, vpy = corpo.vx - corpo.giro * ry, corpo.vy + corpo.giro * rx
    vt = vpx * tx + vpy * ty
    rt = rx * ty - ry * tx
    jt = -vt / (1 + rt * rt / inercia)
    lim = ATRITO * j
    jt = max(-lim, min(lim, jt))
    corpo.vx += jt * tx
    corpo.vy += jt * ty
    corpo.giro += rt * jt / inercia
    return j


def passo_corpo(corpo, h: float, g: float, u: float, k: float, apoio, paredes) -> float:
    """Um subpasso do corpo solto: gravidade, voo, giro e batida no `apoio` (y, x0, x1: o chão
    ou o topo da janela) e nas `paredes` (x0, x1, topo da área). Devolve a força da batida no
    apoio neste subpasso (0 sem encostar)."""
    corpo.vy += g * h
    cx, cy = corpo.cx + corpo.vx * h, corpo.cy + corpo.vy * h
    corpo.ang += corpo.giro * h
    pts = casco(corpo.ang, u)
    inercia = (RAIO_GIRO_U * u) ** 2
    qmin = QUIQUE_MIN * k
    ay, ax0, ax1 = apoio
    embaixo = [(ox, oy) for ox, oy in pts if cy + oy > ay and ax0 <= cx + ox <= ax1]
    batida = 0.0
    if embaixo:
        cy -= max(cy + oy - ay for _ox, oy in embaixo)
        corpo.cx, corpo.cy = cx, cy
        for ox, oy in sorted(embaixo, key=lambda p: -p[1])[:2]:
            batida += _impulso(corpo, ox, oy, 0.0, -1.0, inercia, QUIQUE, qmin)
        batida = max(batida, 1e-6)                 # encostou (mesmo parado)
        corpo.giro *= math.exp(-ROLA * h)
        corpo.vx *= math.exp(-ESCORREGA * h)
    x0, x1, topo = paredes
    for lado, nx in ((x0, 1.0), (x1, -1.0)):
        fora = [(ox, oy) for ox, oy in pts if (cx + ox - lado) * nx < 0]
        if fora:
            cx += max((lado - cx - ox) * nx for ox, _oy in fora) * nx
            corpo.cx, corpo.cy = cx, cy
            ox, oy = min(fora, key=lambda p: (cx + p[0] - lado) * nx)
            _impulso(corpo, ox, oy, nx, 0.0, inercia, 0.5, qmin)
    acima = [(ox, oy) for ox, oy in pts if cy + oy < topo]
    if acima:
        cy += max(topo - cy - oy for _ox, oy in acima)
        corpo.cx, corpo.cy = cx, cy
        ox, oy = min(acima, key=lambda p: p[1])
        _impulso(corpo, ox, oy, 0.0, 1.0, inercia, 0.5, qmin)
    corpo.cx, corpo.cy = cx, cy
    return batida


def face(ang: float) -> float:
    """O ângulo da face mais perto (0, ±pi/2, pi), em (-pi, pi]."""
    return normal(round(ang / FACE) * FACE)


def levantando(ang0: float, f: float) -> float:
    """O ângulo na fração `f` (0..1) do levantar, saindo de `ang0` (já numa face) até em pé,
    com ease (começa e termina devagar)."""
    f = max(0.0, min(1.0, f))
    return ang0 * (1 - f * f * (3 - 2 * f))

