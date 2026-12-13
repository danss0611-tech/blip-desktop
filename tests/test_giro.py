"""Giro no próprio eixo (giro.py): casco, pendurado por um ponto e o corpo solto que rola."""
import math

import pytest

from blip_desktop import giro
from blip_desktop.giro import CENTRO, Pendulo, fundo, passo_corpo
from blip_desktop.rosto import BASE_U, CAB_Y, MAO_REPOUSO_DX, MAO_REPOUSO_Y, Rosto, ponta_antena_u

U = 64 / 26
K = 1.0
G = 2600.0
H = 1 / 120


class Corpo:
    def __init__(self, cx=500.0, cy=500.0, ang=0.0):
        self.cx, self.cy, self.ang = cx, cy, ang
        self.vx = self.vy = self.giro = 0.0


def test_casco_em_pe_de_lado_e_de_cabeca_para_baixo():
    assert fundo(0.0, U) == pytest.approx((BASE_U - CENTRO[1]) * U)       # as patinhas
    assert fundo(math.pi / 2, U) == pytest.approx(11.0 * U)                # meia cabeça
    assert fundo(math.pi, U) == pytest.approx((CENTRO[1] - CAB_Y) * U)     # o topo da cabeça


def test_para_quadro_e_do_quadro_desfazem():
    for a in (0.0, 0.4, -2.0, math.pi):
        x, y = giro.para_quadro(*giro.do_quadro(5.0, 7.0, a), a)
        assert (x, y) == pytest.approx((5.0, 7.0))
    assert giro.para_quadro(*CENTRO, 1.3) == pytest.approx(CENTRO)       # o centro não sai do lugar


def _pendurar(presa, segundos=6.0):
    c = Corpo()
    p = Pendulo(c, presa, U)
    px, py = p.ponto(c)
    for _ in range(round(segundos / H)):
        p.passo(c, H, px, py, G, (-1e6, 1e6, -1e6, 1e6))
    return c, p, (px, py)


@pytest.mark.parametrize("lado", [-1, 1])
def test_pela_antena_pende_para_o_lado_dela(lado):
    """Pela antena esquerda o centro cai embaixo da ponta: a cabeça gira para a direita da
    tela (horário, ângulo +) até o centro ficar embaixo; pela direita, o contrário."""
    presa = ponta_antena_u(Rosto(), 0.0, lado)
    c, _p, (px, py) = _pendurar(presa)
    assert c.cx == pytest.approx(px, abs=1.0) and c.cy > py              # parou embaixo do ponto
    assert -lado * c.ang > 0.3 and abs(c.ang) < 1.2                       # pendeu, sem virar


def test_pela_patinha_fica_de_cabeca_para_baixo():
    presa = (13.0 - MAO_REPOUSO_DX, MAO_REPOUSO_Y)
    c, _p, (px, py) = _pendurar(presa)
    assert c.cy > py and abs(giro.normal(c.ang)) > 2.3                   # quase de ponta-cabeça


def test_pendulo_balanca_quando_o_ponto_anda_e_para_sozinho():
    c = Corpo()
    p = Pendulo(c, ponta_antena_u(Rosto(), 0.0, -1), U)
    px, py = p.ponto(c)
    angs = []
    for i in range(round(8 / H)):
        x = px + (300.0 if i * H > 0.5 else 0.0) * min(1.0, max(0.0, (i * H - 0.5) / 0.1))
        p.passo(c, H, x, py, G, (-1e6, 1e6, -1e6, 1e6))
        angs.append(c.ang)
    meio = angs[round(0.7 / H):round(2.0 / H)]
    assert max(meio) - min(meio) > 0.3                                    # o puxão faz balançar
    assert max(angs[-60:]) - min(angs[-60:]) < 0.05                       # e o balanço morre


def test_pendulo_no_chao_estica_e_escapa():
    """O ponto preso foi para baixo do chão: o corpo fica no chão e o ponto estica até escapar."""
    c = Corpo(cy=900.0)
    p = Pendulo(c, ponta_antena_u(Rosto(), 0.0, 1), U)
    chao = 1000.0
    px, py = p.ponto(c)
    for i in range(round(2 / H)):
        p.passo(c, H, px, py + 200.0 * min(1.0, i * H), G, (-1e6, 1e6, -1e6, chao))
        assert c.cy + fundo(c.ang, U) <= chao + 1e-6
    assert p.escapou


def _soltar(ang, giro_, vx=0.0, segundos=4.0, altura=400.0):
    c = Corpo(cx=900.0, cy=1000.0 - fundo(ang, U) - altura, ang=ang)
    c.vx, c.giro = vx, giro_
    for _ in range(round(segundos / H)):
        passo_corpo(c, H, G, U, K, (1000.0, -1e6, 1e6), (0.0, 1920.0, 0.0))
    return c


def test_solto_torto_cai_e_para_numa_face():
    for ang, w in ((1.0, 0.0), (0.3, 9.0), (-2.5, -4.0), (math.pi, 0.0)):
        c = _soltar(ang, w)
        f = giro.face(c.ang)
        assert abs(giro.normal(c.ang - f)) < 0.12, (ang, w, c.ang)
        assert c.cy + fundo(c.ang, U) == pytest.approx(1000.0, abs=1.5)
        assert abs(c.giro) < 0.3 and math.hypot(c.vx, c.vy) < 15


def test_pouco_torto_volta_para_os_pes():
    """Posto inclinado menos que a quina aguenta: balança e assenta em pé."""
    c = _soltar(0.35, 0.0, altura=2.0)
    assert giro.face(c.ang) == 0.0


def test_muito_torto_tomba_de_lado():
    c = _soltar(1.3, 0.0, altura=2.0)          # além da quina (~67°)
    assert giro.face(c.ang) == pytest.approx(math.pi / 2)


def test_parede_segura_o_corpo():
    c = Corpo(cx=1880.0, cy=600.0, ang=0.8)
    c.vx = 900.0
    for _ in range(round(3 / H)):
        passo_corpo(c, H, G, U, K, (1000.0, -1e6, 1e6), (0.0, 1920.0, 0.0))
        e, _c, d, _b = giro.extremos(c.ang, U)
        assert c.cx + d <= 1920.0 + 1e-6 and c.cx + e >= -1e-6


def test_levantando_vai_da_face_ate_em_pe():
    assert giro.levantando(math.pi / 2, 0.0) == pytest.approx(math.pi / 2)
    assert giro.levantando(math.pi / 2, 1.0) == 0.0
    assert 0 < giro.levantando(math.pi, 0.5) < math.pi
