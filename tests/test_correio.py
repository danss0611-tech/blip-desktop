import os
import random

import pytest

from blip_desktop import correio
from blip_desktop.aderecos import BombaTinta, CaixaCarta, Carta, Papel
from blip_desktop.comportamento import Comportamento
from blip_desktop.falas import Banco, carregar_falas
from blip_desktop.ocasioes import SPOTIFY_S, Ocasioes
from blip_desktop.rede import ler_anuncio, ler_carta, montar_anuncio, montar_carta

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
AREA = (0, 0, 1920, 1040)
CHAO = 1040
DT = 1 / 60


@pytest.fixture
def comp():
    falas = carregar_falas(os.path.join(RAIZ, "falas_desktop.md"))
    c = Comportamento(AREA, 64, Banco(falas), random.Random(3))
    c.diretor.tick = lambda agora, ctx: None
    c.ocasioes.tick = lambda *a, **k: None
    for _ in range(300):
        c.tick(DT, None)
    return c


def rodar(c, s=1.0):
    for _ in range(round(s / DT)):
        c.tick(DT, None)


def do_menu(c, nome, x, y):
    ident = c.pegar_do_menu(nome, x, y)
    assert ident is not None
    c.soltar_solto(ident, x, y)
    return ident


def carta_aberta(c, x=800):
    ident = do_menu(c, "carta", x, CHAO - 100)
    rodar(c, 2.0)
    c.clicar_solto(ident, x, CHAO - 20)
    rodar(c, 1.0)
    assert c.solto(ident).aberta
    return ident


# ------------------------------------------------------------------ correio (puro)
def test_limpar_nome_tira_marcacoes_e_corta():
    assert correio.limpar_nome("[hal]Ana|~{nome}~\n") == "hal Ana nome"
    assert len(correio.limpar_nome("x" * 100)) == correio.MAX_NOME
    assert correio.limpar_nome(None) == ""


def test_item_de_fora_e_conferido():
    assert correio.conferir_item({"tipo": "tinta", "cor": 12}) == {"tipo": "tinta", "cor": 2}
    assert correio.conferir_item({"tipo": "tinta", "cor": "azul"}) is None
    assert correio.conferir_item({"tipo": "foguete"}) is None          # de uma versão futura: ignora
    p = correio.conferir_item({"tipo": "papel", "texto": "a" * 1000 + "\x07"})
    assert p["tipo"] == "papel" and len(p["texto"]) == correio.MAX_TEXTO


def test_envio_nao_leva_chaves_locais():
    corpo = correio.para_envio([{"tipo": "papel", "texto": "oi", "_menu": True, "_de": "x"}])
    assert corpo["objetos"] == [{"tipo": "papel", "texto": "oi"}]


def test_registro_monta_o_adereco_de_volta():
    p = correio.criar({"tipo": "papel", "texto": "olá", "_de": "Bia"}, 10, 10, 2.5, 1.0, AREA)
    assert isinstance(p, Papel) and p.texto == "olá" and p.de == "Bia"
    t = correio.criar({"tipo": "tinta", "cor": 3}, 10, 10, 2.5, 1.0, AREA)
    assert isinstance(t, BombaTinta) and t.cor == 3


# ------------------------------------------------------------------ rede (formato)
def test_anuncio_ida_e_volta():
    a = ler_anuncio(montar_anuncio("abc123def456", "Ana[feliz]", "PC-SALA", 5000))
    assert a == {"id": "abc123def456", "nome": "Ana feliz", "pc": "PC-SALA", "porta": 5000, "sai": False}
    assert ler_anuncio(b"lixo") is None
    assert ler_anuncio(b'{"m": "outro", "id": "abc123def456", "porta": 1}') is None
    assert ler_anuncio(montar_anuncio("curto", "", "", 5000)) is None


def test_carta_ida_e_volta():
    de, itens = ler_carta(montar_carta("abc123def456", [{"tipo": "papel", "texto": "oi", "_menu": True}]))
    assert de == "abc123def456" and itens == [{"tipo": "papel", "texto": "oi"}]
    assert ler_carta(b"x" * 100_000) is None


# ------------------------------------------------------------------ carta e papel
def test_carta_e_papel_no_inventario(comp):
    assert {"carta", "papel"} <= set(correio.OBJETOS) | {"carta"}
    assert comp.pegar_do_menu("carta", 500, 500) is not None


