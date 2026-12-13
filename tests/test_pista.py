"""Pista de skate: na segunda entrega do skate, cai do céu numa caixa, ele abre, sobe no skate
entregue, anda e faz manobras; desce, o skate fica no chão e a pista some."""
import inspect
import os
import random

import pytest

from blip_desktop.aderecos import PISTA_ALTO, PISTA_MEIO, PISTA_VIDA_S, Pista
from blip_desktop.comportamento import Comportamento
from blip_desktop.diretor import Evento
from blip_desktop.falas import Banco, carregar_falas

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DT = 1 / 60
AREA = (0, 0, 1920, 1040)
U = 64 / 26


@pytest.fixture(scope="module")
def falas():
    return carregar_falas(os.path.join(RAIZ, "falas_desktop.md"))


def ator(falas, seed=1, area=AREA):
    c = Comportamento(area, 64, Banco(falas, random.Random(seed)), random.Random(seed))
    c.diretor.tick = lambda agora, ctx: None
    for _ in range(round(10 / DT)):
        c.tick(DT, None)
    for _ in range(round(3 / DT)):
        if not c.locutor.ativo:
            break
        c.tick(DT, None)
    return c


# ------------------------------------------------------------------ o objeto
def test_caixa_cai_do_ceu_assenta_e_abre_no_clique():
    p = Pista(500, 0, U, 1.0)
    for _ in range(round(3 / DT)):
        p.passo(DT, AREA)
    assert p.no_chao and p.y == AREA[3] and not p.aberta and p.parada
    assert p.altura_em(500) == 0.0                       # fechada não é pista
    p.clicar(500, AREA[3] - 10)
    assert p.aberta
    for _ in range(round(1 / DT)):
        p.passo(DT, AREA)
    assert p.pronta
    assert p.altura_em(500) == pytest.approx(PISTA_ALTO * U)
    assert 0 < p.altura_em(500 + (PISTA_MEIO - 4) * U) < PISTA_ALTO * U
    assert p.altura_em(500 + (PISTA_MEIO + 1) * U) == 0.0


def test_caixa_esquecida_abre_sozinha_e_pista_some_depois():
    p = Pista(500, AREA[3], U, 1.0)
    for _ in range(round(17 / DT)):
        p.passo(DT, AREA)
    assert p.aberta
    for _ in range(round((PISTA_VIDA_S + 1) / DT)):
        p.passo(DT, AREA)
    assert ("acabou",) in p.avisos()


def test_pista_ocupada_nao_some():
    p = Pista(500, AREA[3], U, 1.0)
    p.passo(DT, AREA)
    p.abrir()
    p.ocupada = True
    for _ in range(round((PISTA_VIDA_S + 5) / DT)):
        p.passo(DT, AREA)
    assert ("acabou",) not in p.avisos()


# ------------------------------------------------------------------ no Blip
def test_pista_arrasta_mas_nao_guarda(falas):
    c = ator(falas)
    ident = c.pedir_pista(800)
    for _ in range(round(3 / DT)):
        c.tick(DT, None)
    p = c.solto(ident)
    assert "pista" not in c.nomes_fora()
    c.zona_guardar = lambda gx, gy: True                 # soltar "em cima do inventário"
    c.apertar_solto(ident, p.x, p.y - 5)
    c.mover_solto(ident, p.x + 60, p.y - 80)
    c.tick(DT, None)
    assert p.pego
    c.soltar_solto(ident, p.x, p.y)
    c.guardar_solto(ident)                               # botão direito
    for _ in range(round(1 / DT)):
        c.tick(DT, None)
    assert c.pista_na_tela() == ident                    # continua na tela


def _skate_ao_lado(c, lados=1.2):
    """O skate do inventário largado no chão ao lado dele (a cena pega esse)."""
    x = c.mundo.x + lados * c.lado
    ident = c.pegar_do_menu("skate", x, 900)
    c.soltar_solto(ident, x, 900)
    for _ in range(round(8 / DT)):                       # assenta e a fala do inventário passa
        c.tick(DT, None)
        if c.livre and c.solto(ident).em_repouso:
            break
    return ident


