import os
import random

import pytest

from blip_desktop.animacao import Gesto
from blip_desktop.cenas import CENAS
from blip_desktop.comportamento import Comportamento
from blip_desktop.diretor import Evento
from blip_desktop.falas import Banco, carregar_falas
from blip_desktop.rosto import Humor
from blip_desktop.tela_win import InfoJanela

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DT = 1 / 60


@pytest.fixture(scope="module")
def falas():
    return carregar_falas(os.path.join(RAIZ, "falas_desktop.md"))


def ator(falas, quieto=True, seed=1):
    c = Comportamento((0, 0, 1920, 1040), 64, Banco(falas, random.Random(seed)), random.Random(seed))
    if quieto:
        c.diretor.tick = lambda agora, ctx: None          # só a cena do teste
    for _ in range(round(10 / DT)):                       # abertura e o oi somem
        c.tick(DT, None)
    for _ in range(round(3 / DT)):                        # o "Olá. Sou o Blip…" passa dos 10 s
        if not c.locutor.ativo:
            break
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


def _termina(c):
    for _ in range(round(45 / DT)):                      # esconder/espiar ficam até 30 s fora
        c.tick(DT, None)
        if c.diretora.ativa is None:
            break
    assert c.diretora.ativa is None
    rodar(c, 2.5)
    assert c.livre
    assert c.animador.gesto_ativo == Gesto.NENHUM
    assert c.animador.humor_alvo == Humor.NORMAL


def _todas_ocasioes():
    from blip_desktop.ocasioes import APPS, ROTINA, SINAIS
    return [*APPS.values(), *(s.ocasiao for s in SINAIS.values()), *(f.ocasiao for f in ROTINA)]


# mudas de propósito (ritmo.py): o reencontro fala só 1 em 3; o espreguiçar junto, nunca
CALADAS = {"voltou_pausa", "muito_foco"}


@pytest.mark.parametrize("oc", _todas_ocasioes(), ids=lambda o: o.chave)
def test_cada_ocasiao_termina_e_fala(falas, oc):
    c = ator(falas)
    c.ocasiao = oc
    assert c.livre and c.encenar(Evento.OCASIAO)
    fala = None
    for _ in range(round(45 / DT)):
        c.tick(DT, None)
        if c.ultima_fala is not None and c.ultima_fala.gatilho == oc.gatilho:
            fala = c.ultima_fala
        if c.diretora.ativa is None:
            break
    assert fala is not None or oc.chave in CALADAS, "a ocasião tem que falar"
    assert c.diretora.ativa is None
    rodar(c, 2.5)
    assert c.livre and c._mao is None
    assert c.animador.gesto_ativo == Gesto.NENHUM
    assert c.animador.humor_alvo == Humor.NORMAL


@pytest.mark.parametrize("ev", sorted((e for e in CENAS if e not in (Evento.OCASIAO, Evento.ATUALIZAR)),
                                key=lambda e: e.name),
                         ids=lambda e: e.name)
def test_cada_cena_termina(falas, ev):
    c = ator(falas)
    assert c.livre and c.encenar(ev)
    for _ in range(round(45 / DT)):                      # esconder/espiar ficam até 30 s fora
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
               Evento.DANCAR, Evento.ASSOBIAR, Evento.CANTAROLAR, Evento.TRAMAR,
               Evento.PENSAMENTO):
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



# ------------------------------------------------------------------ tela
def win(hwnd=11, rect=(400.0, 500.0, 900.0, 400.0), classe="Notepad"):
    return InfoJanela(hwnd, rect, False, False, classe)


def rodar_tela(c, s, ativa, apoio=None, mouse=None, ver=None):
    """Como o app: lê a tela a cada 100 ms e roda os quadros."""
    for i in range(round(s / DT)):
        if i % 6 == 0:
            c.definir_janela_ativa(ativa)
            if c.mundo.apoio is not None and (ativa is None or ativa.hwnd != c.mundo.apoio):
                c.definir_janela_apoio(apoio)
        c.tick(DT, mouse)
        if ver is not None:
            ver(c)


