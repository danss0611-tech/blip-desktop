"""Falso erro, glitch e HAL saíram (diagnóstico Steam): no PC do trabalho um Blip fingindo
pane vira chamado para a TI, e o HAL é personagem de terceiros."""
import os

from blip_desktop.cenas import CENAS
from blip_desktop.diretor import CATALOGO, Evento
from blip_desktop.falas import carregar_falas
from blip_desktop.reacoes import _TABELA as REACOES
from blip_desktop.rosto import Humor

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FORA = ("GLITCH", "FALSO_ERRO", "HAL")


def test_eventos_fora_do_diretor_e_das_cenas():
    nomes = {e.name for e in Evento}
    assert not nomes & set(FORA)
    assert not {e.ev.name for e in CATALOGO} & set(FORA)
    assert not {e.name for e in CENAS} & set(FORA)


def test_cara_do_hal_fora():
    assert "HAL" not in {h.name for h in Humor}
    assert "hal" not in REACOES


def test_falas_sem_os_tres():
    falas = carregar_falas(os.path.join(RAIZ, "falas_desktop.md"))
    gatilhos = {f.gatilho for f in falas}
    assert not gatilhos & {"hal", "falso_erro", "glitch"}
    assert not any("[hal" in f.texto.lower() for f in falas)
