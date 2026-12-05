from blip_desktop.colecao import Colecao


def test_ganhar_vira_pendente_uma_vez():
    c = Colecao([])
    assert c.ganhar("touca") and not c.ganhar("touca")
    assert c.proximo_pendente() == "touca"
    c.cena_feita("touca", 10)
    assert c.proximo_pendente() is None and c.cabeca == "touca" and c.dono == ""


def test_mesmo_dia_mantem_o_da_cabeca():
    c = Colecao(["touca", "coroa"], dono="touca", cabeca="coroa", cabeca_dia=10)
    assert c.chapeu_do_dia(10, None) == "coroa"
    assert c.chapeu_do_dia(11, None) == "touca"


def test_data_ganha_veste_a_data():
    c = Colecao(["touca", "gorro_natal"], dono="touca", cabeca="touca", cabeca_dia=9)
    assert c.troca_do_dia(10, "gorro_natal") == "gorro_natal"
    c.vestir("gorro_natal", 10)
    assert c.troca_do_dia(10, "gorro_natal") is None
    assert c.chapeu_do_dia(11, None) == "touca"


def test_data_nao_ganha_nao_veste():
    c = Colecao(["touca"], dono="touca")
    assert c.chapeu_do_dia(10, "gorro_natal") == "touca"


def test_dar_e_tirar():
    c = Colecao(["touca", "coroa"], dono="touca", cabeca="touca", cabeca_dia=1)
    assert c.dar("coroa", 2) == "touca"
    assert (c.dono, c.cabeca) == ("coroa", "coroa")
    c.tirar()
    assert (c.dono, c.cabeca) == ("", "")
    assert c.chapeu_do_dia(3, None) == ""


def test_desconhecido_nao_vai_para_a_cabeca():
    c = Colecao(["cartola"], dono="cartola")
    assert c.chapeu_do_dia(5, None) == ""
    assert "cartola" in c.chapeus


def test_construir_nao_marca_mudou_e_copia_listas():
    ent = ["touca"]
    pend = ["touca"]
    c = Colecao(ent, pendentes=pend)
    assert not c.mudou
    c.ganhar("coroa")
    assert ent == ["touca"] and pend == ["touca"] and c.mudou


def test_repetido_nao_muda():
    c = Colecao(["touca"])
    assert not c.ganhar("touca") and not c.mudou
    assert c.ganhos == {"touca"}


def test_mudancas_marcam_mudou():
    for acao in (lambda c: c.vestir("touca", 1), lambda c: c.dar("touca", 1),
                 lambda c: c.tirar(), lambda c: c.cena_feita("touca", 1)):
        c = Colecao(["touca"])
        acao(c)
        assert c.mudou


def test_dar_sem_cabeca_devolve_vazio():
    assert Colecao(["touca"]).dar("touca", 1) == ""