def sentar(c, w):
    c.definir_janela_ativa(w)
    assert c._contexto().tem_janela
    assert c.encenar(Evento.SENTAR_JANELA)
    for _ in range(round(20 / DT)):
        rodar_tela(c, DT, w)
        if c.mundo.estado == "janela":
            return
    raise AssertionError(c.mundo.estado)


def test_sentar_e_descer_ao_trocar_de_janela(falas):
    c = ator(falas)
    w = win()
    sentar(c, w)
    assert c.mundo.y == pytest.approx(500) and c.mundo.apoio == 11
    assert not c._contexto().tem_janela                  # já está nela
    rodar_tela(c, 2.0, w)
    assert c.mundo.estado == "janela"
    outra = win(12, (100.0, 100.0, 600.0, 300.0))
    rodar_tela(c, 2.5, outra, apoio=w)
    assert c.mundo.estado == "janela"                    # menos de 3 s: fica
    rodar_tela(c, 3.0, outra, apoio=w)
    assert c.mundo.estado == "chao" and c.mundo.y == pytest.approx(1040)


def test_janela_se_move_e_ele_vai_junto(falas):
    c = ator(falas)
    w = win()
    sentar(c, w)
    x = c.mundo.x
    rodar_tela(c, 0.5, win(rect=(450.0, 480.0, 900.0, 400.0)))
    assert c.mundo.estado == "janela"
    assert c.mundo.y == pytest.approx(480) and c.mundo.x == pytest.approx(x + 50, abs=2)


def test_janela_fecha_ele_cai(falas):
    c = ator(falas)
    w = win()
    sentar(c, w)
    c.locutor.calar()
    vistos = set()
    rodar_tela(c, 3.0, None, apoio=None, ver=lambda c: vistos.add(c.animador.humor_alvo))
    assert c.mundo.estado == "chao"
    assert c.ultima_fala is not None and c.ultima_fala.gatilho == "janela_sumiu"
    assert Humor.SURPRESO in vistos


def test_maximizar_a_janela_derruba(falas):
    c = ator(falas)
    w = win()
    sentar(c, w)
    rodar_tela(c, 3.0, InfoJanela(11, (0.0, 0.0, 1920.0, 1040.0), True, False, "Notepad"))
    assert c.mundo.estado == "chao"


def _cacar(falas, seed, mexer_em=None):
    c = ator(falas, seed=seed)
    alvo = (c.mundo.x + 150.0, 1040.0 - 60.0)
    rodar(c, 3.5, alvo)
    assert c._contexto().cursor_cacavel
    assert c.encenar(Evento.CACAR_CURSOR)
    vistos, t, mouse = set(), 0.0, alvo
    while c.diretora.ativa is not None and t < 25:
        if mexer_em is not None and t >= mexer_em:
            mouse = (alvo[0] + 90.0, alvo[1] - 50.0)
        c.tick(DT, mouse)
        vistos.add(c.animador.humor_alvo)
        t += DT
    return c, vistos, t


def test_cacar_cursor_pega_e_escapa(falas):
    c, vistos, t = _cacar(falas, 1)
    assert c.diretora.ativa is None and t < 25
    assert c.ultima_fala.gatilho == "cursor_pegou" and Humor.ORGULHOSO in vistos
    assert Humor.TRAMANDO in vistos
    c, vistos, t = _cacar(falas, 2, mexer_em=1.0)
    assert c.diretora.ativa is None
    assert c.ultima_fala.gatilho == "cursor_escapou" and Humor.PEGO in vistos


