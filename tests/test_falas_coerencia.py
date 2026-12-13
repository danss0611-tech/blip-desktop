"""Fala, cara, ação e ambiente contam a mesma coisa (CLAUDE.md, regra 4.1).

A fala é sorteada só pelo gatilho: não sabe o que está na tela. Estas tabelas guardam o que o
código mostra no momento do `dizer` de cada gatilho e o que, por isso, nenhuma fala dele pode
dizer ou fazer. Quem muda uma cena muda a tabela junto."""
import os
import re

import pytest

from blip_desktop.falas import carregar_falas
from blip_desktop.reacoes import normalizar

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FALAS = os.path.join(RAIZ, "falas_desktop.md")

_MARCA = re.compile(r"\[([^\]:]+)(?::\d+)?\]")

ALEGRES = {"feliz", "comemorando", "coracao", "encantado", "dancando", "animado", "cantarolando"}
ACORDADO = ALEGRES | {"bravo", "atento", "entediado", "orgulhoso", "tramando", "surpreso",
                      "piscadela", "recusando", "pego", "achei", "exclamacao", "pulo"}

# gatilho -> (caras que não podem aparecer, o que o código mostra quando ele é dito)
CARAS_PROIBIDAS = {
    "tonto": (ALEGRES, "o código põe a espiral (Humor.ERRO) + revirar os olhos"),
    "tombou": (ALEGRES, "caído girando: a espiral (Humor.ERRO) até levantar"),
    "troca_rapida": (ALEGRES, "roteiro tonto: confuso, olhando em volta"),
    "volume_max": (ALEGRES, "mãos nos ouvidos, indisposto"),
    "dormir": (ACORDADO, "ele está pegando no sono (já estava sonolento)"),
    "sonho": (ACORDADO | {"sonolento", "bocejo"}, "dormindo: balão de sonho, sem cara"),
    "rotina_noite": ({"bocejo"}, "o roteiro já boceja antes da fala: seria bocejo duplo"),
    "primeira_oi": ({"bravo", "triste", "recusando", "entediado", "sonolento", "bocejo", "indisposto",
                     "murchou"}, "acabou de acordar e acena feliz para a pessoa"),
}

# gatilho (ou prefixo terminado em *) -> [(trecho proibido, por quê)]
AFIRMACOES_FALSAS = {
    "cafe": [("não bebo", "a cena mostra ele bebendo"),
             ("tá frio", "a xícara sai fumegando e ele faz cara de alívio")],
    "bola": [("embaixadinha", "ele chuta a bola pelo chão, nunca faz embaixadinha"),
             ("janela", "a bola não vai para janela nenhuma: ele corre atrás e pega")],
    "chapeu_novo_*": [("tinha alguma coisa", "ele olhou para cima e viu o chapéu cair")],
    "chapeu_caiu": [("o chapéu ficou", "o chapéu é empurrado para cima, sobe mais que ele")],
    "tombou": [("de pé", "parou deitado, de lado ou de ponta-cabeça"),
               ("pousei", "caiu girando, não pousou"),
               ("vou ficar", "levanta sozinho logo depois, no meio da fala")],
    "pendurado_antena": [("ponta-cabeça", "pela antena ele pende de lado, em pé"),
                         ("chapéu", "com chapéu as antenas somem: pendurado pela antena, está sem")],
    "pendurado_pe": [("antena", "pego pela patinha")],
    "rotina_sexta": [("cansado", "ele está dançando enquanto fala")],
    "papo": [("clicou", "papo também sai sozinho, sem ninguém clicar"),
             ("clicando", "papo também sai sozinho, sem ninguém clicar"),
             ("eu não pisco", "o rosto dele pisca"),
             ("queria um chapéu", "ele quase sempre está de chapéu"),
             ("ah, é você", "papo também sai sozinho: vai no cutucado"),
             ("quer alguma coisa", "papo também sai sozinho: vai no cutucado"),
             ("pergunta qualquer", "papo também sai sozinho: vai no cutucado")],
    "noite": [("meia-noite", "a noite dele começa às 22h")],
    "rotina_tarde": [("três da tarde", "sai das 15h às 17h")],
    "rotina_madrugada": [("da manhã", "o número sorteado não bate com o relógio")],
    "primeira_*": [("de novo", "é a primeira vez que ele fala com a pessoa"),
                   ("bom dia", "a primeira vez pode ser a qualquer hora"),
                   ("acordei", "o oi e o comentário vêm depois de ele já ter acordado"),
                   ("janela", "ele não sabe o que está aberto na tela"),
                   ("papel de parede", "ele não sabe o que está na tela")],
    "pensamento": [("mereço um chapéu", "ele quase sempre está de chapéu"),
                   ("nunca foi pra mim", "nas cenas o café é sempre dele")],
}

