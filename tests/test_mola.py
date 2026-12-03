import math

from blip_desktop.mola import Mola, mola_parada, mola_passo


def test_mola_chega_no_alvo():
    m = Mola()
    for _ in range(120):
        mola_passo(m, 1.0, 1 / 60, 5.0, 0.55)
    assert mola_parada(m, 1.0)


def test_mola_passa_do_ponto_quando_amort_menor_que_1():
    m = Mola()
    maximo = 0.0
    for _ in range(120):
        mola_passo(m, 1.0, 1 / 60, 5.0, 0.55)
        maximo = max(maximo, m.x)
    assert maximo > 1.0


def test_mola_criticamente_amortecida_nao_passa():
    m = Mola()
    maximo = 0.0
    for _ in range(240):
        mola_passo(m, 1.0, 1 / 60, 3.0, 1.0)
        maximo = max(maximo, m.x)
    assert maximo <= 1.001


def test_dt_grande_estavel():
    m = Mola()
    mola_passo(m, 1.0, 5.0, 5.0, 0.55)
    assert not math.isnan(m.x) and abs(m.x) <= 2


def test_dt_zero_nao_mexe():
    m = Mola(0.3, 0.2)
    mola_passo(m, 1.0, 0.0, 5.0, 0.55)
    assert (m.x, m.v) == (0.3, 0.2)