def test_cursor_cacavel_so_parado_perto_e_embaixo(falas):
    c = ator(falas)
    perto = (c.mundo.x + 150.0, 1000.0)
    rodar(c, 0.2, (100.0, 100.0))
    rodar(c, 1.0, perto)
    assert not c._contexto().cursor_cacavel               # parado há pouco
    rodar(c, 3.0, perto)
    assert c._contexto().cursor_cacavel
    rodar(c, 3.5, (c.mundo.x + 600.0, 1000.0))
    assert not c._contexto().cursor_cacavel               # longe
    rodar(c, 3.5, (c.mundo.x + 100.0, 200.0))
    assert not c._contexto().cursor_cacavel               # lá em cima


def test_espiar_e_chamar_de_volta(falas):
    c = ator(falas)
    assert c.encenar(Evento.ESPIAR_BORDA)
    rodar(c, 0.5)
    for _ in range(round(15 / DT)):
        if c.mundo.sumido:
            break
        c.tick(DT, None)
    assert c.mundo.sumido and c.tick(DT, None).escondido
    for _ in range(round(35 / DT)):
        c.tick(DT, None)
        if 0.4 < c.mundo.sumir_valor < 0.6 and abs(c.mundo.sumir_valor - 0.5) < 0.02:
            break
    assert c.diretora.ativa == Evento.ESPIAR_BORDA and not c.mundo.sumido
    x, y, w, h = c.cabeca()
    borda_dir = c.mundo.x > 960
    px = x + w * (0.25 if borda_dir else 0.75)
    assert c.acerta(px, y + h / 2)
    c.apertar(px, y + h / 2)
    c.soltar_botao(px, y + h / 2)
    assert c.diretora.ativa is None
    assert c.ultima_fala.gatilho == "chamado"
    rodar(c, 1.5)
    assert c.mundo.sumir_valor < 0.05 and not c.tick(DT, None).escondido


def test_esconder_na_barra_e_voltar(falas):
    c = ator(falas)
    assert c.encenar(Evento.ESCONDER_BARRA)
    sumiu = False
    for _ in range(round(30 / DT)):
        s = c.tick(DT, None)
        sumiu |= s.escondido
        if c.diretora.ativa is None:
            break
    assert sumiu and c.diretora.ativa is None
    assert c.mundo.sumir_valor < 0.08 and not s.escondido


def test_tela_cheia_esconde_e_pausa_diretor(falas):
    c = ator(falas, quieto=False)
    chamadas = []
    original = c.diretor.tick
    c.diretor.tick = lambda agora, ctx: chamadas.append(agora) or original(agora, ctx)
    cheia = InfoJanela(20, c.monitor, False, False, "UnityWndClass")
    rodar_tela(c, 2.0, cheia)
    assert c.tick(DT, None).escondido
    n = len(chamadas)
    rodar_tela(c, 30.0, cheia)
    assert len(chamadas) == n and c.diretora.ativa is None
    assert not c.dizer("papo") and not c.locutor.ativo
    rodar_tela(c, 4.0, win())
    s = c.tick(DT, None)
    assert not s.escondido and c.mundo.sumir_valor < 0.05
    rodar_tela(c, 25.0, None)
    assert len(chamadas) > n                              # o diretor voltou


def test_voa_de_helice_ate_janela_alta(falas):
    c = ator(falas)
    w = win()                                            # topo a 540 px do chão: hélice
    c.definir_janela_ativa(w)
    assert c.encenar(Evento.SENTAR_JANELA)
    helice = False
    for _ in range(round(20 / DT)):
        c.definir_janela_ativa(w)
        s = c.tick(DT, None)
        helice |= s.quadro.helice > 0
        if c.mundo.estado == "janela":
            break
    assert helice and c.mundo.estado == "janela"
    s = c.tick(DT, None)
    assert s.quadro.helice == 0


@pytest.mark.parametrize("seed", range(8))
def test_passeio_voando_cruza_a_tela_e_pousa(falas, seed):
    c = ator(falas, seed=seed)
    assert c.encenar(Evento.PASSEIO_VOANDO)
    xs, no_ar = [], False
    for _ in range(round(60 / DT)):
        c.tick(DT, None)
        if c.mundo.estado == "helice":
            no_ar = True
            xs.append(c.mundo.x)
        if c.diretora.ativa is None:
            break
    assert c.diretora.ativa is None and no_ar
    assert max(xs) - min(xs) > 0.25 * 1920 * 0.8          # atravessou boa parte da tela
    rodar(c, 3.0)
    assert c.mundo.estado in ("chao", "janela") and not c.mundo.no_ar and c.livre


