import random

from blip_desktop.caixa import ABRIR_S, MEXER_S, Caixa
from test_comportamento import DT, LONGE, criar, rodar

AREA_CHAO, TOPO, LADO = 1000.0, 0.0, 64.0


def nova():
    return Caixa(500, AREA_CHAO, TOPO - 10, LADO, random.Random(1))


def andar(cx, segundos):
    abriu = False
    for _ in range(round(segundos / DT)):
        abriu = cx.passo(DT) or abriu
    return abriu


def test_cai_e_assenta_no_chao():
    cx = nova()
    andar(cx, 1.5)
    assert cx.assentada and cx.y == AREA_CHAO and not cx.aberta


def test_mexe_depois_de_2s_e_abre_sozinha_aos_7s():
    cx = nova()
    andar(cx, MEXER_S - 0.1)
    assert cx.angulo() == 0.0
    mexeu = False
    for _ in range(round(1.0 / DT)):
        cx.passo(DT)
        mexeu = mexeu or cx.angulo() != 0.0
    assert mexeu and not cx.aberta
    assert andar(cx, ABRIR_S - cx.t + 0.1)
    assert cx.aberta and cx.flocos


def test_clique_abre_antes_e_isopor_cai_no_chao_e_some():
    cx = nova()
    cx.abrir()                       # clicou ainda caindo: abre ao assentar
    assert andar(cx, 1.5) and cx.t < MEXER_S
    andar(cx, 3)
    assert all(f.no_chao for f in cx.flocos)
    andar(cx, 3)
    assert cx.acabou


def test_comportamento_caixa_solta_o_blip_e_ele_fala():
    c = criar()
    c.abrir_caixa()
    s = rodar(c, 3)
    assert s.escondido and s.caixa is not None
    x, y = c.caixa.x, c.caixa.y - 5
    assert c.clicar_caixa(x, y)
    s = rodar(c, 1.5)
    assert not s.escondido
    assert c.ultima_fala is not None and c.ultima_fala.gatilho in ("caixa", "abrir")
    rodar(c, 6)
    assert c.caixa is None and c.mundo.estado == "chao"
