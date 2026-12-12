import json
import os
import random

import pytest

from blip_desktop import correio, rabisco
from blip_desktop.aderecos import Aviao, Bola, BombaTinta, CaixaPapelao, Carta, Papel
from blip_desktop.diretor import Evento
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
    c = Comportamento(AREA, 64, Banco(falas, random.Random(3)), random.Random(3))
    c.diretor.tick = lambda agora, ctx: None
    c.ocasioes.tick = lambda *a, **k: None
    for _ in range(round(20 / DT)):       # a pessoa sem tocar em nada há 20 s: o que chega pela
        c.tick(DT, None)                  # rede já pode ser comentado (Comportamento.pausa)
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
    assert a == {"id": "abc123def456", "nome": "Ana feliz", "pc": "PC-SALA", "porta": 5000, "sai": False,
                 "estado": "", "chapeu": ""}
    assert ler_anuncio(b"lixo") is None
    assert ler_anuncio(b'{"m": "outro", "id": "abc123def456", "porta": 1}') is None
    assert ler_anuncio(montar_anuncio("curto", "", "", 5000)) is None


def test_carta_ida_e_volta():
    de, itens, tipo, _p = ler_carta(montar_carta("abc123def456", [{"tipo": "papel", "texto": "oi", "_menu": True}]))
    assert de == "abc123def456" and itens == [{"tipo": "papel", "texto": "oi"}] and tipo == "carta"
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
    t = comp.pegar_do_menu("papel", carta.x, carta.y)
    comp.soltar_solto(t, carta.x, carta.y)
    assert carta.conteudo == [] and comp.solto(t) is not None


def test_carta_aberta_nao_aceita_tinta(comp):
    c = carta_aberta(comp)
    carta = comp.solto(c)
    t = comp.pegar_do_menu("tinta", carta.x, carta.y)
    comp.soltar_solto(t, carta.x, carta.y)
    assert carta.conteudo == [] and comp.solto(t) is not None


def test_esvaziar_devolve_ao_chao(comp):
    c = caixa_aberta(comp)
    caixa = comp.solto(c)
    t = comp.pegar_do_menu("tinta", caixa.x, caixa.y)
    comp.soltar_solto(t, caixa.x, caixa.y)
    assert len(caixa.conteudo) == 1
    comp.esvaziar_carta(c)
    assert caixa.conteudo == []
    rodar(comp, 1.0)
    tintas = [s for s in comp._soltos.values() if isinstance(s.obj, BombaTinta)]
    assert len(tintas) == 1 and tintas[0].do_menu and not tintas[0].obj.estourou


def test_guardar_a_carta_devolve_o_conteudo_ao_inventario(comp):
    c = carta_aberta(comp)
    carta = comp.solto(c)
    t = comp.pegar_do_menu("papel", carta.x, carta.y)
    comp.soltar_solto(t, carta.x, carta.y)
    comp.guardar_solto(c)
    rodar(comp, 1.0)
    assert not {"carta", "papel"} & comp.nomes_fora()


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
    t = comp.pegar_do_menu("papel", carta.x, carta.y)
    comp.soltar_solto(t, carta.x, carta.y)
    itens = comp.enviar_carta(c)
    assert itens == [{"tipo": "papel", "texto": "", "_menu": True}]
    assert comp.enviar_carta(c) is None                   # já foi
    rodar(comp, 2.0)
    assert comp.solto(c) is None and not comp.nomes_fora()
    comp.locutor.calar()
    comp.carta_resultado(True, "Bia")
    rodar(comp, 0.5)
    assert comp.ultima_fala.gatilho == "carta_enviada"
    assert "Bia" in comp.locutor.prep.letras