@pytest.mark.parametrize("seed", range(6))
def test_voo_curto_decola_e_pousa_longe(falas, seed):
    c = ator(falas, seed=seed)
    x0 = c.mundo.x
    assert c.encenar(Evento.VOO_CURTO)
    no_ar, xs = False, []
    for _ in range(round(20 / DT)):
        c.tick(DT, None)
        if c.mundo.estado == "helice":
            no_ar = True
            xs.append(c.mundo.x)
        if c.diretora.ativa is None:
            break
    assert c.diretora.ativa is None and no_ar
    assert max(abs(x - x0) for x in xs) > 2 * 64
    rodar(c, 3.0)
    assert c.mundo.estado in ("chao", "janela") and not c.mundo.no_ar and c.livre


@pytest.mark.parametrize("ativa", [None, InfoJanela(7, (0, 0, 1920, 1040), True, False, "Chrome_WidgetWin_1", False, "chrome.exe")])
def test_passeio_voando_sobe_com_janela_maximizada_ou_sem_janela(falas, ativa):
    """O app lê a janela ativa a cada 100 ms; maximizada ou área de trabalho não derrubam o voo."""
    c = ator(falas)
    c.monitor = (0, 0, 1920, 1080)
    c.definir_janela_ativa(ativa)
    assert c.encenar(Evento.PASSEIO_VOANDO)
    mais_alto, t = 0.0, 0.0
    for _ in range(round(60 / DT)):
        c.tick(DT, None)
        t += DT
        if t >= 0.1:
            t = 0.0
            c.definir_janela_ativa(ativa)
        mais_alto = max(mais_alto, c.mundo.acima_do_chao)
        if c.diretora.ativa is None:
            break
    assert c.diretora.ativa is None
    assert mais_alto > 3 * 64                             # saiu do chão de verdade


def test_clique_no_meio_do_voo_desce_e_nao_fica_pairando(falas):
    c = ator(falas)
    assert c.encenar(Evento.PASSEIO_VOANDO)
    rodar(c, 2.0)
    assert c.mundo.estado == "helice"
    tocar(c)
    rodar(c, 15.0)
    assert c.mundo.estado in ("chao", "janela") and c.livre


def test_passeio_voando_pousa_na_janela_quando_sorteia(falas):
    from blip_desktop.tela_win import InfoJanela
    pousou_em_janela = False
    for seed in range(12):
        c = ator(falas, seed=seed)
        c.monitor = (0, 0, 1920, 1080)
        c.definir_janela_ativa(InfoJanela(5, (400, 300, 900, 500), False, False, "Notepad", False, "notepad.exe"))
        assert c.superficie is not None and c.encenar(Evento.PASSEIO_VOANDO)
        for _ in range(round(60 / DT)):
            c.tick(DT, None)
            if c.diretora.ativa is None:
                break
        pousou_em_janela |= c.mundo.estado == "janela"
        assert c.diretora.ativa is None
    assert pousou_em_janela


def test_buscar_chapeu_desiste_se_o_dono_pega_no_caminho(falas):
    c = ator(falas)
    c.colecao.ganhar("touca"); c.colecao.cena_feita("touca", 0)
    c.vestir_chapeu("touca", pop=False)
    rodar(c, 1)
    x, y, w, h = c.caixa_chapeu()
    c.apertar(x + w / 2, y + h / 2)
    longe = c.mundo.x + 700
    c.mover(longe, 600)
    rodar(c, 0.5)                                         # parado: o chapéu só cai
    c.soltar_botao(longe, 600)
    ident = max(c._soltos)
    for _ in range(round(15 / DT)):
        c.tick(DT, None)
        if c.diretora.ativa == Evento.BUSCAR_CHAPEU:
            break
    assert c.diretora.ativa == Evento.BUSCAR_CHAPEU
    rodar(c, 0.5)
    o = c.solto(ident)
    c.apertar_solto(ident, o.x, o.y)
    c.mover_solto(ident, o.x - 300, o.y - 200)
    rodar(c, 0.5)
    assert c.diretora.ativa != Evento.BUSCAR_CHAPEU and c.chapeu.lugar == "fora"
    c.soltar_solto(ident, o.x - 300, o.y - 200)


