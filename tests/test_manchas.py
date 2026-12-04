from blip_desktop.manchas import MANCHA_FADE_S, MANCHA_S, MANCHAS_MAX, Manchas


def test_no_maximo_tres_e_sai_a_mais_velha():
    m = Manchas()
    ids = [m.nova(i * 100, 500, 0, i).id for i in range(MANCHAS_MAX + 1)]
    assert [x.id for x in m.lista()] == ids[1:]


def test_alfa_parado_depois_fade_e_some():
    m = Manchas()
    m.nova(100, 500, 0, 1)
    m.passo(MANCHA_S - 0.1)
    assert m.lista()[0].alfa == 1.0 and m.repouso
    m.passo(0.1 + MANCHA_FADE_S / 2)
    assert 0 < m.lista()[0].alfa < 1 and not m.repouso
    m.passo(MANCHA_FADE_S)
    assert m.lista() == [] and m.repouso


def test_ids_nao_se_repetem():
    m = Manchas()
    a = m.nova(1, 1, 0, 1).id
    m.passo(MANCHA_S + MANCHA_FADE_S + 1)
    assert m.nova(1, 1, 0, 1).id != a