# ------------------------------------------------------------------ chegada
def test_carta_chega_sozinha_caindo_do_alto(comp):
    comp.locutor.calar()
    assert comp.chegou_carta("Bia", [{"tipo": "papel", "texto": "Oi!"}, {"tipo": "foguete"}])
    assert not any(isinstance(s.obj, CaixaPapelao) for s in comp._soltos.values())
    ident = next(i for i, s in comp._soltos.items() if isinstance(s.obj, Carta))
    carta = comp.solto(ident)
    assert carta.y < CHAO / 2 and carta.de == "Bia" and not carta.aberta
    rodar(comp, 3.0)
    assert carta.no_chao and carta.y == pytest.approx(CHAO - carta.meia_h)
    assert comp.ultima_fala.gatilho == "carta_chegou" and "Bia" in comp.locutor.prep.letras
    s = comp._soltos[ident]
    assert s.fica and not s.do_menu
    assert [i["tipo"] for i in carta.conteudo] == ["papel"]


def test_abrir_a_carta_recebida_espalha_o_que_tem(comp):
    comp.chegou_carta("Bia", [{"tipo": "papel", "texto": "Oi!"}])
    cid = next(i for i, s in comp._soltos.items() if isinstance(s.obj, Carta))
    rodar(comp, 3.0)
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


def test_chegadas_tem_limite(comp):
    for _ in range(4):
        assert comp.chegou_carta("x", [{"tipo": "papel", "texto": ""}])
    assert not comp.chegou_carta("x", [{"tipo": "papel", "texto": ""}])


# ------------------------------------------------------------------ caixa
def caixa_aberta(c, x=900):
    ident = do_menu(c, "caixa", x, CHAO - 100)
    rodar(c, 2.0)
    c.clicar_solto(ident, x, CHAO - 20)
    rodar(c, 1.0)
    assert c.solto(ident).aberta
    return ident


def test_caixa_no_inventario_e_aceita_tudo(comp):
    c = caixa_aberta(comp)
    caixa = comp.solto(c)
    for nome in ("bola", "livro", "skate", "tinta"):
        o = comp.pegar_do_menu(nome, caixa.x, caixa.y - 10)
        comp.soltar_solto(o, caixa.x, caixa.y - 10)
        assert comp.solto(o) is None, nome
    assert [i["tipo"] for i in caixa.conteudo] == ["bola", "livro", "skate", "tinta"]
    assert {"bola", "livro", "skate", "tinta", "caixa"} <= comp.nomes_fora()


def test_carta_com_papel_entra_na_caixa(comp):
    ca = carta_aberta(comp, x=400)
    carta = comp.solto(ca)
    p = comp.pegar_do_menu("papel", carta.x, carta.y)
    comp.escrever_papel(p, "oi")
    comp.soltar_solto(p, carta.x, carta.y)
    cx = caixa_aberta(comp)
    caixa = comp.solto(cx)
    comp.apertar_solto(ca, carta.x, carta.y)
    comp.mover_solto(ca, caixa.x, caixa.y - 30)
    comp.mover_solto(ca, caixa.x, caixa.y - 10)
    comp.soltar_solto(ca, caixa.x, caixa.y - 10)
    assert comp.solto(ca) is None
    assert caixa.conteudo[0]["tipo"] == "carta" and caixa.conteudo[0]["objetos"][0]["texto"] == "oi"
    assert {"carta", "papel"} <= comp.nomes_fora()      # o papel dentro da carta dentro da caixa
    corpo = correio.para_envio(comp.enviar_carta(cx), "caixa")
    assert corpo["tipo"] == "caixa"
    assert corpo["objetos"] == [{"tipo": "carta", "objetos": [{"tipo": "papel", "texto": "oi"}]}]


def test_bola_jogada_cai_na_caixa_aberta(comp):
    c = caixa_aberta(comp)
    caixa = comp.solto(c)
    b = do_menu(comp, "bola", caixa.x, caixa.y - 300)
    rodar(comp, 2.0)
    assert comp.solto(b) is None and caixa.conteudo[0]["tipo"] == "bola"


