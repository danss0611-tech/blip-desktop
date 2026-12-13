"""O ritmo da pessoa no Comportamento: o reencontro e o almoço viram ocasião no momento em que
ela volta; o espreguiçar depois de muito foco só sai na pausa; a abertura depois de dias fora
troca a fala da entrada pela de reencontro; o apego só sai no vínculo apegado."""
import os
import random

import pytest

from blip_desktop.comportamento import Comportamento
from blip_desktop.diretor import Evento
from blip_desktop.falas import Banco, carregar_falas
from blip_desktop.memoria import Memoria

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
AREA = (0, 0, 1920, 1040)
DT = 1 / 30


@pytest.fixture(scope="module")
def falas():
    return carregar_falas(os.path.join(RAIZ, "falas_desktop.md"))


def ator(falas, seed=1, afeto=50):
    c = Comportamento(AREA, 64, Banco(falas, random.Random(seed)), random.Random(seed))
    c.memoria = Memoria({"afeto": afeto, "dias": 30})
    c.diretor.tick = lambda agora, ctx: None
    rodar(c, 12.0)
    c.locutor.calar()
    return c


def rodar(c, s, mouse=None):
    for _ in range(round(s / DT)):
        c.tick(DT, mouse)


def _avisar_uma_vez(c, aviso):
    passo = c.ritmo.passo
    feito = []

    def uma(*a):
        r = passo(*a)
        if not feito:
            feito.append(1)
            return r + [aviso]
        return r
    c.ritmo.passo = uma


@pytest.mark.parametrize("afeto, cara", [(10, "atento"), (50, "piscadela"), (90, "feliz")])
def test_reencontro_olha_com_a_cara_do_vinculo(falas, afeto, cara):
    c = ator(falas, afeto=afeto)
    caras = []
    c.expressao = lambda nome, ms=0: caras.append(nome) or True
    _avisar_uma_vez(c, "voltou_pausa")
    rodar(c, 1.0, (900.0, 500.0))
    assert c.ocasiao is not None and c.ocasiao.chave == "voltou_pausa"
    assert c.diretora.ativa == Evento.OCASIAO
    assert caras[:1] == [cara]
    x0 = c.mundo.x
    rodar(c, 3.0, (900.0, 500.0))
    assert c.mundo.x == x0                                   # sem sair do lugar


def test_reencontro_fala_so_as_vezes(falas):
    falou = 0
    for seed in range(12):
        c = ator(falas, seed=seed)
        c.folego._ultima = float("-inf")
        _avisar_uma_vez(c, "voltou_pausa")
        rodar(c, 4.0, (900.0, 500.0))
        falou += c.ultima_fala is not None and c.ultima_fala.gatilho == "reencontro"
    assert 0 < falou < 12


def test_almoco_comenta(falas):
    c = ator(falas)
    c.folego._ultima = float("-inf")
    _avisar_uma_vez(c, "voltou_almoco")
    rodar(c, 3.0, (900.0, 500.0))
    assert c.ultima_fala is not None and c.ultima_fala.gatilho == "voltou_almoco"


def test_espreguicar_junto_so_na_pausa(falas):
    c = ator(falas)
    antes = c.vinculo.afeto
    _avisar_uma_vez(c, "muito_foco")
    vistos = []
    for i in range(round(10 / DT)):                          # mexendo o mouse: em foco
        c.tick(DT, (900.0 + (i % 2) * 5, 500.0))
        vistos.append(c.diretora.ativa)
    assert Evento.OCASIAO not in vistos
    rodar(c, 20.0, (900.0, 500.0))                           # parou: pausa
    assert c.vinculo.afeto == antes + 1                      # pausa feita junto


def test_dias_fora_troca_a_fala_da_entrada(falas):
    c = Comportamento(AREA, 64, Banco(falas, random.Random(2)), random.Random(2))
    c.memoria = Memoria({"afeto": 50, "dias": 30})
    c.esperar_abertura()
    c.abrir("subir", 4)
    gatilhos = []
    for _ in range(round(15 / DT)):
        c.tick(DT, None)
        if c.ultima_fala is not None and (not gatilhos or gatilhos[-1] != c.ultima_fala.gatilho):
            gatilhos.append(c.ultima_fala.gatilho)
    assert gatilhos == ["reencontro_dias"]
    assert not c.reencontro_dias


def test_poucos_dias_fora_fala_a_da_entrada(falas):
    for seed in range(6):
        c = Comportamento(AREA, 64, Banco(falas, random.Random(seed)), random.Random(seed))
        c.esperar_abertura()
        c.abrir("subir", 1)
        rodar(c, 15.0)
        assert c.ultima_fala is None or c.ultima_fala.gatilho != "reencontro_dias"


def test_apego_so_no_apegado(falas):
    for afeto, pode in ((50, False), (90, True)):
        c = ator(falas, afeto=afeto, seed=3)
        vistos = {c.gatilho_espontaneo() for _ in range(300)}
        assert ("apego" in vistos) == pode
        assert "papo" in vistos