# ele não lê o que a pessoa faz (CLAUDE.md, regra 2): fala nenhuma afirma que leu ou viu
LEITURA_AFIRMADA = [
    "mas li", "digitou e apagou", "fechou rápido", "eu vi aquela janela", "eu vi. / antes",
    "vou ler por cima", "ler suas pastas", "fechou uma aba", "espiei a lixeira",
    "você usa dois. / eu contei", "eu sei quantas abas", "ver suas abas daqui",
    "tem arquivo sem salvar", "mexi numa pasta", "mexer nas suas pastas", "tanta aba aberta",
    "ele tá digitando",
]

# gatilhos em que ele comenta o PC da pessoa (o que ela faz, não o que fazem com ele)
OLHA_O_PC = ("app_*", "copiou_muito", "caps_lock", "voo", "pousou_longe", "lupa",
             "carta_lida", "aviao_chegou", "spotify", "easter", "papo")

# nesses: constatar o que a pessoa faz é proibido (pode imaginar, perguntar, apostar)
# ("eu li por cima" é a regra dele, não o PC da pessoa)
CONSTATA = re.compile(r"\beu (vi|li(?! por cima)|leio|vigio|anoto|anotei|conto|contei|sei onde)\b"
                      r"|\bt[ôo] (lendo|anotando)\b|\btenho a lista\b|\bj[áa] li\b"
                      r"|\bvi su[as]\b|\beu vejo tudo\b|\bsua cara\b|\bsuas abas\b"
                      r"|\bfingir que não li\b")

# gatilhos em que um número sorteado seria dito como fato sobre o PC da pessoa
SEM_NUMERO = ("app_*", "copiou_muito", "caps_lock")

# em nenhum gatilho: zoar quem a pessoa é ou cobrar produtividade
CONTRA_A_PESSOA = ["você continua igual", "diferente de você", "nada dura com você",
                   "mentiroso", "sabe ler", "só que não", "ou é fuga"]

# xingar o outro Blip (ou o dono dele) é zoar quem alguém é: vale para toda fala com {nome}
# e para as da rede ("Fraco.", "Amador.", "Nerd." já saíram à mão)
CONTRA_OUTRO_BLIP = re.compile(r"\b(fraco|fraca|amador|amadora|nerd|ot[áa]ri[oa]|idiota|burr[oa]"
                               r"|perdedor|perdedora|lerd[oa]|bob[ãa]o|bobona|trouxa|rid[íi]cul[oa]"
                               r"|pat[ée]tic[oa]|in[úu]til|fracassad[oa]|pregui[çc]os[oa])\b")

# voz de tutorial (F5): instrução de mouse é da interface, não do Blip
TUTORIAL = re.compile(r"\bbot[ãa]o direito\b|\bclica (n[oa]|nel[ea]|para|no papel)\b")

# gênero (F6): "o {nome}" vira "no Ana"; {nome} vai sem artigo
ARTIGO_NOME = re.compile(r"\b(o|do|no|pro|pelo|ao)\s+\{nome\}", re.IGNORECASE)

EMOJI = re.compile("[\U0001F000-\U0001FFFF\u2600-\u27BF]")

# personagem ou frase famosa de terceiros (CLAUDE.md, regra 4)
DE_TERCEIROS = ["receio que não posso", "42. sempre 42", "três leis", "29 de agosto",
                "eu voltarei", "preciso de entrada"]


