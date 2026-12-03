import os
import random

import pytest

from blip_desktop.animacao import Gesto
from blip_desktop.cenas import CENAS
from blip_desktop.comportamento import Comportamento
from blip_desktop.diretor import Evento
from blip_desktop.falas import Banco, carregar_banco_aparelho, carregar_banco_desktop
from blip_desktop.rosto import Humor

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DT = 1 / 60


@pytest.fixture(scope="module")
def falas():
    return (carregar_banco_aparelho(os.path.join(RAIZ, "blip_banco_de_falas.md"))
            + carregar_banco_desktop(os.path.join(RAIZ, "falas_desktop.md")))


def ator(falas, quieto=True, seed=1):
    c = Comportamento((0, 0, 1920, 1040), 64, Banco(falas, random.Random(seed)), random.Random(seed))
    if quieto:
        c.diretor.tick = lambda agora, ctx: None          # só a cena do teste
    for _ in range(round(10 / DT)):                       # abertura e o oi somem
        c.tick(DT, None)
    return c


def rodar(c, s, mouse=None):
    for _ in range(round(s / DT)):
        c.tick(DT, mouse)


def tocar(c):
    x, y, w, h = c.cabeca()
    c.apertar(x + w / 2, y + h / 2)
    c.tick(DT, None)
    c.soltar_botao(x + w / 2, y + h / 2)


@pytest.mark.parametrize("ev", sorted(CENAS, key=lambda e: e.name), ids=lambda e: e.name)
def test_cada_cena_termina(falas, ev):
    c = ator(falas)
    assert c.livre and c.encenar(ev)
    for _ in range(round(15 / DT)):
        c.tick(DT, None)
        if c.diretora.ativa is None:
            break
    assert c.diretora.ativa is None
    rodar(c, 2.5)
    assert c.livre
    assert c.animador.gesto_ativo == Gesto.NENHUM
    assert c.animador.humor_alvo == Humor.NORMAL


def test_cenas_sem_aderecos_registradas():
    for ev in (Evento.OLHAR_EM_VOLTA, Evento.PISCADELA, Evento.ANTENA_TREME, Evento.BOCEJO,
               Evento.ESPREGUICAR, Evento.COCAR, Evento.TIQUE, Evento.PASSEAR, Evento.ACENAR,
               Evento.DANCAR, Evento.ASSOBIAR, Evento.CANTAROLAR, Evento.TRAMAR, Evento.GLITCH,
               Evento.FALSO_ERRO, Evento.HAL, Evento.PENSAMENTO):
        assert ev in CENAS, ev


def test_flagra_na_travessura(falas):
    c = ator(falas)
    assert c.encenar(Evento.TRAMAR)
    rodar(c, 1.0)
    tocar(c)
    vistos = set()
    for _ in range(round(0.6 / DT)):
        c.tick(DT, None)
        vistos.add(c.animador.humor_alvo)
    assert Humor.PEGO in vistos
    assert c.ultima_fala.gatilho == "flagra"
    assert c.diretora.ativa is None


def test_clique_no_meio_de_cena_comum_cancela_e_cutuca(falas):
    c = ator(falas)
    assert c.encenar(Evento.DANCAR)
    rodar(c, 0.5)
    tocar(c)
    c.tick(DT, None)
    assert c.diretora.ativa is None
    assert c.ultima_fala.gatilho == "papo"
    assert c.animador.gesto_ativo != Gesto.DANCAR


def test_passear_anda_e_para(falas):
    c = ator(falas)
    x0 = c.mundo.x
    assert c.encenar(Evento.PASSEAR)
    rodar(c, 12)
    assert c.diretora.ativa is None
    assert abs(c.mundo.x - x0) >= 1.4 * 64 and c.mundo.chegou


def test_diretor_liga_cenas_sozinho(falas):
    c = ator(falas, quieto=False)
    vistas = set()
    for _ in range(round(240 / DT)):
        c.tick(DT, None)
        if c.diretora.ativa is not None:
            vistas.add(c.diretora.ativa)
    assert len(vistas) >= 3
