"""Pista de skate: pede pelo celular, cai numa caixa, abre, ele anda e faz manobras, some."""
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


def ator(falas, seed=1):
    c = Comportamento(AREA, 64, Banco(falas, random.Random(seed)), random.Random(seed))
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
    assert c.pode_pista() and c.encenar(Evento.PISTA)
    v = _rodar_cena(c)
    assert c.diretora.ativa is None
    assert v["celular"] and v["skate"]
    assert v["subiu"] > 0.8 * PISTA_ALTO * U             # andou em cima da pista
    assert v["pulos"] >= 2                               # manobras
    for _ in range(round(1 / DT)):
        c.tick(DT, None)
    assert c.livre and "skate" not in c.nomes_fora()    # skate de volta ao inventário
    assert c.mundo.altura_extra == 0.0
    assert c.pista_na_tela() is not None                 # a pista ainda fica um pouco...
    for _ in range(round(PISTA_VIDA_S / DT)):
        c.tick(DT, None)
    assert c.pista_na_tela() is None                     # ...e some


def test_manobras_variam(falas):
    flip = giro = False
    for seed in range(6):
        c = ator(falas, seed)
        assert c.encenar(Evento.PISTA)
        v = _rodar_cena(c)
        flip |= v["flip"]
        giro |= v["giro"]
    assert flip and giro


def test_clique_no_meio_desce_do_skate_e_pista_fica(falas):
    c = ator(falas)
    assert c.encenar(Evento.PISTA)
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
    assert "skate" not in c.nomes_fora() and c.mundo.altura_extra == 0.0
    assert c.mundo.estado == "chao"
    assert c.pista_na_tela() is not None


def test_sem_skate_no_inventario_nao_pede_pista(falas):
    c = ator(falas)
    c.pegar_do_menu("skate", 300, 500)
    assert not c.pode_pista()
    assert Evento.PISTA not in c._contexto().permitidos


def test_pista_existente_e_reaproveitada(falas):
    c = ator(falas)
    ident = c.pedir_pista(1200)
    for _ in range(round(3 / DT)):
        c.tick(DT, None)
    c.solto(ident).abrir()
    assert c.encenar(Evento.PISTA)
    v = _rodar_cena(c)
    assert not v["celular"] and v["skate"]
    assert c.pista_na_tela() == ident
