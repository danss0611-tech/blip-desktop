import inspect

from blip_desktop import sossego
from blip_desktop.sossego import Sossego


def test_desligado_por_padrao():
    s = Sossego()
    assert not s.ativo(0.0) and s.restante(0.0) == 0.0 and s.passo(0.0) is None


def test_liga_vence_em_uma_hora_e_avisa_uma_vez():
    s = Sossego()
    s.ligar(100.0)
    assert s.ativo(100.0) and s.ativo(3699.0)
    assert s.restante(1900.0) == 1800.0
    assert s.passo(3699.0) is None
    assert not s.ativo(3700.0)
    assert s.passo(3700.0) == "acabou"
    assert s.passo(3701.0) is None and s.passo(9999.0) is None


def test_duracao_e_desligar():
    s = Sossego()
    s.ligar(0.0, duracao_s=60.0)
    assert s.ativo(59.0) and not s.ativo(60.0)
    s.ligar(0.0)
    s.desligar()
    assert not s.ativo(1.0)
    assert s.passo(1.0) is None                 # desligado pela pessoa: sem aviso de fim


def test_logica_pura():
    assert "PySide6" not in inspect.getsource(sossego)
