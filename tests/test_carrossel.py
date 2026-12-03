from blip_desktop.carrossel import DESLIZA_S, Carrossel, longe_demais


def test_comeca_nos_tres_primeiros():
    assert Carrossel(7).indices() == [0, 1, 2]


def test_anda_um_e_da_a_volta():
    c = Carrossel(7)
    c.andar(-1)
    assert c.indices() == [6, 0, 1]
    for _ in range(7):
        c.andar(+1)
    assert c.indices() == [6, 0, 1]


def test_com_poucos_itens_nao_repete():
    assert Carrossel(2).indices() == [0, 1]


def test_deslize_termina():
    c = Carrossel(7)
    c.andar(1)
    assert c.animando and c.desliza != 0
    c.passo(DESLIZA_S + 0.05)
    assert not c.animando and c.desliza == 0


def test_longe_demais_escala_com_k():
    caixa = (100, 100, 200, 70)
    assert not longe_demais(caixa, 300 + 140, 135, 1.0)
    assert longe_demais(caixa, 300 + 160, 135, 1.0)
    assert not longe_demais(caixa, 300 + 160, 135, 1.375)
    assert not longe_demais(caixa, 150, 120, 1.0)          # dentro
