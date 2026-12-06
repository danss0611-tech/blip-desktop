from blip_desktop.arara import (CABIDE, CATEGORIAS, Arara, agrupar, categoria_de, rolagem_max)

DT = 1 / 60


def test_chapeu_e_da_categoria_chapeu_e_adereco_nao_e_acessorio():
    assert categoria_de("chapeu:touca") == "chapeu"
    assert categoria_de("bola") is None
    assert categoria_de(CABIDE) is None


def test_categorias_prontas_para_fones_e_fantasias():
    ids = [c for c, _ in CATEGORIAS]
    assert ids[0] == "chapeu" and "fone" in ids and "fantasia" in ids
    assert categoria_de("fone:aro") == "fone"
    assert categoria_de("fantasia:pirata") == "fantasia"


def test_agrupar_poe_titulo_por_categoria_na_ordem_do_catalogo():
    itens = [("fantasia:pirata", "Pirata"), ("chapeu:coroa", "Coroa"), ("chapeu:touca", "Touca"),
             ("bola", "Bola")]
    linhas = agrupar(itens)
    assert [(l.tipo, l.nome) for l in linhas] == [
        ("titulo", "chapeu"), ("item", "chapeu:coroa"), ("item", "chapeu:touca"),
        ("titulo", "fantasia"), ("item", "fantasia:pirata")]
    assert linhas[0].rotulo == "Chapéus"


def test_abrir_estica_passa_um_pouco_e_assenta():
    a = Arara()
    a.abrir(5)
    assert a.visivel and a.aberta
    maior = 0.0
    for _ in range(round(1.5 / DT)):
        a.passo(DT)
        maior = max(maior, a.abertura)
    assert maior > 1.02                       # passa do ponto (não é duro)
    assert abs(a.abertura - 1.0) < 0.02 and not a.animando


def test_itens_entram_em_cascata():
    a = Arara()
    a.abrir(4)
    for _ in range(6):
        a.passo(DT)
    assert a.item(0) > a.item(3)
    for _ in range(round(1.5 / DT)):
        a.passo(DT)
    assert all(abs(a.item(i) - 1.0) < 0.03 for i in range(4))


def test_fechar_recolhe_e_some():
    a = Arara()
    a.abrir(3)
    for _ in range(60):
        a.passo(DT)
    a.fechar()
    assert not a.aberta and a.visivel
    for _ in range(round(1.0 / DT)):
        a.passo(DT)
    assert not a.visivel and a.abertura == 0.0


def test_alternar():
    a = Arara()
    a.alternar(2)
    assert a.aberta
    a.alternar(2)
    assert not a.aberta


def test_rolagem_suave_e_limitada():
    a = Arara()
    a.abrir(8)
    a.rolar(+1, passo_px=40, maximo=100)
    assert a.rolagem_alvo == 40 and a.rolagem < 40         # ainda deslizando
    for _ in range(60):
        a.passo(DT)
    assert abs(a.rolagem - 40) < 0.5
    for _ in range(5):
        a.rolar(+1, passo_px=40, maximo=100)
    assert a.rolagem_alvo == 100
    a.rolar(-1, passo_px=400, maximo=100)
    assert a.rolagem_alvo == 0


def test_rolagem_max():
    assert rolagem_max(100, 200) == 0
    assert rolagem_max(300, 200) == 100