@pytest.fixture(scope="module")
def falas():
    return carregar_falas(FALAS)


def _do_gatilho(falas, chave):
    if chave.endswith("*"):
        return [f for f in falas if f.gatilho.startswith(chave[:-1])]
    return [f for f in falas if f.gatilho == chave]


@pytest.mark.parametrize("gatilho", sorted(CARAS_PROIBIDAS))
def test_cara_da_fala_combina_com_a_cena(falas, gatilho):
    proibidas, porque = CARAS_PROIBIDAS[gatilho]
    ruins = [(f.id, m) for f in _do_gatilho(falas, gatilho)
             for m in map(normalizar, _MARCA.findall(f.texto)) if m in proibidas]
    assert not ruins, f"{gatilho}: {porque}"


@pytest.mark.parametrize("gatilho", sorted(AFIRMACOES_FALSAS))
def test_fala_nao_contradiz_a_cena(falas, gatilho):
    fs = _do_gatilho(falas, gatilho)
    assert fs, gatilho
    ruins = [(f.id, trecho, porque) for f in fs for trecho, porque in AFIRMACOES_FALSAS[gatilho]
             if trecho in " ".join(f.texto.lower().split())]
    assert not ruins


def test_nenhuma_fala_afirma_que_leu(falas):
    textos = {f.id: " ".join(f.texto.lower().replace("|", "").replace("\n", " / ").split())
              for f in falas}
    ruins = [(i, t) for i, txt in textos.items() for t in LEITURA_AFIRMADA if t in txt]
    assert not ruins


def _texto_corrido(f):
    return " ".join(f.texto.lower().replace("|", "").replace("\n", " / ").split())


def test_nao_constata_o_que_a_pessoa_faz(falas):
    """Sobre o PC da pessoa ele imagina, pergunta ou aposta; nunca diz que viu, leu ou anotou."""
    ruins = [(f.id, m.group(0)) for chave in OLHA_O_PC for f in _do_gatilho(falas, chave)
             for m in [CONSTATA.search(_texto_corrido(f))] if m]
    assert not ruins


def test_sem_numero_inventado_sobre_o_pc(falas):
    """'{12-47} abas' é número sorteado dito como fato sobre o que ele não vê."""
    ruins = [f.id for chave in SEM_NUMERO for f in _do_gatilho(falas, chave)
             if "{" in f.texto.lower().replace("nota {", "")]   # "Nota {2-6}" é opinião, vale
    assert not ruins


def test_nao_zoa_quem_a_pessoa_e(falas):
    ruins = [(f.id, t) for f in falas for t in CONTRA_A_PESSOA if t in _texto_corrido(f)]
    assert not ruins


def test_nada_de_terceiros(falas):
    ruins = [(f.id, t) for f in falas for t in DE_TERCEIROS if t in " ".join(f.texto.lower().split())]
    assert not ruins


def test_easter_zangado_tem_cara(falas):
    """O código põe comemorando antes do easter: fala zangada sem marca sai com cara de festa."""
    ruins = [f.id for f in _do_gatilho(falas, "easter")
             if any(t in _texto_corrido(f) for t in ("irritado", "fing", "de mal"))
             and not _MARCA.search(f.texto)]
    assert not ruins


def _linhas(f):
    return {" ".join(_MARCA.sub("", p).lower().split()) for p in re.split(r"[|\n]", f.texto)} - {""}


def test_atualizacao_saindo_e_subindo_nao_repetem(falas):
    """Saem uma logo depois da outra: a mesma linha nas duas soa como disco riscado."""
    saindo = set().union(*map(_linhas, _do_gatilho(falas, "atualizacao_saindo")))
    subindo = set().union(*map(_linhas, _do_gatilho(falas, "atualizacao_subindo")))
    assert not saindo & subindo


def test_cercas_do_arquivo_fecham():
    """Título dentro de bloco aberto quer dizer ``` esquecida: o próximo que editar perde fala."""
    aberto, ruins = False, []
    with open(FALAS, encoding="utf-8") as arq:
        for n, ln in enumerate(arq, 1):
            if ln.strip().startswith("```"):
                aberto = ln.strip() != "```"
            elif ln.startswith("#") and aberto:
                ruins.append(n)
    assert not ruins and not aberto