# ------------------------------------------------------------------ chapéus novos e trocas
def test_chapeu_novo_cai_na_cabeca(falas):
    c = ator(falas)
    c.colecao.ganhar("touca")
    vistos = set()
    for _ in range(round(10 / DT)):
        c.tick(DT, None)
        vistos.add(c.diretora.ativa)
        if c.chapeu.lugar == "cabeca":
            break
    assert Evento.CHAPEU_NOVO in vistos
    assert c.chapeu.modelo == "touca" and c.colecao.cabeca == "touca" and c.colecao.pendentes == []
    assert c.colecao.dono == ""                               # não muda o chapéu do dono
    c.tick(DT, None)
    assert c.ultima_fala.gatilho == "chapeu_novo_touca"
    rodar(c, 1)
    assert not [s for s in c.tick(DT, None).soltos if s.nome == "chapeu"]


def test_chapeu_novo_cancelado_vai_para_a_cabeca(falas):
    c = ator(falas)
    c.colecao.ganhar("touca")
    for _ in range(round(8 / DT)):                           # (espera a pausa de 15 s)
        c.tick(DT, None)
        if c.diretora.ativa == Evento.CHAPEU_NOVO:
            break
    assert c.diretora.ativa == Evento.CHAPEU_NOVO
    rodar(c, 0.7)                                            # o chapéu já está caindo
    assert c.chapeu.lugar == "fora"
    tocar(c)
    c.tick(DT, None)
    assert c.diretora.ativa != Evento.CHAPEU_NOVO
    assert c.chapeu.modelo == "touca" and c.chapeu.lugar == "cabeca"
    assert c.colecao.pendentes == [] and c.colecao.cabeca == "touca"
    assert not [s for s in c.tick(DT, None).soltos if s.nome == "chapeu"]


def test_coroa_cai_longe_e_ele_vai_buscar(falas):
    c = ator(falas)
    x0 = c.mundo.x
    c.colecao.ganhar("coroa")
    longe = False
    for _ in range(round(15 / DT)):
        s = c.tick(DT, None)
        for o in s.soltos:
            if o.nome == "chapeu" and abs(o.x - x0) >= 64:
                longe = True
        if c.chapeu.lugar == "cabeca":
            break
    assert longe and c.chapeu.modelo == "coroa" and c.colecao.pendentes == []
    assert abs(c.mundo.x - x0) >= 0.5 * 64                    # andou até ela


def test_troca_sozinho_veste_outro_chapeu(falas):
    c = ator(falas)
    for id in ("touca", "coroa"):
        c.colecao.ganhar(id); c.colecao.cena_feita(id, c.dia)
    c.vestir_chapeu("coroa", pop=False)
    assert c.encenar(Evento.TROCAR_CHAPEU)
    for _ in range(round(8 / DT)):
        c.tick(DT, None)
        if c.diretora.ativa is None:
            break
    assert c.diretora.ativa is None
    assert c.chapeu.modelo == "touca" and c.colecao.cabeca == "touca"
    assert c.ultima_fala.gatilho == "chapeu_troca"