def _comecar_pista(c):
    ident = _skate_ao_lado(c)
    c.skate.entregar(ident, primeira=False)
    assert c.pode_pista() and c.encenar(Evento.PISTA)
    return ident


def _skate_no_chao(c):
    return [s.obj for s in c._soltos.values() if s.obj.nome == "skate" and s.do_menu]


def _rodar_cena(c, limite=60.0):
    vistos = {"celular": False, "skate": False, "subiu": 0.0, "pulos": 0, "flip": False,
              "giro": False}
    no_ar_antes = False
    for _ in range(round(limite / DT)):
        s = c.tick(DT, None)
        if s.mao is not None:
            nome, est, _ = s.mao
            vistos["celular"] |= nome == "celular"
            vistos["skate"] |= nome == "skate"
            vistos["flip"] |= "flip" in est
            vistos["giro"] |= "giro" in est
        if "skate" in c._reservados:
            vistos["subiu"] = max(vistos["subiu"], c.mundo.altura_extra - c.altura_skate)
        if c.mundo.no_ar and not no_ar_antes and "skate" in c._reservados:
            vistos["pulos"] += 1
        no_ar_antes = c.mundo.no_ar
        if c.diretora.ativa is None:
            break
    return vistos


@pytest.mark.parametrize("seed", range(4))
def test_cena_da_pista_completa(falas, seed):
    c = ator(falas, seed)
    _comecar_pista(c)
    v = _rodar_cena(c)
    assert c.diretora.ativa is None
    assert not v["celular"] and v["skate"]
    assert v["subiu"] > 0.8 * PISTA_ALTO * U             # andou em cima da pista
    assert v["pulos"] >= 2                               # manobras
    for _ in range(round(1 / DT)):
        c.tick(DT, None)
    assert c.livre and "skate" in c.nomes_fora()        # o skate fica no chão, ao lado
    sk, = _skate_no_chao(c)
    assert sk.no_chao and abs(sk.x - c.mundo.x) < 1.5 * c.lado
    assert c.mundo.altura_extra == 0.0
    assert c.pista_na_tela() is not None                 # a pista ainda fica um pouco...
    for _ in range(round(PISTA_VIDA_S / DT)):
        c.tick(DT, None)
    assert c.pista_na_tela() is None                     # ...e some


def test_manobras_variam(falas):
    flip = giro = False
    for seed in range(6):
        c = ator(falas, seed)
        _comecar_pista(c)
        v = _rodar_cena(c)
        flip |= v["flip"]
        giro |= v["giro"]
    assert flip and giro


def test_clique_no_meio_desce_do_skate_e_pista_fica(falas):
    c = ator(falas)
    _comecar_pista(c)
    for _ in range(round(40 / DT)):
        c.tick(DT, None)
        if "skate" in c._reservados:
            break
    for _ in range(round(2 / DT)):
        c.tick(DT, None)
    x, y, w, h = c.cabeca()
    c.apertar(x + w / 2, y + h / 2)
    c.tick(DT, None)
    c.soltar_botao(x + w / 2, y + h / 2)
    for _ in range(round(2 / DT)):
        c.tick(DT, None)
    assert c.diretora.ativa is None
    assert "skate" in c.nomes_fora() and len(_skate_no_chao(c)) == 1    # o skate fica no chão
    assert c.mundo.altura_extra == 0.0
    assert c.mundo.estado == "chao"
    assert c.pista_na_tela() is not None


def test_pista_fora_do_sorteio():
    from blip_desktop.diretor import CATALOGO
    assert Evento.PISTA not in {e.ev for e in CATALOGO}


