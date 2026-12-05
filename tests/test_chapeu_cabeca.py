import dataclasses

from blip_desktop.animacao import Quadro
from blip_desktop.chapeu_cabeca import ChapeuCabeca


def rodar(c, s, ay=0.0, ax=0.0, dormindo=False):
    for _ in range(round(s * 60)):
        c.passo(1 / 60, ay, ax, dormindo)


def test_sem_chapeu_antenas_de_pe():
    c = ChapeuCabeca(); rodar(c, 1)
    assert c.campos()["chapeu"] == "" and abs(c.campos()["antenas"] - 1) < 0.05


def test_vestir_esconde_antenas_e_assenta():
    c = ChapeuCabeca(); c.vestir("touca"); rodar(c, 2)
    f = c.campos()
    assert f["chapeu"] == "touca" and f["antenas"] < 0.05 and abs(f["chapeu_dy"]) < 0.05


def test_pulo_atrasa_e_volta():
    c = ChapeuCabeca(); c.vestir("touca"); rodar(c, 2)
    rodar(c, 0.1, ay=-400.0)
    assert c.campos()["chapeu_dy"] != 0
    assert abs(c.campos()["chapeu_dy"]) <= 1.2
    rodar(c, 2)
    assert abs(c.campos()["chapeu_dy"]) < 0.05


def test_tirar_devolve_modelo_e_antenas_saltam():
    c = ChapeuCabeca(); c.vestir("coroa"); rodar(c, 2)
    assert c.tirar() == "coroa"
    assert c.lugar == "fora"
    rodar(c, 0.15)
    assert c.campos()["chapeu"] == "" and c.campos()["antenas"] > 0.5


def test_na_mao():
    c = ChapeuCabeca(); c.vestir("touca"); c.para_mao()
    assert c.campos()["chapeu_lugar"] == "mao"


def test_campos_batem_com_quadro():
    c = ChapeuCabeca(); c.vestir("touca")
    nomes = {f.name for f in dataclasses.fields(Quadro)}
    assert set(c.campos()) == {"chapeu", "chapeu_lugar", "chapeu_dy", "chapeu_ang", "antenas"}
    assert set(c.campos()) <= nomes


def test_dormindo_desliza_para_a_frente_dentro_do_limite():
    c = ChapeuCabeca(); c.vestir("touca"); rodar(c, 3, dormindo=True)
    assert 0 < abs(c.campos()["chapeu_ang"]) <= 0.35


def test_tirado_nao_volta_pela_mao_nem_pela_cabeca():
    c = ChapeuCabeca(); c.vestir("touca"); c.tirar()
    c.para_mao(); c.para_cabeca()
    assert c.lugar == "fora" and c.campos()["chapeu"] == ""


def test_vestir_sem_pop_ja_assentado():
    c = ChapeuCabeca(); c.vestir("touca", pop=False)
    f = c.campos()
    assert f["chapeu_dy"] == 0.0 and f["antenas"] == 0.0