def test_spotify_nao_julga_o_gosto(falas):
    """Pensamento ao ouvir o Spotify: varia, não julga o gosto (quem a pessoa é) e não tem voz."""
    fs = _do_gatilho(falas, "spotify")
    assert len(fs) >= 6
    assert not [f.id for f in fs if "gosto" in f.texto.lower()]
    assert all(f.texto.startswith("~") and f.texto.endswith("~") for f in fs)
    assert not [f.id for f in fs if _MARCA.search(f.texto)]


def test_fala_de_pensamento_nao_muda_a_cara(falas):
    """Pensamento é sem voz: uma cara no meio dele parece fala."""
    ruins = [f.id for f in falas if f.gatilho in ("pensamento", "sonho") and _MARCA.search(f.texto)]
    assert not ruins


def _da_rede(f):
    return "{nome}" in f.texto or f.gatilho.startswith("rede_")


def test_nao_xinga_outro_blip(falas):
    ruins = [(f.id, m.group(0)) for f in falas if _da_rede(f)
             for m in [CONTRA_OUTRO_BLIP.search(_texto_corrido(f))] if m]
    assert not ruins


def test_sem_voz_de_tutorial(falas):
    ruins = [(f.id, m.group(0)) for f in falas for m in [TUTORIAL.search(_texto_corrido(f))] if m]
    assert not ruins


def test_nome_sem_artigo(falas):
    ruins = [(f.id, m.group(0)) for f in falas for m in [ARTIGO_NOME.search(f.texto)] if m]
    assert not ruins


def test_sem_emoji(falas):
    assert not [f.id for f in falas if EMOJI.search(f.texto)]


# ------------------------------------------------------------------ continuidade (Task 5)
COBRANCA = ["abandon", "esqueceu de mim", "por que sumiu", "fiquei sozinho", "sozinho aqui",
            "me deixou"]
CONTINUIDADE = ("reencontro", "voltou_almoco", "reencontro_dias", "item_chegou", "apego")


def test_nenhuma_fala_cobra_a_pessoa(falas):
    """Recompensa sem cobrança: estranhar pode, cobrar não (plano de continuidade)."""
    ruins = [(f.id, c) for f in falas for c in COBRANCA
             if c in " ".join(f.texto.lower().replace("|", "").split())]
    assert not ruins


@pytest.mark.parametrize("gatilho", CONTINUIDADE)
def test_gatilhos_de_continuidade_tem_falas(falas, gatilho):
    assert len(_do_gatilho(falas, gatilho)) >= 6


def test_apego_sempre_desmentido(falas):
    """O apego tem pelo menos duas partes: a confissão e o desmentido no fim."""
    assert all("|" in f.texto for f in _do_gatilho(falas, "apego"))


def test_reencontro_dias_nao_conta_os_dias(falas):
    """Os dias fora só podem vir do código; ele não conta nem acusa a ausência."""
    assert not [f.id for f in _do_gatilho(falas, "reencontro_dias")
                if re.search(r"\d|\bdias\b|\bsemana", f.texto.lower())]


@pytest.mark.parametrize("gatilho", ("reencontro", "reencontro_dias", "voltou_almoco"))
def test_reencontro_sem_cara_triste_nem_brava(falas, gatilho):
    """A cara é a do vínculo (atento, piscadela, feliz) ou a do almoço: nada de bronca."""
    ruins = [(f.id, m) for f in _do_gatilho(falas, gatilho)
             for m in map(normalizar, _MARCA.findall(f.texto))
             if m in {"triste", "bravo", "murchou", "recusando", "entediado"}]
    assert not ruins


def test_item_chegou_nao_explica_o_item(falas):
    """A descoberta é da pessoa: a fala não ensina o que o item faz."""
    assert not [f.id for f in _do_gatilho(falas, "item_chegou")
                if re.search(r"\b(serve|usa |use |joga|arrasta|clica)", f.texto.lower())]