def test_pista_existente_e_reaproveitada(falas):
    c = ator(falas)
    ident = c.pedir_pista(1200)
    for _ in range(round(3 / DT)):
        c.tick(DT, None)
    c.solto(ident).abrir()
    _comecar_pista(c)
    v = _rodar_cena(c)
    assert not v["celular"] and v["skate"]
    assert c.pista_na_tela() == ident


# ------------------------------------------------------------------ a segunda entrega do skate
def _entregar(c):
    """Entrega o skate: do inventário, ou pegando o que está no chão, e soltando devagar nele."""
    x, y = c.mundo.x, c.mundo.y - 20
    ident = c.pegar_do_menu("skate", x, y)
    if ident is None:
        ident = c.skate_largado(so_parado=True)
        sk = c.solto(ident)
        c.apertar_solto(ident, sk.x, sk.y)
        c.mover_solto(ident, sk.x, sk.y - 40)
        for _ in range(round(0.6 / DT)):                 # leva até ele e para em cima
            c.mover_solto(ident, x, y)
            c.tick(DT, None)
    c.soltar_solto(ident, x, y)
    return ident


def _ate_acabar(c, limite=60.0):
    vistas = []
    for _ in range(round(limite / DT)):
        a = c.diretora.ativa
        if a is not None and (not vistas or vistas[-1] != a):
            vistas.append(a)
        c.tick(DT, None)
        if c.diretora.ativa is None:
            break
    return vistas


def _primeira_volta(c):
    _entregar(c)
    assert c.diretora.ativa == Evento.SKATE
    _ate_acabar(c)
    for _ in range(round(1 / DT)):
        c.tick(DT, None)
    assert c.diretora.ativa is None and len(_skate_no_chao(c)) == 1


def test_segunda_entrega_vira_pista_com_o_skate_entregue(falas):
    c = ator(falas)
    _primeira_volta(c)
    c.skate.desceu_entrega_em -= 60.0                    # (desceu há 1 min)
    cruza = c.diretor.orcamento.restante("cruza", c.agora, c.agitacao)
    entregue = _entregar(c)
    assert c.diretora.ativa == Evento.PISTA
    assert c.diretor.orcamento.restante("cruza", c.agora, c.agitacao) == cruza - 1
    segurou = []
    orig = c.segurar
    c.segurar = lambda nome, *a, **k: segurou.append(nome) or orig(nome, *a, **k)
    montou = False
    for _ in range(round(60 / DT)):
        c.tick(DT, None)
        montou |= "skate" in c._reservados and c.solto(entregue) is None
        if c.diretora.ativa is None:
            break
    assert montou and "celular" not in segurou
    for _ in range(round(1 / DT)):
        c.tick(DT, None)
    assert "skate" in c.nomes_fora() and len(_skate_no_chao(c)) == 1 and _skate_no_chao(c)[0].no_chao


def test_terceira_entrega_volta_a_ser_skate(falas):
    c = ator(falas)
    _primeira_volta(c)
    _entregar(c)
    assert c.diretora.ativa == Evento.PISTA
    _ate_acabar(c)
    for _ in range(round(1 / DT)):
        c.tick(DT, None)
    _entregar(c)
    assert c.diretora.ativa == Evento.SKATE


@pytest.mark.parametrize("caso", ["5 min depois", "sem cruza", "sem espaço"])
def test_segunda_entrega_sem_as_condicoes_e_skate(falas, caso):
    c = ator(falas, area=(0, 0, 440, 1040) if caso == "sem espaço" else AREA)
    _primeira_volta(c)
    if caso == "5 min depois":
        c.skate.desceu_entrega_em -= 300.0
    elif caso == "sem cruza":
        o = c.diretor.orcamento
        for _ in range(o.restante("cruza", c.agora, c.agitacao)):
            o.gastar("cruza", c.agora)
    _entregar(c)
    assert c.diretora.ativa == Evento.SKATE


def test_nenhuma_cena_segura_o_celular():
    from blip_desktop import cenas
    assert '"celular"' not in inspect.getsource(cenas)
