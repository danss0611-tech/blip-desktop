from blip_desktop.ponte import Ponte, PonteNula


def test_ponte_nula_aceita_enviar_e_ao_receber():
    p: Ponte = PonteNula()
    recebidos = []
    p.ao_receber(lambda tipo, dados: recebidos.append((tipo, dados)))
    p.enviar("oi", {"a": 1})
    assert recebidos == []
