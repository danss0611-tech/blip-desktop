"""Brinquedos (C1, C2, C6): cócegas, rodinha e pontos secretos. Provocados pela pessoa no
instante; nada disso anda nem gasta orçamento."""
import os
import random

import pytest

from blip_desktop.brincadeiras import (COCEGAS_RECARGA_S, RODINHA_TONTO, Brincadeiras,
                                       ponto_secreto)
from blip_desktop.comportamento import Comportamento
from blip_desktop.falas import Banco, carregar_falas
from blip_desktop.rosto import (BASE_U, CENTRO_X, MAO_REPOUSO_DX, Efeito, Humor,
                                ponta_antena_u)

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DT = 1 / 60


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
    for _ in range(round(1 / DT)):
        c.tick(DT, None)
    return c


def tela(c, ux, uy):
    """Ponto do quadro (u) na tela, o inverso do `ponto_u`."""
    u = c._u()
    qx, qy = c._canto()
    return qx + ux * u, qy + (uy + c._quadro.bob) * u


def antena(c, s=1):
    q = c._quadro
    return tela(c, *ponta_antena_u(q.rosto, q.balanco[0] if s < 0 else q.balanco[1], s, q.antenas))


def clicar(c, x, y):
    c.apertar(x, y)
    c.tick(DT, None)
    c.soltar_botao(x, y)


def cocegas(c, segundos=1.0, amplitude=14.0):
    x0, y0, w, h = c.cabeca()
    cx, cy = x0 + w / 2, y0 + h / 2
    n = round(segundos / DT)
    s = None
    for i in range(n):
        dx = amplitude if (i // 5) % 2 == 0 else -amplitude
        s = c.tick(DT, (cx + dx, cy))
    return s


# ------------------------------------------------------------------ cócegas
def test_cocegas_ele_treme_feliz_sem_sair_do_lugar(falas):
    c = ator(falas)
    x0 = c.mundo.x
    cocegas(c)
    assert c.animador.humor_alvo == Humor.FELIZ
    assert c.animador.efeito_ativo == Efeito.TREMOR
    assert c.mundo.x == x0


def test_cursor_passando_uma_vez_nao_e_cocega(falas):
    c = ator(falas)
    x0, y0, w, h = c.cabeca()
    for i in range(60):
        c.tick(DT, (x0 - 20 + i * 2, y0 + h / 2))
    assert c.animador.humor_alvo != Humor.FELIZ


def test_cocegas_tem_recarga(falas):
    c = ator(falas)
    b = c.brincadeiras
    assert any(b.cursor(c, t * DT, 100 + (14 if (t // 5) % 2 else -14), True, True)
               for t in range(60))
    assert not any(b.cursor(c, 1 + t * DT, 100 + (14 if (t // 5) % 2 else -14), True, True)
                   for t in range(round((COCEGAS_RECARGA_S - 2) / DT)))


def test_cocegas_nao_riem_dormindo(falas):
    """Mexer o mouse já o acorda (como sempre); enquanto acorda, nada de riso."""
    c = ator(falas)
    c._sono = "dormindo"
    cocegas(c, segundos=0.5)
    assert c._sono == "acordando"
    assert c.animador.humor_alvo != Humor.FELIZ


# ------------------------------------------------------------------ rodinha
def test_rodinha_balanca_as_antenas(falas):
    c = ator(falas)
    antes = c._quadro.balanco
    c.rodinha(120)
    for _ in range(6):
        s = c.tick(DT, None)
    assert abs(s.quadro.balanco[0] - antes[0]) > 2.0


def test_rodinha_rapida_deixa_tonto_uma_vez(falas):
    c = ator(falas)
    vistos = []
    for _ in range(RODINHA_TONTO + 4):
        vistos.append(c.rodinha(120))
        c.tick(0.05, None)
    assert vistos.count("tonto") == 1
    assert c.animador.humor_alvo == Humor.ERRO


def test_rodinha_devagar_nao_deixa_tonto(falas):
    c = ator(falas)
    for _ in range(40):
        assert c.rodinha(120) != "tonto"
        for _ in range(round(0.5 / DT)):
            c.tick(DT, None)


def test_rodinha_fora_dele_nao_conta(falas):
    c = ator(falas)
    c._sono = "dormindo"
    assert c.rodinha(120) is None


# ------------------------------------------------------------------ pontos secretos
def test_ponto_secreto_pela_geometria(falas):
    c = ator(falas)
    q = c._quadro
    ax, ay = ponta_antena_u(q.rosto, q.balanco[1], 1, q.antenas)
    assert ponto_secreto(ax, ay, q) == "antena"
    assert ponto_secreto(CENTRO_X + MAO_REPOUSO_DX, BASE_U - 0.8, q) == "patinha"
    assert ponto_secreto(CENTRO_X, 15.0, q) is None


def test_clique_na_antena_faz_boing_e_acende_o_led(falas):
    c = ator(falas)
    x, y = antena(c)
    assert c.acerta(x, y)
    cut = c.memoria.valor("cutucadas")
    clicar(c, x, y)
    antenas, leds = [], []
    for _ in range(round(1.0 / DT)):
        q = c.tick(DT, None).quadro
        antenas.append(q.antenas)
        leds.append(q.led)
    assert max(antenas) > 1.05
    assert max(leds) > 0.95
    assert c._cutucadas == 0                                  # não entra no "insistente"
    assert c.memoria.valor("cutucadas") == cut + 1             # a memória conta o clique


def test_antena_escondida_no_chapeu_nao_e_alvo(falas):
    c = ator(falas)
    x, y = antena(c)
    c.vestir_chapeu("touca", pop=False)
    for _ in range(round(1 / DT)):
        c.tick(DT, None)
    assert ponto_secreto(*c.ponto_u(x, y), c._quadro) is None


def test_clique_na_patinha_da_peteleco(falas):
    c = ator(falas)
    x, y = tela(c, CENTRO_X + MAO_REPOUSO_DX, BASE_U - 0.8)
    assert c.acerta(x, y)
    clicar(c, x, y)
    c.tick(DT, None)
    assert c.animador.humor_alvo == Humor.FELIZ
    assert c.animador._toque is not None
    assert c._cutucadas == 0


def test_clique_no_meio_continua_cutucao(falas):
    c = ator(falas)
    x0, y0, w, h = c.cabeca()
    clicar(c, x0 + w / 2, y0 + h / 2)
    assert c._cutucadas == 1
