"""O giro no próprio eixo pelo Comportamento: por onde a pessoa pega (antena, patinha, cabeça),
o clique e a mão no corpo girado, o chapéu que cai virado, a cara de tonto caído e o levantar."""
import math
import random

import pytest

from blip_desktop import giro
from blip_desktop.comportamento import Comportamento
from blip_desktop.falas import Banco, Fala
from blip_desktop.rosto import CENTRO_X, MAO_REPOUSO_DX, MAO_REPOUSO_Y, Humor, ponta_antena_u

AREA = (0, 0, 1920, 1040)
DT = 1 / 60
LONGE = (100.0, 100.0)
GATILHOS = ("arrastado pendurado_antena pendurado_pe tombou jogado pousou_longe tonto "
            "chapeu_caiu papo abrir").split()


def criar(semente=1):
    falas = [Fala(f"{g.upper()}-{i}", g, "COMUM", g) for g in GATILHOS for i in range(1, 3)]
    c = Comportamento(AREA, 64, Banco(falas, random.Random(2)), random.Random(semente))
    c.diretor.tick = lambda agora, ctx: None
    for _ in range(round(12 / DT)):
        c.tick(DT, LONGE)
    c.locutor.calar()
    return c


def tela(c, ux, uy):
    """Um ponto do corpo (u) na tela, com o giro e a respiração de agora."""
    u = c.lado / 26
    qx, qy = c._canto()
    bob = c._quadro.bob
    x, y = giro.do_quadro(ux, uy + bob, c.mundo.ang)
    return qx + x * u, qy + y * u


def ponta(c, lado):
    q = c._quadro
    return ponta_antena_u(q.rosto, q.balanco[0] if lado < 0 else q.balanco[1], lado, q.antenas)


def pegar_e_levantar(c, ux, uy, segundos=2.0, sobe=300.0):
    x, y = tela(c, ux, uy)
    c.apertar(x, y)
    c.tick(DT, (x, y))
    n = round(segundos / DT)
    for i in range(1, n + 1):
        gy = y - sobe * min(1.0, i * DT / 0.5)
        c.mover(x, gy)
        c.tick(DT, (x, gy))
    return x, y - sobe


@pytest.mark.parametrize("lado", [-1, 1])
def test_pela_antena_pende_e_a_antena_vai_na_mao(lado):
    c = criar()
    x, y = pegar_e_levantar(c, *ponta(c, lado))
    m, q = c.mundo, c._quadro
    assert m.pendurado and c.pegada.tipo == "antena"
    assert -lado * m.ang > 0.3
    assert q.presa is not None and q.presa[:2] == ("antena", lado)
    px, py = tela(c, q.presa[2], q.presa[3])
    assert math.hypot(px - x, py - y) < 2.0                       # a ponta está no cursor
    assert c.animador.humor_alvo == Humor.PEGO


def test_pela_patinha_vira_e_o_chapeu_cai():
    c = criar()
    c.vestir_chapeu("bone_cutuque", pop=False)
    for _ in range(10):
        c.tick(DT, LONGE)
    pegar_e_levantar(c, CENTRO_X + MAO_REPOUSO_DX, MAO_REPOUSO_Y)
    assert c.pegada.tipo == "pe" and abs(giro.normal(c.mundo.ang)) > 2.3
    assert c.chapeu.lugar != "cabeca"
    assert c._quadro.presa[0] == "pe"


def test_pela_cabeca_segue_em_pe():
    c = criar()
    x, y = tela(c, CENTRO_X, 14.0)
    c.apertar(x, y)
    for i in range(60):
        c.mover(x + (i % 10) * 4, y - 3 * i)
        c.tick(DT, (x, y))
    assert c.pegada.tipo == "cabeca" and not c.mundo.pendurado and abs(c.mundo.ang) < 0.3


def test_clique_e_mao_seguem_o_corpo_girado():
    c = criar()
    c.mundo.tombar(0.0, -260.0, 7.0)
    for _ in range(round(3 / DT)):
        c.tick(DT, LONGE)
        if c.mundo.deitado:
            break
    assert c.mundo.deitado and abs(c.mundo.ang) > 1.0
    assert c.acerta(*tela(c, CENTRO_X, 15.0))                      # o meio da cabeça deitada
    x, y, w, h = c.cabeca()
    u = c.lado / 26
    assert not c._na_cabeca(x + 0.5 * u, y + h / 2)               # cabeça em pé, corpo deitado: não
    assert c.ponto_u(*tela(c, 4.0, 20.0)) == pytest.approx((4.0, 20.0), abs=1e-6)
    mx, my = c.ponto_da_mao("dir")
    qd = c._quadro.maos[1]
    assert (mx, my) == pytest.approx(tela(c, *qd), abs=1e-6)


def test_jogado_girando_tomba_fica_tonto_e_levanta():
    c = criar(3)
    ditos = []
    falar = c._falar
    c._falar = lambda f: (ditos.append(f.gatilho), falar(f))
    x, y = pegar_e_levantar(c, *ponta(c, -1), segundos=1.0)
    for i in range(30):                                            # balança e solta no embalo
        gx = x + 260 * math.sin(i * 0.3)
        c.mover(gx, y)
        c.tick(DT, (gx, y))
    c.soltar_botao(gx, y)
    humores, estados = [], []
    for _ in range(round(8 / DT)):
        c.tick(DT, LONGE)
        humores.append(c.animador.humor_alvo)
        estados.append(c.mundo.estado)
        if c.livre:
            break
    assert "tombado" in estados and c.mundo.estado == "chao" and c.mundo.ang == 0.0
    i = estados.index("tombado")
    assert Humor.ERRO in humores[i:i + 30]
    assert "jogado" not in ditos and "pousou_longe" not in ditos


def test_clique_deitado_ajuda_a_levantar():
    c = criar()
    c.mundo.tombar(0.0, -260.0, 7.0)
    for _ in range(round(3 / DT)):
        c.tick(DT, LONGE)
        if c.mundo.deitado:
            break
    c.mundo.levantar_em(30.0)
    x, y = tela(c, CENTRO_X, 15.0)
    c.apertar(x, y)
    c.tick(DT, (x, y))
    c.soltar_botao(x, y)
    for _ in range(round(1.0 / DT)):
        c.tick(DT, LONGE)
    assert c.mundo.estado == "chao" and c.mundo.ang == 0.0


def test_fala_pendurado_pe_so_depois_de_virar():
    for semente in range(1, 12):
        c = criar(semente)
        ditos = []
        falar = c._falar
        c._falar = lambda f, c=c, ditos=ditos: (ditos.append((f.gatilho, giro.normal(c.mundo.ang))), falar(f))
        pegar_e_levantar(c, CENTRO_X - MAO_REPOUSO_DX, MAO_REPOUSO_Y)
        for g, ang in ditos:
            if g == "pendurado_pe":
                assert abs(ang) >= 2.3