def test_papel_solto_na_carta_aberta_vai_para_dentro(comp):
    c = carta_aberta(comp)
    carta = comp.solto(c)
    p = do_menu(comp, "papel", 300, CHAO - 300)
    rodar(comp, 0.5)
    comp.escrever_papel(p, "Oi, tudo bem?")
    comp.apertar_solto(p, comp.solto(p).x, comp.solto(p).y)
    comp.mover_solto(p, carta.x, carta.y - 30)
    comp.mover_solto(p, carta.x, carta.y)
    comp.soltar_solto(p, carta.x, carta.y)
    assert comp.solto(p) is None
    assert carta.conteudo == [{"tipo": "papel", "texto": "Oi, tudo bem?", "_menu": True}]
    assert "papel" in comp.nomes_fora()                  # dentro da carta: continua fora do inventário
    assert comp.pegar_do_menu("papel", 10, 10) is None


def test_carta_fechada_nao_aceita(comp):
    c = do_menu(comp, "carta", 800, CHAO - 100)
    rodar(comp, 2.0)
    carta = comp.solto(c)
    t = comp.pegar_do_menu("tinta", carta.x, carta.y)
    comp.soltar_solto(t, carta.x, carta.y)
    assert carta.conteudo == [] and comp.solto(t) is not None


def test_esvaziar_devolve_ao_chao(comp):
    c = carta_aberta(comp)
    carta = comp.solto(c)
    t = comp.pegar_do_menu("tinta", carta.x, carta.y)
    comp.soltar_solto(t, carta.x, carta.y)
    assert len(carta.conteudo) == 1
    comp.esvaziar_carta(c)
    assert carta.conteudo == []
    rodar(comp, 1.0)
    tintas = [s for s in comp._soltos.values() if isinstance(s.obj, BombaTinta)]
    assert len(tintas) == 1 and tintas[0].do_menu and not tintas[0].obj.estourou


def test_guardar_a_carta_devolve_o_conteudo_ao_inventario(comp):
    c = carta_aberta(comp)
    carta = comp.solto(c)
    t = comp.pegar_do_menu("tinta", carta.x, carta.y)
    comp.soltar_solto(t, carta.x, carta.y)
    comp.guardar_solto(c)
    rodar(comp, 1.0)
    assert not {"carta", "tinta"} & comp.nomes_fora()


def test_botao_direito_pede_o_balao_certo(comp):
    c = do_menu(comp, "carta", 800, CHAO - 100)
    p = do_menu(comp, "papel", 300, CHAO - 100)
    comp.botao_direito_solto(c)
    assert comp.consumir_pedido_menu() == (c, "destinos")
    comp.botao_direito_solto(p)
    assert comp.consumir_pedido_menu() == (p, "escrever")
    assert comp.consumir_pedido_menu() is None
    b = do_menu(comp, "bola", 600, CHAO - 100)
    comp.botao_direito_solto(b)                           # os outros continuam guardando
    assert comp.consumir_pedido_menu() is None and "bola" not in comp.nomes_fora()


def test_enviar_sobe_some_e_fala_o_resultado(comp):
    c = carta_aberta(comp)
    carta = comp.solto(c)
    t = comp.pegar_do_menu("tinta", carta.x, carta.y)
    comp.soltar_solto(t, carta.x, carta.y)
    itens = comp.enviar_carta(c)
    assert itens == [{"tipo": "tinta", "cor": carta.conteudo[0]["cor"], "_menu": True}]
    assert comp.enviar_carta(c) is None                   # já foi
    rodar(comp, 2.0)
    assert comp.solto(c) is None and not comp.nomes_fora()
    comp.locutor.calar()
    comp.carta_resultado(True, "Bia")
    rodar(comp, 0.5)
    assert comp.ultima_fala.gatilho == "carta_enviada"
    assert "Bia" in comp.locutor.prep.letras


# ------------------------------------------------------------------ chegada
def test_carta_chega_numa_caixinha_que_nao_se_arrasta(comp):
    comp.locutor.calar()
    assert comp.chegou_carta("Bia", [{"tipo": "papel", "texto": "Oi!"}, {"tipo": "tinta", "cor": 1},
                                     {"tipo": "foguete"}])
    ident = next(i for i, s in comp._soltos.items() if isinstance(s.obj, CaixaCarta))
    caixa = comp.solto(ident)
    rodar(comp, 3.0)
    assert caixa.no_chao and caixa.y == pytest.approx(CHAO - caixa.meia_h)
    assert comp.ultima_fala.gatilho == "carta_chegou" and "Bia" in comp.locutor.prep.letras
    x0 = caixa.x
    comp.apertar_solto(ident, caixa.x, caixa.y)
    comp.mover_solto(ident, caixa.x + 200, caixa.y)       # não se mexe
    assert not caixa.pego and caixa.x == x0
    rodar(comp, 10.0)
    assert comp.solto(ident) is caixa                     # espera até abrirem
    comp.soltar_solto(ident, caixa.x + 200, caixa.y)      # clique: abre
    rodar(comp, 3.0)
    assert comp.solto(ident) is None
    cartas = [s for s in comp._soltos.values() if isinstance(s.obj, Carta)]
    assert len(cartas) == 1 and cartas[0].obj.de == "Bia" and cartas[0].fica and not cartas[0].do_menu
    assert [i["tipo"] for i in cartas[0].obj.conteudo] == ["papel", "tinta"]


