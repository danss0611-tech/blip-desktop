import random
from types import SimpleNamespace

from blip_desktop.aderecos import Aviao, Bola, CaixaPapelao, Carta
from blip_desktop.postagem import (BOMBA_VOO_S, Postagem, alvo_bomba, chegada_aviao, chegada_x,
                                   esperando, gatilho_leitura, gatilho_resultado, pulo_para_fora)

AREA = (0, 0, 1920, 1040)


def test_aviao_espera_a_cena_e_vai_para_a_fila_quando_sai():
    p = Postagem()
    p.preparar_aviao("abc", "Bia", "voa!")
    envio = p.pegar_aviao()
    assert envio == {"para": "abc", "rotulo": "Bia", "texto": "voa!"} and p.pegar_aviao() is None
    p.aviao_saiu(envio)
    p.aviao_saiu(None)                                   # avião sem envio (o de outro Blip): nada
    assert p.prontos() == [("abc", "aviao", [{"tipo": "papel", "texto": "voa!"}], "Bia")]
    assert p.prontos() == []


def test_pronto_entra_na_fila():
    p = Postagem()
    p.pronto("x", "carta", [], "Ana")
    assert p.prontos() == [("x", "carta", [], "Ana")]


def test_gatilhos_do_resultado_e_da_leitura():
    assert gatilho_resultado(True, "carta") == "carta_enviada"
    assert gatilho_resultado(False, "carta") == "carta_falhou"
    assert gatilho_resultado(True, "caixa") == "caixa_enviada"
    assert gatilho_resultado(False, "aviao") == "aviao_falhou"
    assert gatilho_resultado(True, "estranho") == "carta_enviada"
    assert gatilho_leitura([{"tipo": "papel"}], caixa=False) == "carta_lida"
    assert gatilho_leitura([{"tipo": "bola"}], caixa=True) == "caixa_lida"
    assert gatilho_leitura([{"tipo": "papel"}, {"tipo": "rabisco"}], caixa=False) == "rabisco_chegou"


def _s(obj, sumindo=False, do_menu=False):
    return SimpleNamespace(obj=obj, sumindo=sumindo, do_menu=do_menu)


def test_esperando_conta_so_o_que_veio_de_fora_e_falta_abrir():
    def carta(de="Ana", conteudo=({"tipo": "papel"},), aberta=False):
        c = Carta(0, 0, 1.0, 1.0)
        c.de, c.conteudo, c.aberta = de, list(conteudo), aberta
        return c
    av = Aviao(0, 0, 1.0, 1.0, AREA)
    av.de = "Bia"
    cx = CaixaPapelao(0, 0, 1.0, 1.0)
    cx.de, cx.conteudo = "Caio", [{"tipo": "bola"}]
    soltos = [_s(carta()), _s(av), _s(cx),
              _s(carta(de="")),                       # daqui
              _s(carta(conteudo=())),                 # vazia
              _s(carta(aberta=True)),                 # já aberta
              _s(carta(), sumindo=True), _s(carta(), do_menu=True), _s(Bola(0, 0, 10, 1.0))]
    assert esperando(soltos) == 3


def test_chegadas_usam_o_rng_na_mesma_ordem():
    a, b = random.Random(7), random.Random(7)
    sentido, x, y = chegada_aviao(AREA, 1.0, a)
    s2 = b.choice((-1.0, 1.0))
    assert sentido == s2 and x == (-40.0 if s2 > 0 else 1960.0)
    assert y == AREA[1] + b.uniform(0.15, 0.4) * AREA[3]
    a, b = random.Random(3), random.Random(3)
    assert chegada_x(AREA, a) == b.uniform(192.0, 1728.0)


def test_pulo_para_fora_abre_em_leque():
    assert [pulo_para_fora(i, 3, 1.0)[0] for i in range(3)] == [-120.0, 0.0, 120.0]
    assert pulo_para_fora(0, 1, 2.0) == (0.0, -300.0)


def test_alvo_da_bomba_dentro_da_tela_e_mesma_ordem_do_rng():
    a, b = random.Random(5), random.Random(5)
    tx, ty, voo, vel = alvo_bomba(AREA, 1.0, a)
    assert tx == b.uniform(0.08 * 1920, 0.92 * 1920) and ty == b.uniform(0.1 * 1040, 0.85 * 1040)
    assert voo == b.uniform(*BOMBA_VOO_S) and vel == b.uniform(150, 400)
