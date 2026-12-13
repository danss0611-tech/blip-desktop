"""Vida no lugar (A1, A2, A6 do ideias.md): micros mudos que valem em foco (pensar, suspirar,
embalar, ajeitar o chapéu, lustrar o visor) e a piscada lenta com o cursor parado perto.

Nenhum deles anda, fala ou abre balão: são o que ele faz no lugar enquanto a pessoa trabalha."""
import os
import random

import pytest

from blip_desktop import diretor as dm
from blip_desktop.animacao import VISOR_X0, VISOR_X1, VISOR_Y0, VISOR_Y1
from blip_desktop.cenas import CENAS
from blip_desktop.comportamento import Comportamento
from blip_desktop.diretor import Categoria, Contexto, Diretor, Evento
from blip_desktop.falas import Banco, carregar_falas
from blip_desktop.rosto import Efeito

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DT = 1 / 60
NOVOS = (Evento.PENSAR, Evento.SUSPIRAR, Evento.EMBALAR, Evento.AJEITAR_CHAPEU, Evento.LUSTRAR)


@pytest.fixture(scope="module")
def falas():
    return carregar_falas(os.path.join(RAIZ, "falas_desktop.md"))


def ator(falas, seed=1):
    c = Comportamento((0, 0, 1920, 1040), 64, Banco(falas, random.Random(seed)), random.Random(seed))
    c.diretor.tick = lambda agora, ctx: None
    for _ in range(round(10 / DT)):
        c.tick(DT, None)
    for _ in range(round(3 / DT)):
        if not c.locutor.ativo:
            break
        c.tick(DT, None)
    c.locutor.calar()
    return c


def _cena(c, ev, limite=6.0):
    """Roda a cena até o fim; devolve os quadros vistos."""
    assert c.encenar(ev)
    quadros = []
    for _ in range(round(limite / DT)):
        quadros.append(c.tick(DT, None).quadro)
        if c.diretora.ativa is None:
            break
    assert c.diretora.ativa is None, ev
    return quadros


def test_micros_novos_no_catalogo_ficam_no_lugar():
    for ev in NOVOS:
        e = dm._ENTRADA[ev]
        assert e.cat == Categoria.MICRO and e.mov == "fica", ev
        assert ev in CENAS, ev


def test_em_foco_o_sorteio_usa_os_micros_novos():
    """Em foco só sai micro no lugar: os novos entram no rodízio de lá."""
    d = Diretor(random.Random(4))
    ctx = Contexto(agitacao="normal", pode_falar=True, mouse_parado_s=1.0,
                   permitidos=frozenset(CENAS), tem_janela=False, cursor_cacavel=False,
                   dia=1, hora=10, ocioso_s=1.0)
    vistos = set()
    t = 0.0
    while t < 3 * 3600:
        ev = d.tick(t, ctx)
        if ev is not None:
            vistos.add(ev)
        t += 1.0
    assert set(NOVOS) <= vistos
    assert all(dm._ENTRADA[e].mov == "fica" for e in vistos)


@pytest.mark.parametrize("ev", NOVOS)
def test_micro_novo_nao_anda_nem_fala(falas, ev):
    c = ator(falas)
    if ev == Evento.AJEITAR_CHAPEU:
        c.vestir_chapeu("touca", pop=False)
    x0 = c.mundo.x
    quadros = _cena(c, ev)
    assert 0.5 <= len(quadros) * DT <= 4.0, ev
    assert c.mundo.x == x0
    assert not c.locutor.ativo and c.ultima_fala is None or c.ultima_fala.gatilho != "papo"
    assert all(q.notas_t is None for q in quadros), "embalar é sem nota (a nota é do cantarolar)"


def test_ajeitar_chapeu_so_com_chapeu_na_cabeca(falas):
    c = ator(falas)
    assert Evento.AJEITAR_CHAPEU not in c._contexto().permitidos
    c.vestir_chapeu("touca", pop=False)
    assert Evento.AJEITAR_CHAPEU in c._contexto().permitidos


def test_ajeitar_mexe_no_chapeu_e_ele_assenta(falas):
    c = ator(falas)
    c.vestir_chapeu("touca", pop=False)
    for _ in range(round(1 / DT)):
        c.tick(DT, None)
    quadros = _cena(c, Evento.AJEITAR_CHAPEU)
    assert max(abs(q.chapeu_ang) for q in quadros) > 0.08
    for _ in range(round(2 / DT)):
        q = c.tick(DT, None).quadro
    assert abs(q.chapeu_ang) < 0.02 and q.chapeu == "touca"


def test_lustrar_passa_a_mao_no_visor(falas):
    c = ator(falas)
    quadros = _cena(c, Evento.LUSTRAR)
    na_frente = [q for q in quadros
                 if any(VISOR_X0 < x < VISOR_X1 and VISOR_Y0 < y < VISOR_Y1 for x, y in q.maos)]
    assert len(na_frente) * DT >= 0.6


def test_embalar_usa_o_efeito_sem_notas(falas):
    c = ator(falas)
    assert c.encenar(Evento.EMBALAR)
    c.tick(DT, None)
    assert c.animador.efeito_ativo == Efeito.EMBALO


# ------------------------------------------------------------------ piscada lenta (A2)
def _perto(c):
    ox, oy = c._olhos()
    return ox + 40, oy + 30


def _lentas(c, mouse, janelas=4):
    """Janelas de 80 s (antes do sonolento dos 90 s, que pisca devagar por conta própria),
    com o mouse mexendo um pouco entre elas. Conta as piscadas lentas que começaram e confere
    que, enquanto ela dura, o olho fecha de verdade."""
    n, fechou = 0, False
    for k in range(janelas):
        m = (mouse[0] + 10 * (k % 2), mouse[1])
        antes = False
        for _ in range(round(80 / DT)):
            q = c.tick(DT, m).quadro
            agora = c.animador.piscando_devagar
            n += agora and not antes
            fechou |= agora and q.abertura < 0.05
            antes = agora
        assert c._sono == "acordado"
    return n, fechou


def test_piscada_lenta_com_o_cursor_parado_perto(falas):
    c = ator(falas)
    n, fechou = _lentas(c, _perto(c))
    assert n >= 1 and fechou
    assert n <= 4 * 80 / 25 + 1                              # recarga entre duas


def test_sem_piscada_lenta_com_o_cursor_longe(falas):
    c = ator(falas)
    assert _lentas(c, (1800.0, 100.0))[0] == 0


def test_sem_piscada_lenta_sem_mouse(falas):
    c = ator(falas)
    for _ in range(round(80 / DT)):
        c.tick(DT, None)
        assert not c.animador.piscando_devagar


def test_piscada_lenta_nao_muda_o_sorteio(falas):
    """O sorteio dela é próprio: com a mesma semente, o rng compartilhado (diretor, cenas,
    falas) segue igual com o cursor perto ou longe."""
    a, b = ator(falas, seed=7), ator(falas, seed=7)
    b.piscada.ligada = False                                # desliga só a dela
    lentas = 0
    for _ in range(round(85 / DT)):
        a.tick(DT, _perto(a))
        lentas += a.animador.piscando_devagar
        b.tick(DT, _perto(b))
    assert lentas > 0
    assert a.rng.getstate() == b.rng.getstate()