def test_abrir_a_carta_recebida_espalha_o_que_tem(comp):
    comp.chegou_carta("Bia", [{"tipo": "papel", "texto": "Oi!"}])
    ident = next(i for i, s in comp._soltos.items() if isinstance(s.obj, CaixaCarta))
    rodar(comp, 3.0)
    comp.clicar_solto(ident, 0, 0)
    rodar(comp, 3.0)
    cid = next(i for i, s in comp._soltos.items() if isinstance(s.obj, Carta))
    comp.clicar_solto(cid, 0, 0)
    rodar(comp, 2.0)
    papeis = [(i, s) for i, s in comp._soltos.items() if isinstance(s.obj, Papel)]
    assert len(papeis) == 1
    pid, s = papeis[0]
    assert s.obj.texto == "Oi!" and s.obj.de == "Bia" and s.fica and not s.do_menu
    assert "papel" not in comp.nomes_fora()               # o recebido não ocupa o do inventário
    comp.escrever_papel(pid, "mudei")                     # o recebido só se lê
    assert s.obj.texto == "Oi!"
    comp.jogar_fora(pid)
    rodar(comp, 1.0)
    assert comp.solto(pid) is None


def test_caixinhas_tem_limite(comp):
    for _ in range(4):
        assert comp.chegou_carta("x", [])
    assert not comp.chegou_carta("x", [])


# ------------------------------------------------------------------ rede e nome
def test_blip_novo_na_rede_ele_comenta(comp):
    comp.locutor.calar()
    comp.definir_rede([("aaaaaaaa", "Bia")])
    rodar(comp, 0.5)
    assert comp.ultima_fala.gatilho == "rede_chegou" and "Bia" in comp.locutor.prep.letras
    comp.locutor.calar()
    falou = comp.ultima_fala
    comp.definir_rede([("aaaaaaaa", "Bia")])              # o mesmo: nada de novo
    rodar(comp, 0.5)
    assert comp.ultima_fala is falou


def test_papo_espontaneo_sobre_a_rede(comp):
    comp.definir_rede([("aaaaaaaa", "Bia"), ("bbbbbbbb", "PC-SALA")])
    comp._rng = random.Random(0)
    gatilhos = {comp.gatilho_espontaneo() for _ in range(200)}
    assert "rede_papo" in gatilhos and "rede_papo_um" not in gatilhos
    assert comp._preencher("{quantos}: {nomes}", {}) == "2: Bia, PC-SALA"


def test_pergunta_o_nome_e_abre_o_balao(comp):
    comp.locutor.calar()
    comp.definir_nome("", perguntar=True)
    comp._nome_em = comp._t
    rodar(comp, 0.2)
    assert comp.ultima_fala.gatilho == "pergunta_nome"
    for _ in range(600):
        comp.tick(DT, None)
        p = comp.consumir_pedido_menu()
        if p is not None:
            break
    assert p == (None, "nome")
    comp.nome_escolhido("[hal]Dani")
    rodar(comp, 1.0)
    assert comp.nome_rede == "hal Dani" and comp.ultima_fala.gatilho == "nome_ok"


def test_com_nome_nao_pergunta(comp):
    comp.definir_nome("Dani", perguntar=True)
    comp._nome_em = comp._t
    rodar(comp, 2.0)
    assert comp.consumir_pedido_menu() is None


# ------------------------------------------------------------------ spotify
def test_spotify_tocando_vira_sinal_uma_vez():
    o = Ocasioes(random.Random(1))
    o.spotify(0.0, True)
    o.spotify(SPOTIFY_S - 1, True)
    assert o.tick(SPOTIFY_S - 1, 12, 0) is None
    o.spotify(SPOTIFY_S + 1, True)
    oc = o.tick(SPOTIFY_S + 30, 12, 0)
    assert oc is not None and oc.gatilho == "spotify"
    o.spotify(SPOTIFY_S + 40, True)
    assert o.tick(SPOTIFY_S + 100, 12, 0) is None          # continua tocando: não repete


def test_fala_do_spotify_e_pensamento(comp):
    comp.dizer("spotify")
    assert comp.ultima_fala.texto == "~Que gosto musical exótico.~" and comp._fala_pensa