def test_caixa_nao_entra_em_caixa(comp):
    c = caixa_aberta(comp)
    caixa = comp.solto(c)
    assert not correio.cabe_em("caixa", "caixa") and not correio.cabe_em("carta", "bola")
    assert correio.cabe_em("carta", "papel") and correio.cabe_em("caixa", "carta")
    assert caixa.conteudo == []


def test_caixa_chega_cai_e_abrindo_espalha(comp):
    comp.locutor.calar()
    assert comp.chegou_carta("Bia", [{"tipo": "bola"}, {"tipo": "papel", "texto": "Oi!"},
                                     {"tipo": "carta", "objetos": [{"tipo": "papel", "texto": "dentro"}]}],
                             "caixa")
    ident = next(i for i, s in comp._soltos.items() if isinstance(s.obj, CaixaPapelao))
    caixa = comp.solto(ident)
    rodar(comp, 3.0)
    assert caixa.no_chao and comp.ultima_fala.gatilho == "caixa_chegou"
    comp.clicar_solto(ident, caixa.x, caixa.y)
    rodar(comp, 1.0)
    tipos = sorted(type(s.obj).__name__ for s in comp._soltos.values() if s.obj is not caixa)
    assert tipos == ["Bola", "Carta", "Papel"]
    carta = next(s.obj for s in comp._soltos.values() if isinstance(s.obj, Carta))
    assert carta.de == "Bia" and carta.conteudo == [{"tipo": "papel", "texto": "dentro"}]
    rodar(comp, 5.0)
    assert comp.solto(ident) is None                     # aberta e vazia: some


def test_bomba_que_chega_voa_e_estoura_pela_tela(comp):
    comp.chegou_carta("Bia", [{"tipo": "tinta", "cor": 2}], "caixa")
    ident = next(i for i, s in comp._soltos.items() if isinstance(s.obj, CaixaPapelao))
    rodar(comp, 3.0)
    caixa = comp.solto(ident)
    comp.clicar_solto(ident, caixa.x, caixa.y)
    rodar(comp, 0.1)
    bomba = next(s.obj for s in comp._soltos.values() if isinstance(s.obj, BombaTinta))
    assert bomba.voando
    antes = len(comp.manchas.lista())
    rodar(comp, 2.0)
    assert bomba.estourou and len(comp.manchas.lista()) == antes + 1


def test_tipo_de_envio_de_versao_antiga_e_carta():
    assert correio.conferir_tipo({"objetos": []}) == "carta"
    assert correio.conferir_tipo({"tipo": "foguete"}) == "carta"
    assert correio.conferir_tipo({"tipo": "aviao"}) == "aviao"


# ------------------------------------------------------------------ aviãozinho
def test_papel_vira_aviao_e_vai_pela_borda(comp):
    p = do_menu(comp, "papel", 300, CHAO - 100)
    rodar(comp, 2.0)
    comp.escrever_papel(p, "voa!")
    assert comp.mandar_aviao(p, "abc", "Bia")
    assert comp.solto(p) is None and "papel" not in comp.nomes_fora()
    enviado = []
    for _ in range(round(12 / DT)):
        comp.tick(DT, None)
        enviado += comp.consumir_envios()
        if enviado:
            break
    assert enviado == [("abc", "aviao", [{"tipo": "papel", "texto": "voa!"}], "Bia")]
    assert not any(isinstance(s.obj, Aviao) and not s.sumindo for s in comp._soltos.values())


def test_aviao_que_chega_entra_pela_borda_e_vira_papel(comp):
    comp.locutor.calar()
    assert comp.chegou_carta("Bia", [{"tipo": "papel", "texto": "oi de longe"}], "aviao")
    ident = next(i for i, s in comp._soltos.items() if isinstance(s.obj, Aviao))
    av = comp.solto(ident)
    assert av.x < AREA[0] or av.x > AREA[0] + AREA[2]     # nasce fora da tela
    rodar(comp, 1.0)
    assert AREA[0] <= av.x <= AREA[0] + AREA[2]
    for _ in range(round(30 / DT)):
        comp.tick(DT, None)
        if av.pousou:
            break
    assert av.pousou
    comp.clicar_solto(ident, av.x, av.y)
    assert comp.solto(ident) is None
    pid, tipo = comp.consumir_pedido_menu()
    papel = comp.solto(pid)
    assert tipo == "escrever" and isinstance(papel, Papel)
    assert papel.texto == "oi de longe" and papel.de == "Bia"


