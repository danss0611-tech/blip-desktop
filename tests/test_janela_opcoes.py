from PySide6.QtWidgets import QApplication, QCheckBox, QComboBox

from blip_desktop import opcoes
from blip_desktop.config import Config
from blip_desktop.janela_opcoes import JanelaOpcoes

_app = QApplication.instance() or QApplication([])


def montar(cfg=None):
    mudancas = []
    cfg = cfg or Config()

    def ao_mudar(campo, valor):
        mudancas.append((campo, valor))
        opcoes.mudar(cfg, campo, valor)
    return JanelaOpcoes(cfg, ao_mudar), cfg, mudancas


def test_um_controle_por_opcao():
    j, _, _ = montar()
    assert set(j._campos) == {o.campo for o in opcoes.OPCOES}
    assert isinstance(j._campos["rede_ligada"], QCheckBox)
    assert isinstance(j._campos["tamanho"], QComboBox)


def test_mostra_o_que_esta_na_config_sem_disparar():
    j, _, mud = montar(Config(rede_ligada=True, tamanho="grande", reuniao=False))
    assert j._campos["rede_ligada"].isChecked()
    assert not j._campos["reuniao"].isChecked()
    assert j._campos["tamanho"].currentData() == "grande"
    assert mud == []


def test_mexer_avisa_o_app():
    j, cfg, mud = montar()
    j._campos["rede_ligada"].setChecked(True)
    j._campos["frequencia"].setCurrentIndex(j._campos["frequencia"].findData("muito"))
    assert mud == [("rede_ligada", True), ("frequencia", "muito")]
    assert cfg.rede_ligada and cfg.frequencia == "muito"


def test_reabrir_rele_a_config():
    j, cfg, _ = montar()
    cfg.silenciado = True                       # mudou pela bandeja
    j.abrir()
    assert j._campos["silenciado"].isChecked()
    j.close()
