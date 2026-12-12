"""Mesmo evento, mesmo rng: as cenas BOLA e LIVRO com a tela vazia (o adereço do bolso) não
ganham nenhuma chamada nova ao rng. Os números foram gravados antes de a bola e o livro da
pessoa entrarem nas cenas (plano objetos-e-vida, Task 0); se mudarem, o caminho de sempre mudou."""
import os

import pytest

from blip_desktop.comportamento import Comportamento
from blip_desktop.diretor import Evento
from blip_desktop.falas import Banco, carregar_falas
from conftest import RandomEspiao

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DT = 1 / 60
# chamadas ao rng em 60 s a partir do começo da cena (tela vazia), por semente
GRAVADO = {(Evento.BOLA, 5): 158, (Evento.BOLA, 6): 171, (Evento.BOLA, 7): 173,
           (Evento.LIVRO, 5): 140, (Evento.LIVRO, 6): 167, (Evento.LIVRO, 7): 148}


@pytest.fixture(scope="module")
def falas():
    return carregar_falas(os.path.join(RAIZ, "falas_desktop.md"))


def chamadas_da_cena(falas, ev, semente):
    rng = RandomEspiao(semente)
    c = Comportamento((0, 0, 1920, 1040), 64, Banco(falas, RandomEspiao(semente)), rng)
    c.diretor.tick = lambda agora, ctx: None          # só a cena do teste
    for _ in range(round(12 / DT)):                   # a chegada e o oi passam
        c.tick(DT, None)
    antes = rng.chamadas
    assert c.encenar(ev)
    for _ in range(round(60 / DT)):
        c.tick(DT, None)
    return rng.chamadas - antes


@pytest.mark.parametrize("ev, semente", list(GRAVADO), ids=lambda v: getattr(v, "name", str(v)))
def test_cena_do_bolso_nao_ganha_chamadas_ao_rng(falas, ev, semente):
    assert chamadas_da_cena(falas, ev, semente) == GRAVADO[ev, semente]
