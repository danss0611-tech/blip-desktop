"""As cenas de entrada (cenas_entrada.py) e o `Comportamento.abrir(entrada)`: cada entrada
deixa ele no chão, visível e livre em poucos segundos, sem a caixa e sem o diretor sortear nada
por cima. Tudo com semente."""
import os
import random

import pytest

from blip_desktop import cenas_entrada as ce
from blip_desktop.cenas import CENAS
from blip_desktop.comportamento import Comportamento
from blip_desktop.diretor import CATALOGO, Evento
from blip_desktop.entradas import NORMAIS
from blip_desktop.falas import Banco, carregar_falas

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DT = 1 / 60
AREA = (0, 0, 1920, 1040)


@pytest.fixture(scope="module")
def falas():
    return carregar_falas(os.path.join(RAIZ, "falas_desktop.md"))


def criar(falas, semente=1):
    return Comportamento(AREA, 64, Banco(falas, random.Random(semente)), random.Random(semente))


def gatilhos(c):
    ditos = []
    falar = c._falar

    def espiao(f):
        ditos.append(f.gatilho)
        falar(f)
    c._falar = espiao
    return ditos


def ate_livre(c, limite, mouse=None):
    t = 0.0
    while t < limite:
        c.tick(DT, mouse)
        t += DT
        if c._chegada is None and c.diretora.ativa is None and not c.mundo.no_ar:
            return t
    return None


IDS = [e.id for e in NORMAIS] + ["rapida"]


def test_cada_entrada_tem_cena_fora_do_catalogo():
    no_catalogo = {e.ev for e in CATALOGO}
    for ident in IDS:
        ev = ce.EVENTOS[ident]
        assert ev in CENAS and ev not in no_catalogo, ident
    assert "aparecer" not in ce.EVENTOS                  # aparecer não tem cena


@pytest.mark.parametrize("ident", IDS)
@pytest.mark.parametrize("semente", (1, 2, 3))
def test_abrir_deixa_ele_no_chao_visivel_e_livre_em_6_s(falas, ident, semente):
    """O corpo: em 6 s está no chão, visível e sem cena (sem a fala, que tem o tempo dela)."""
    c = criar(falas, semente)
    c.silenciar(True)
    c.abrir(ident)
    assert c.caixa is None
    t = ate_livre(c, 6.0)
    assert t is not None, (ident, c._chegada, c.diretora.ativa)
    assert c.mundo.estado == "chao" and not c.mundo.sumido and c.mundo.sumir_valor < 0.1
    ax, _, larg, _ = AREA
    assert ax < c.mundo.x < ax + larg
    for _ in range(round(1.5 / DT)):
        c.tick(DT, None)
    assert c.mundo.recorte() is None


def test_aparecer_e_na_hora_sem_cena_e_sem_fala(falas):
    c = criar(falas)
    ditos = gatilhos(c)
    c.abrir("aparecer")
    c.tick(DT, None)
    assert c.diretora.ativa is None and c._chegada is None and not c.mundo.sumido
    for _ in range(round(3 / DT)):
        c.tick(DT, None)
    assert ditos == []


@pytest.mark.parametrize("ident", IDS)
def test_o_diretor_nao_sorteia_nada_durante_a_entrada(falas, ident):
    c = criar(falas, 4)
    iniciadas = []
    iniciar = c.diretora.iniciar

    def espiao(ev, ator):
        iniciadas.append((round(c.agora, 2), ev, c._chegada))
        return iniciar(ev, ator)
    c.diretora.iniciar = espiao
    c.abrir(ident)
    ate_livre(c, 8.0)
    assert [ev for _, ev, _ in iniciadas] == [ce.EVENTOS[ident]], iniciadas


@pytest.mark.parametrize("ident, gatilho", (("subir", "abrir"), ("acordar", "entrada_acordar"),
                                            ("descer", "entrada_descer")))
def test_fala_so_a_do_gatilho_e_as_vezes(falas, ident, gatilho):
    com = 0
    for semente in range(30):
        c = criar(falas, semente)
        ditos = gatilhos(c)
        c.abrir(ident)
        ate_livre(c, 12.0)
        assert set(ditos) <= {gatilho}, ditos
        com += bool(ditos)
    assert 0 < com < 30                                   # às vezes fala, às vezes não


def test_espiar_nao_fala(falas):
    for semente in range(10):
        c = criar(falas, semente)
        ditos = gatilhos(c)
        c.abrir("espiar")
        ate_livre(c, 8.0)
        assert ditos == []


def test_espiar_vem_dos_dois_lados(falas):
    lados = set()
    for semente in range(12):
        c = criar(falas, semente)
        c.abrir("espiar")
        c.tick(DT, None)
        lados.add(c.mundo.x < AREA[2] / 2)
    assert lados == {True, False}


def test_variacao_dentro_da_mesma_entrada(falas):
    """Duas vezes a mesma entrada nunca são idênticas: o lugar muda."""
    for ident in ("subir", "acordar", "descer"):
        xs = set()
        for semente in range(6):
            c = criar(falas, semente)
            c.abrir(ident)
            ate_livre(c, 8.0)
            xs.add(round(c.mundo.x))
        assert len(xs) >= 4, (ident, xs)


def test_acordar_comeca_dormindo_no_lugar(falas):
    from blip_desktop.rosto import Humor
    c = criar(falas)
    c.abrir("acordar")
    c.tick(DT, None)
    assert not c.mundo.sumido and c.mundo.estado == "chao"
    assert c.animador.humor_alvo == Humor.DORMINDO


def test_descer_vem_de_cima_de_helice(falas):
    c = criar(falas)
    c.abrir("descer")
    c.tick(DT, None)
    assert c.mundo.estado == "helice" and c.mundo.y < AREA[1] + AREA[3] / 2


def test_versao_nova_sem_caixa_ainda_anuncia_no_fim_da_entrada(falas):
    """A caixa da versão não sai duas vezes seguidas: aí a entrada é normal e o anúncio vem no
    fim dela."""
    c = criar(falas)
    ditos = gatilhos(c)
    c.anunciar_versao("1.2.0", False)
    c.abrir("espiar")
    ate_livre(c, 8.0)
    for _ in range(round(0.5 / DT)):
        c.tick(DT, None)
    assert "atualizou" in ditos


def test_caixa_de_versao_continua_a_caixa(falas):
    c = criar(falas)
    c.anunciar_versao("1.2.0", False)
    c.abrir("caixa_versao")
    assert c.caixa is not None