# ------------------------------------------------------------------ estado na rede
def test_anuncio_leva_o_estado():
    a = ler_anuncio(montar_anuncio("abc123def456", "Ana", "PC", 5000, estado="dormindo"))
    assert a["estado"] == "dormindo"
    a = ler_anuncio(montar_anuncio("abc123def456", "Ana", "PC", 5000, estado="hackeando"))
    assert a["estado"] == ""


def test_blip_comenta_quando_outro_vai_dormir(comp, monkeypatch):
    monkeypatch.setattr("blip_desktop.vizinhos.ESTADO_FALA_CHANCE", 1.0)
    comp.definir_rede([("a1", "Ana", "")])
    rodar(comp, 3.0)
    comp.locutor.calar()
    comp.definir_rede([("a1", "Ana", "dormindo")])
    for _ in range(round(3 / DT)):                        # fala quando ele fica livre
        comp.tick(DT, None)
        if comp.ultima_fala.gatilho == "rede_dormindo":
            break
    assert comp.ultima_fala.gatilho == "rede_dormindo" and "Ana" in comp.locutor.prep.letras


def test_outro_dancando_ele_danca_junto(comp, monkeypatch):
    monkeypatch.setattr("blip_desktop.vizinhos.ESTADO_FALA_CHANCE", 1.0)
    comp.definir_rede([("a1", "João", "")])
    rodar(comp, 3.0)
    comp.locutor.calar()
    comp.definir_rede([("a1", "João", "dancando")])
    vistos = set()
    for _ in range(round(20 / DT)):
        comp.tick(DT, None)
        vistos.add(comp.diretora.ativa)
    assert Evento.DANCAR in vistos


def test_estado_dele_para_o_anuncio(comp):
    assert comp.estado_rede == ""
    comp._sono = "dormindo"
    assert comp.estado_rede == "dormindo"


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
    f = comp.ultima_fala
    assert f.gatilho == "spotify" and f.texto.startswith("~") and comp._fala_pensa


def test_clique_no_papel_abre_o_balao(comp):
    p = do_menu(comp, "papel", 300, CHAO - 300)
    rodar(comp, 3.0)
    o = comp.solto(p)
    comp.apertar_solto(p, o.x, o.y)
    comp.soltar_solto(p, o.x, o.y)                       # clique sem arrastar
    assert comp.consumir_pedido_menu() == (p, "escrever")


def test_papel_jogado_cai_dentro_da_carta_aberta(comp):
    c = carta_aberta(comp)
    carta = comp.solto(c)
    p = do_menu(comp, "papel", carta.x, carta.y - 300)   # solto lá em cima: cai sozinho
    rodar(comp, 4.0)
    assert comp.solto(p) is None
    assert [i["tipo"] for i in carta.conteudo] == ["papel"]


def test_papel_que_sai_da_carta_nao_volta_sozinho(comp):
    c = carta_aberta(comp)
    carta = comp.solto(c)
    p = do_menu(comp, "papel", carta.x, carta.y - 300)
    rodar(comp, 4.0)
    comp.esvaziar_carta(c)
    rodar(comp, 3.0)
    assert carta.conteudo == []


# ------------------------------------------------------------ rabisco no correio
def test_rabisco_ida_e_volta_e_na_carta():
    pts = rabisco.riscar(rabisco.VAZIO, (1, 1), (9, 9), 3)
    corpo = correio.para_envio([{"tipo": "rabisco", "pontos": pts}], "carta")
    assert correio.conferir_carta(corpo) == [{"tipo": "rabisco", "pontos": pts}]
    assert correio.cabe_em("carta", "rabisco") and correio.cabe_em("caixa", "rabisco")
    assert not correio.cabe_em("carta", "bola")


