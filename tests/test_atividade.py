from blip_desktop.atividade import Atividade


def test_sem_leitura_nao_atrapalha():
    a = Atividade()
    a.passo(100)
    assert a.ocioso == float("inf") and not a.consumir_entrada()


def test_ocioso_cresce_entre_leituras():
    a = Atividade()
    a.definir_ocioso(3.0)
    a.passo(0.5)
    assert a.ocioso == 3.5


def test_digitou_conta_como_entrada_nova_uma_vez():
    a = Atividade()
    a.definir_ocioso(200.0)
    a.passo(1.0)
    a.definir_ocioso(0.2)                       # tecla agora
    assert a.consumir_entrada()
    assert not a.consumir_entrada()


def test_leitura_que_so_avanca_nao_e_entrada():
    a = Atividade()
    a.definir_ocioso(10.0)
    a.passo(1.0)
    a.definir_ocioso(11.0)
    assert not a.consumir_entrada()


def test_none_e_ignorado():
    a = Atividade()
    a.definir_ocioso(5.0)
    a.definir_ocioso(None)
    assert a.ocioso == 5.0
