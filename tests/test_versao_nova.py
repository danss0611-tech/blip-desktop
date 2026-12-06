from blip_desktop.versao_nova import VersaoNova


def test_baixando_fica_pendente_ate_comecar():
    v = VersaoNova()
    v.definir("baixando", "2.0.0")
    assert v.pendente and v.atualizando and v.versao == "2.0.0"
    v.comecar()
    assert v.rodando and not v.pendente and v.atualizando


def test_nao_deu_para_comecar_volta_a_esperar():
    v = VersaoNova()
    v.definir("pronto")
    v.comecar()
    v.nao_comecou()
    assert v.pendente and not v.rodando


def test_interrompida_com_download_vivo_recomeca():
    v = VersaoNova()
    v.definir("baixando")
    v.comecar()
    v.preso = True
    v.fim_de_cena("cancelada")
    assert v.pendente and v.retomando and not v.preso and not v.rodando


def test_fim_normal_ou_ja_pediu_instalar_nao_recomeca():
    v = VersaoNova()
    v.definir("pronto")
    v.comecar()
    v.pedido_instalar = True
    v.fim_de_cena("cancelada")
    assert not v.pendente and not v.retomando
    v2 = VersaoNova()
    v2.definir("pronto")
    v2.comecar()
    v2.fim_de_cena("fim")
    assert not v2.pendente


def test_falhou_desarma_tudo():
    v = VersaoNova()
    v.definir("baixando")
    v.pedido_instalar = True
    v.definir("falhou")
    assert not v.atualizando and not v.pedido_instalar and v.fase == "falhou"


def test_fim_de_cena_sem_atualizacao_nao_mexe():
    v = VersaoNova()
    v.fim_de_cena("cancelada")
    assert not v.pendente and not v.retomando


def test_anuncio_sai_uma_vez():
    v = VersaoNova()
    v.anunciar("2.0.0", False)
    assert v.pegar_anuncio() == "atualizou" and v.pegar_anuncio() is None
    v.anunciar(None, True)
    assert v.pegar_anuncio() == "atualizacao_falhou"
    v.anunciar(None, False)
    assert v.pegar_anuncio() is None