def test_rabisco_malformado_chega_em_branco():
    for ruim in ("9" * 1536, "0", 7, None):
        assert correio.conferir_item({"tipo": "rabisco", "pontos": ruim}) == {"tipo": "rabisco", "pontos": rabisco.VAZIO}


def test_carta_dentro_da_caixa_leva_rabisco():
    pts = rabisco.riscar(rabisco.VAZIO, (0, 0), (3, 0), 1)
    carta = {"tipo": "carta", "objetos": [{"tipo": "rabisco", "pontos": pts}, {"tipo": "bola"}]}
    assert correio.conferir_item(carta) == {"tipo": "carta", "objetos": [{"tipo": "rabisco", "pontos": pts}]}


# ------------------------------------------------------------ presente pela rede
def test_presente_viaja_so_na_caixa():
    c = correio.para_envio([], "caixa", presente=6)
    assert c["presente"] == {"estampa": 2} and correio.conferir_presente(c) == 2
    assert "presente" not in correio.para_envio([], "carta", presente=1)
    assert correio.para_envio([{"tipo": "bola"}], "caixa") == {"v": 1, "tipo": "caixa", "objetos": [{"tipo": "bola"}]}


def test_conferir_presente_estranho():
    for p in (None, 3, "x", {"estampa": True}, {"estampa": "1"}, {}):
        assert correio.conferir_presente({"tipo": "caixa", "objetos": [], "presente": p}) is None
    assert correio.conferir_presente({"tipo": "carta", "objetos": [], "presente": {"estampa": 1}}) is None
    assert correio.conferir_presente("nada") is None


def test_rede_leva_presente_e_blip_antigo_ignora():
    dados = montar_carta("id1", [{"tipo": "bola"}], "caixa", presente=3)
    assert ler_carta(dados) == ("id1", [{"tipo": "bola"}], "caixa", 3)
    assert ler_carta(montar_carta("id1", [], "carta")) == ("id1", [], "carta", None)
    d = json.loads(dados)                     # Blip antigo: só lê "objetos" e "tipo"
    assert correio.conferir_carta(d) == [{"tipo": "bola"}] and correio.conferir_tipo(d) == "caixa"


def test_criar_rabisco_que_chegou():
    from blip_desktop.aderecos import Rabisco
    pts = rabisco.riscar(rabisco.VAZIO, (2, 2), (4, 2), 5)
    r = correio.criar({"tipo": "rabisco", "pontos": pts, "_de": "Ana"}, 10, 10, 1, 1, (0, 0, 100, 100))
    assert isinstance(r, Rabisco) and r.pontos == pts and r.de == "Ana"
    assert correio.do_objeto(r) == {"tipo": "rabisco", "pontos": pts}


# ------------------------------------------------------------ comportamento: rabisco e presente
def test_papel_de_presente_embrulha_caixa_fechada(comp):
    cx = do_menu(comp, "caixa", 800, 900)
    rodar(comp, 2)
    e = comp.pegar_do_menu("embrulho", 800, 700)
    assert comp._soltos[e].obj.estampa in range(4)
    comp.soltar_solto(e, 800, 700)
    rodar(comp, 3)
    caixa = comp._soltos[cx].obj
    assert caixa.embrulho is not None
    assert e not in comp._soltos or comp._soltos[e].sumindo
    assert "embrulho" not in comp.nomes_fora()


def test_papel_de_presente_em_caixa_aberta_so_cai(comp):
    cx = do_menu(comp, "caixa", 800, 900)
    rodar(comp, 2)
    caixa = comp._soltos[cx].obj
    comp.clicar_solto(cx, caixa.x, caixa.y)
    rodar(comp, 1)
    assert caixa.aberta
    e = comp.pegar_do_menu("embrulho", 800, 700)
    comp.soltar_solto(e, 800, 700)
    rodar(comp, 3)
    assert caixa.embrulho is None and not comp._soltos[e].sumindo


