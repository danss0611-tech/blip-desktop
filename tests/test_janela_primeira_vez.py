from PySide6.QtWidgets import QApplication

from blip_desktop import opcoes
from blip_desktop.config import Config
from blip_desktop.janela_primeira_vez import JanelaPrimeiraVez

_app = QApplication.instance() or QApplication([])


def montar(cfg=None):
    cfg = cfg or Config()
    mud, fim = [], []

    def ao_mudar(c, v):
        mud.append((c, v))
        opcoes.mudar(cfg, c, v)
    return JanelaPrimeiraVez(cfg, ao_mudar, lambda: fim.append(1)), cfg, mud, fim


def test_padroes_rede_desmarcada_programa_marcado():
    j, _, _, _ = montar()
    assert j.programa.isChecked() and not j.rede.isChecked()


def test_pronto_aplica_e_termina_uma_vez():
    j, cfg, mud, fim = montar()
    j.rede.setChecked(True)
    j.programa.setChecked(False)
    j.terminar()
    j.terminar()
    assert fim == [1]
    assert ("rede_ligada", True) in mud and ("ler_programa", False) in mud
    assert cfg.rede_ligada and not cfg.ler_programa


def test_fechar_no_x_vale_o_que_esta_marcado():
    j, cfg, mud, fim = montar()
    j.show()
    j.close()
    assert fim == [1] and not cfg.rede_ligada