def test_troca_so_no_sorteio_com_dois_chapeus(falas):
    c = ator(falas)
    assert Evento.TROCAR_CHAPEU not in c._contexto().permitidos
    c.colecao.ganhar("touca"); c.colecao.ganhar("chapeu_do_futuro")
    c.colecao.cena_feita("touca", 0); c.colecao.cena_feita("chapeu_do_futuro", 0)
    c.vestir_chapeu("touca", pop=False)
    assert Evento.TROCAR_CHAPEU not in c._contexto().permitidos     # o desconhecido não conta
    c.colecao.ganhar("coroa")
    assert Evento.TROCAR_CHAPEU not in c._contexto().permitidos     # o pendente ainda não conta
    c.colecao.pendentes.remove("coroa")
    assert Evento.TROCAR_CHAPEU in c._contexto().permitidos
    c.chapeu.tirar()
    assert Evento.TROCAR_CHAPEU not in c._contexto().permitidos     # sem chapéu: o dono quis assim


def test_troca_no_catalogo_rara_e_uma_por_dia():
    from blip_desktop.diretor import CATALOGO, Categoria
    e = next(e for e in CATALOGO if e.ev == Evento.TROCAR_CHAPEU)
    assert e.cat == Categoria.ATO and e.peso == 3 and e.uma_por_dia
    assert all(e.ev != Evento.CHAPEU_NOVO for e in CATALOGO)


def test_olhar_item_so_com_item_perto(falas):
    c = ator(falas)
    assert Evento.OLHAR_ITEM not in c._contexto().permitidos
    x = c.mundo.x + 2 * c.lado
    ident = c.pegar_do_menu("bola", x, 900)
    c.mover_solto(ident, x, 900)
    c.soltar_solto(ident, x, 900)
    rodar(c, 4)
    assert Evento.OLHAR_ITEM in c._contexto().permitidos
    c.guardar_solto(ident)
    rodar(c, 1)
    longe = c.mundo.x + 6 * c.lado
    ident = c.pegar_do_menu("bola", longe, 900)
    c.mover_solto(ident, longe, 900)
    c.soltar_solto(ident, longe, 900)
    rodar(c, 4)
    assert c.solto(ident).em_repouso
    assert Evento.OLHAR_ITEM not in c._contexto().permitidos


def test_olhar_item_em_foco_olha_a_bola_sem_sair_do_lugar(falas):
    """Bola a 2 lados, 1 h digitando: ele olha a bola de vez em quando, nada de andar nem
    cruzar, e a bola fica onde a pessoa deixou."""
    from blip_desktop.diretor import _ENTRADA
    c = ator(falas, quieto=False, seed=4)
    x = c.mundo.x + 2 * c.lado
    ident = c.pegar_do_menu("bola", x, 900)
    c.mover_solto(ident, x, 900)
    c.soltar_solto(ident, x, 900)
    rodar(c, 4)
    b = c.solto(ident)
    onde, x0 = (b.x, b.y), c.mundo.x
    dt, vistos, olhou = 1 / 20, [], 0
    for _ in range(round(3600 / dt)):
        c.definir_ocioso(2.0)
        c.tick(dt, None)
        a = c.diretora.ativa
        if a is not None and (not vistos or vistos[-1] != a):
            vistos.append(a)
            olhou += a == Evento.OLHAR_ITEM
    assert olhou >= 2, vistos
    assert all(_ENTRADA[e].mov == "fica" for e in vistos if e in _ENTRADA), vistos
    assert c.solto(ident) is b and (b.x, b.y) == onde
    assert c.mundo.x == x0


def test_pdf_le_junto_com_o_livro_e_guarda(falas):
    from blip_desktop.ocasioes import APPS
    c = ator(falas)
    c.ocasiao = APPS["pdf"]
    assert c.encenar(Evento.OCASIAO)
    viu_livro, x0 = False, c.mundo.x
    for _ in range(round(20 / DT)):
        s = c.tick(DT, None)
        viu_livro |= s.mao is not None and s.mao[0] == "livro"
        if c.diretora.ativa is None:
            break
    assert viu_livro and c.diretora.ativa is None
    assert c.mundo.x == x0
    assert c.ultima_fala is not None and c.ultima_fala.gatilho == "app_pdf"
    _termina(c)