def test_rabiscar_so_o_daqui(comp):
    r = do_menu(comp, "rabisco", 600, 900)
    pts = rabisco.riscar(rabisco.VAZIO, (0, 0), (5, 5), 1)
    comp.rabiscar(r, pts)
    assert comp._soltos[r].obj.pontos == pts and comp.info_solto(r)["pontos"] == pts
    comp.rabiscar(r, "lixo")
    assert comp._soltos[r].obj.pontos == rabisco.VAZIO
    comp.rabiscar(r, pts)
    comp._soltos[r].obj.de = "Ana"
    comp.rabiscar(r, rabisco.VAZIO)
    assert comp._soltos[r].obj.pontos == pts


def test_rabisco_pede_balao_de_rabiscar(comp):
    r = do_menu(comp, "rabisco", 600, 900)
    rodar(comp, 2)
    comp.botao_direito_solto(r)
    assert comp.consumir_pedido_menu() == (r, "rabiscar")


def test_presente_chega_embrulhado(comp):
    assert comp.chegou_carta("Ana", [{"tipo": "bola"}], "caixa", presente=2)
    ident, s = next((i, s) for i, s in comp._soltos.items() if isinstance(s.obj, CaixaPapelao))
    assert s.obj.embrulho == 2 and comp.embrulho_de(ident) == 2 and comp.info_solto(ident)["embrulho"] == 2
    rodar(comp, 3)
    comp.clicar_solto(ident, s.obj.x, s.obj.y)
    rodar(comp, 1)
    assert s.obj.embrulho is None and not s.obj.aberta and comp.embrulho_de(ident) is None


def test_falas_de_rede_novas_existem():
    falas = carregar_falas(os.path.join(RAIZ, "falas_desktop.md"))
    for g in ("rabisco_chegou", "rabisco_visto", "presente_chegou", "presente_rasgou", "presente_embrulhou"):
        assert sum(1 for f in falas if f.gatilho == g) >= 3, g


def test_presente_nao_esvazia_sem_rasgar(comp):
    assert comp.chegou_carta("Ana", [{"tipo": "bola"}], "caixa", presente=1)
    ident, s = next((i, s) for i, s in comp._soltos.items() if isinstance(s.obj, CaixaPapelao))
    comp.esvaziar_carta(ident)
    assert s.obj.conteudo == [{"tipo": "bola"}]


# ------------------------------------------------------------ chapéu na rede
def test_anuncio_leva_chapeu():
    d = ler_anuncio(montar_anuncio("abc12345", "Ana", "PC", 5000, chapeu="touca"))
    assert d["chapeu"] == "touca"
    assert ler_anuncio(montar_anuncio("abc12345", "Ana", "PC", 5000))["chapeu"] == ""


def test_anuncio_chapeu_lixo_ignorado():
    bruto = json.loads(montar_anuncio("abc12345", "Ana", "PC", 5000))
    bruto["chapeu"] = "X" * 300
    assert ler_anuncio(json.dumps(bruto).encode())["chapeu"] == ""


def test_anuncio_nao_manda_chapeu_invalido():
    assert "chapeu" not in json.loads(montar_anuncio("abc12345", "Ana", "PC", 5000, chapeu="Ab c"))


def _novo_rede(monkeypatch):
    c = Comportamento(AREA, 64, Banco(carregar_falas(os.path.join(RAIZ, "falas_desktop.md"))), random.Random(3))
    c.diretor.tick = lambda agora, ctx: None
    ditos = []
    monkeypatch.setattr(c, "_fala_rede", lambda g, **v: ditos.append(g))
    c._rng.random = lambda: 0.0
    rodar(c, 12)
    return c, ditos


