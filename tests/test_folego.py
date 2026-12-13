import pytest

from blip_desktop.folego import FOLGA_S, Folego, sozinho

pytestmark = pytest.mark.folego


def test_fala_provocada_sai_sempre_e_a_sozinha_espera_a_folga():
    f = Folego()
    assert f.pode("pensamento", 0.0)                   # nunca falou: pode
    f.falou(10.0)
    assert f.pode("papo", 11.0) and f.pode("arrastado", 11.0)   # a pessoa mexeu nele
    assert not f.pode("pensamento", 11.0)
    assert not f.pode("app_navegador", 11.0) and not f.pode("rotina_manha", 11.0)
    assert f.pode("pensamento", 10.0 + FOLGA_S["normal"])


def test_frequencia_muda_a_folga():
    f = Folego("pouco")
    f.falou(0.0)
    assert not f.pode("cafe", FOLGA_S["normal"])
    f.frequencia = "muito"
    assert f.pode("cafe", FOLGA_S["muito"])


def test_quem_e_sozinho():
    assert sozinho("sonho") and sozinho("rede_papo") and sozinho("pista_coroa")
    assert not sozinho("carinho") and not sozinho("inv_bola") and not sozinho("pergunta_nome")
    assert not sozinho("atualizacao_achou") and not sozinho("chapeu_novo_touca")


def test_no_blip_o_pensamento_logo_depois_de_uma_fala_nao_sai():
    from test_comportamento import novo, rodar
    c = novo()
    assert c.dizer("papo")
    rodar(c, 8)
    assert not c.dizer("pensamento")
    assert c.dizer("carinho") or not c.banco.tem("carinho")


def test_opcao_de_frequencia_chega_no_folego():
    from test_comportamento import criar
    c = criar()
    c.definir_frequencia("pouco")
    assert c.folego.frequencia == "pouco"
