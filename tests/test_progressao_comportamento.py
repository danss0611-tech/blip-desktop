"""A progressão no Comportamento: o inventário mostra só o que chegou; o grupo novo cai numa
caixa na pausa (nunca em foco), espera sem pressa e, aberta, solta os itens novos."""
import os
import random
from datetime import datetime

import pytest

from blip_desktop.aderecos import CaixaPapelao
from blip_desktop.comportamento import Comportamento
from blip_desktop.falas import Banco, carregar_falas
from blip_desktop.memoria import Memoria

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
AREA = (0, 0, 1920, 1040)
DT = 1 / 30
HOJE = datetime(2026, 12, 14, 10, 0)


@pytest.fixture(scope="module")
def falas():
    return carregar_falas(os.path.join(RAIZ, "falas_desktop.md"))


def ator(falas, memoria: dict, seed=1):
    c = Comportamento(AREA, 64, Banco(falas, random.Random(seed)), random.Random(seed))
    c.memoria = Memoria(memoria)
    c.definir_agora(HOJE)
    c.diretor.tick = lambda agora, ctx: None
    return c


def rodar(c, s, mouse=None):
    for _ in range(round(s / DT)):
        c.tick(DT, mouse)


def mexendo(c, s):
    for i in range(round(s / DT)):
        c.tick(DT, (900.0 + (i % 2) * 5, 300.0))


def caixas(c):
    return [s for s in c._soltos.values() if isinstance(s.obj, CaixaPapelao) and s.obj.brinde]


ONTEM = HOJE.toordinal() - 1
NO_SEGUNDO_DIA = {"dias": 1, "ultimo_dia": ONTEM, "progressao_migrada": 1, "progressao_dia": 1,
                  "afeto": 50}


def test_quem_instala_agora_ve_so_os_tres_primeiros(falas):
    c = ator(falas, {})
    rodar(c, 1.0)
    assert [n for n, _ in c.itens_menu()] == ["bola", "livro", "aviao"]
    assert c.pegar_do_menu("skate", 500, 500) is None
    assert c.pegar_do_menu("bola", 500, 500) is not None


def test_quem_ja_usava_ve_tudo(falas):
    c = ator(falas, {"dias": 40, "ultimo_dia": ONTEM})
    rodar(c, 1.0)
    assert len(c.itens_menu()) == 12


def test_sem_calendario_ve_tudo(falas):
    c = Comportamento(AREA, 64, Banco(falas, random.Random(1)), random.Random(1))
    c.tick(DT, None)
    assert len(c.itens_menu()) == 12


def test_a_caixa_nao_chega_em_foco(falas):
    c = ator(falas, NO_SEGUNDO_DIA)
    rodar(c, 12.0, (900.0, 300.0))
    c.locutor.calar()
    mexendo(c, 60.0)
    assert caixas(c) == []
    assert c.progressao.pendente() == ("balao",)


def test_a_caixa_chega_na_pausa_e_espera_sem_lembrete(falas):
    c = ator(falas, NO_SEGUNDO_DIA)
    rodar(c, 12.0)
    c.locutor.calar()
    c.folego._ultima = float("-inf")
    rodar(c, 20.0)
    cx = caixas(c)
    assert len(cx) == 1 and cx[0].obj.novos == ("balao",)
    rodar(c, 5.0)
    falas_ditas = []
    dizer = c.dizer
    c.dizer = lambda g, **v: falas_ditas.append(g) or dizer(g, **v)
    rodar(c, 3600.0 / 10)                                     # bastante tempo sem abrir
    assert caixas(c) and not caixas(c)[0].obj.aberta
    assert "item_chegou" not in falas_ditas                   # sem lembrete
    assert len(caixas(c)) == 1                                # e não chega outra


def test_a_chegada_fala_o_item(falas):
    c = ator(falas, NO_SEGUNDO_DIA)
    rodar(c, 12.0)
    c.locutor.calar()
    c.folego._ultima = float("-inf")
    ditas = []
    dizer = c.dizer
    c.dizer = lambda g, **v: ditas.append((g, v)) or dizer(g, **v)
    rodar(c, 25.0)
    assert ("item_chegou", {"item": "Balão"}) in ditas


def test_abrir_solta_o_item_e_libera_no_inventario(falas):
    c = ator(falas, NO_SEGUNDO_DIA)
    rodar(c, 12.0)
    rodar(c, 25.0)
    cx = caixas(c)[0].obj
    cx.clicar(cx.x, cx.y)
    rodar(c, 2.0)
    assert "balao" in [n for n, _ in c.itens_menu()]
    assert c.progressao.pendente() is None
    soltos = [s for s in c._soltos.values() if s.obj.nome == "balao"]
    assert len(soltos) == 1 and soltos[0].do_menu
    assert c.memoria.valor("progressao_dia") == 2
