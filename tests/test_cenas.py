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


ADERECOS = [Evento.BOLA, Evento.CAFE, Evento.LIVRO, Evento.VASSOURA, Evento.LUPA, Evento.AVIAO]


@pytest.mark.parametrize("ev", ADERECOS, ids=lambda e: e.name)
def test_cada_cena_de_adereco_termina_sem_sobras(falas, ev):
    c = ator(falas)
    assert c.encenar(ev)
    usou = False
    for _ in range(round(16 / DT)):
        s = c.tick(DT, None)
        usou |= s.mao is not None or bool(s.soltos)
        if c.diretora.ativa is None:
            break
    assert c.diretora.ativa is None and usou
    for _ in range(round(0.5 / DT)):
        s = c.tick(DT, None)
    assert s.mao is None and s.soltos == []
    assert c.animador.ajuste is None


def _ate(c, cond, limite=6.0):
    for _ in range(round(limite / DT)):
        s = c.tick(DT, None)
        if cond(s):
            return s
    raise AssertionError("não aconteceu")


@pytest.mark.parametrize("ev, como", [(Evento.BOLA, "clique"), (Evento.BOLA, "arrasto"),
                                      (Evento.LIVRO, "clique"), (Evento.LIVRO, "arrasto")],
                         ids=lambda v: getattr(v, "name", v))
def test_interromper_limpa_aderecos(falas, ev, como):
    c = ator(falas)
    assert c.encenar(ev)
    if ev == Evento.BOLA:
        _ate(c, lambda s: s.soltos)                 # já chutou: a bola está solta
    else:
        _ate(c, lambda s: s.mao is not None)
    x, y, w, h = c.cabeca()
    c.apertar(x + w / 2, y + h / 2)
    if como == "arrasto":
        c.mover(x + w / 2 + 40, y - 60)
    for _ in range(round(0.3 / DT)):
        s = c.tick(DT, None)
    assert c.diretora.ativa is None
    assert s.mao is None and s.soltos == []
    c.soltar_botao(x + w / 2, y)


def test_livro_as_vezes_cochila(falas):
    gatilhos = set()
    for seed in range(12):
        c = ator(falas, seed=seed)
        assert c.encenar(Evento.LIVRO)
        vistos = set()
        for _ in range(round(16 / DT)):
            c.tick(DT, None)
            vistos.add(c.animador.humor_alvo)
            if c.diretora.ativa is None:
                break
        if c.ultima_fala and c.ultima_fala.gatilho == "livro_cochilo":
            assert Humor.SONOLENTO in vistos and Humor.SURPRESO in vistos
        gatilhos.add(c.ultima_fala.gatilho if c.ultima_fala else None)
    assert "livro_cochilo" in gatilhos


def test_lupa_aumenta_um_olho(falas):
    c = ator(falas)
    assert c.encenar(Evento.LUPA)
    s = _ate(c, lambda s: s.mao is not None and s.mao[0] == "lupa", 8)
    for _ in range(round(0.8 / DT)):
        s = c.tick(DT, None)
    esq, dir_ = s.quadro.rosto.olhos
    assert dir_.w > esq.w * 1.4 and dir_.h > esq.h * 1.4


def test_clicar_bola_solta_da_peteleco(falas):
    c = ator(falas)
    assert c.encenar(Evento.BOLA)
    s = _ate(c, lambda s: s.soltos)
    b = s.soltos[0]
    vx = c.solto(b.id).vx
    c.clicar_solto(b.id, b.x + (5 if vx > 0 else -5), b.y)
    assert c.solto(b.id).vy < 0
    assert (c.solto(b.id).vx > 0) != (vx > 0) or abs(c.solto(b.id).vx) < abs(vx)


@pytest.mark.parametrize("ev", ADERECOS, ids=lambda e: e.name)
def test_cenas_de_adereco_duram_de_4_a_15_s(falas, ev):
    for seed in range(6):
        c = ator(falas, seed=seed)
        assert c.encenar(ev)
        t = 0.0
        while c.diretora.ativa is not None and t < 20:
            c.tick(DT, None)
            t += DT
        assert 4.0 <= t <= 15.0, (seed, round(t, 1))
