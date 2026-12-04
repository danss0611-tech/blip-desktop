from blip_desktop.linhas import Linha, curva, perto


def test_linha_perto_acha_o_traco_e_ignora_longe():
    l = Linha(1, 100, 500, 300, 200, 1.0, "blip")
    cx, cy = curva(l)
    meio = (0.25 * 100 + 0.5 * cx + 0.25 * 300, 0.25 * 500 + 0.5 * cy + 0.25 * 200)
    assert perto(l, *meio, 6) and not perto(l, 400, 500, 6)


def test_linha_pende_para_baixo():
    l = Linha(1, 100, 500, 300, 200, 1.0, "cursor")
    cx, cy = curva(l)
    assert cy > (500 + 200) / 2


def test_linha_de_pontas_iguais_nao_quebra():
    l = Linha(1, 100, 100, 100, 100, 1.0, "fade")
    assert perto(l, 100, 100, 1) and curva(l) == (100.0, 100.0)