def test_pista_do_chapeu_que_nao_tem(monkeypatch):
    c, ditos = _novo_rede(monkeypatch)
    c.definir_rede([("p1", "Ana", "", "")]); rodar(c, 1)
    c.definir_rede([("p1", "Ana", "", "gorro_natal")])
    assert ditos[-1] == "pista_gorro_natal"


def test_uma_pista_por_dia_por_chapeu(monkeypatch):
    c, ditos = _novo_rede(monkeypatch)
    for chapeu in ("gorro_natal", "", "gorro_natal", "", "gorro_natal"):
        c.definir_rede([("p1", "Ana", "", chapeu)]); rodar(c, 400)
    assert ditos.count("pista_gorro_natal") == 1


def test_chapeu_desconhecido_e_igual(monkeypatch):
    c, ditos = _novo_rede(monkeypatch)
    c.colecao.ganhar("touca")
    c.definir_rede([("p1", "Ana", "", "cartola")]); rodar(c, 400)
    c.definir_rede([("p1", "Ana", "", "touca")])
    assert ditos[-2:] == ["rede_chapeu_novo", "rede_chapeu_igual"]


def test_par_antigo_de_tres_valores_continua_valendo(monkeypatch):
    c, ditos = _novo_rede(monkeypatch)
    c.definir_rede([("p1", "Ana", "dormindo")])
    assert c.pares_rede == [("p1", "Ana")]


def test_chapeu_rede_so_na_cabeca_ou_mao(comp):
    assert comp.chapeu_rede == ""
    comp.chapeu.modelo, comp.chapeu.lugar = "touca", "cabeca"
    assert comp.chapeu_rede == "touca"
    comp.chapeu.lugar = "mao"
    assert comp.chapeu_rede == "touca"
    comp.chapeu.lugar = "fora"
    assert comp.chapeu_rede == ""


def test_vizinho_trocando_de_chapeu_comenta_so_uma_vez(monkeypatch):
    c, ditos = _novo_rede(monkeypatch)
    c.definir_rede([("p1", "Ana", "", "")]); rodar(c, 1)
    antes = len(ditos)
    for chapeu in ("gorro_natal", "touca", "coroa", "cartola", "bone_cutuque"):
        c.definir_rede([("p1", "Ana", "", chapeu)]); rodar(c, 1)
    assert len(ditos) - antes == 1


def test_pista_volta_em_outro_dia(monkeypatch):
    c, ditos = _novo_rede(monkeypatch)
    c.definir_rede([("p1", "Ana", "", "gorro_natal")]); rodar(c, 400)
    c.definir_rede([("p1", "Ana", "", "")])
    c.dia += 1
    c.definir_rede([("p1", "Ana", "", "gorro_natal")])
    assert ditos.count("pista_gorro_natal") == 2


@pytest.mark.parametrize("lixo", [None, 7, "X" * 300, ["touca"], "Ab c"])
def test_chapeu_malformado_na_tupla_e_ignorado(monkeypatch, lixo):
    c, ditos = _novo_rede(monkeypatch)
    c.definir_rede([("p1", "Ana", "", lixo)])
    assert not [d for d in ditos if d.startswith(("pista_", "rede_chapeu"))]


# ------------------------------------------------------------------ fila de avisos para o app
def test_avisos_junta_envios_e_pedido_de_balao_numa_fila(comp):
    assert comp.avisos() == []
    c = do_menu(comp, "carta", 800, CHAO - 100)
    comp.botao_direito_solto(c)
    comp.postagem.pronto("abc", "aviao", [{"tipo": "papel", "texto": "oi"}], "Bia")
    assert comp.avisos() == [("envio", "abc", "aviao", [{"tipo": "papel", "texto": "oi"}], "Bia"),
                             ("menu", c, "destinos")]
    assert comp.avisos() == []                            # a fila esvazia ao ler


def test_avisos_pedido_de_nome_vem_sem_objeto(comp):
    comp.pedir_nome_agora()
    assert ("menu", None, "nome") in comp.avisos()
