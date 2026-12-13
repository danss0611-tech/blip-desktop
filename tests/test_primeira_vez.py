"""A primeira vez (primeira_vez.py e as ligações no Comportamento): a caixa cai uma vez e joga
ele para fora desligado; só liga com o clique (ou a bandeja), nunca sozinho. A projeção vem
com ele ainda desligado (visor apagado, antenas caídas); ele só liga depois que ela recolhe."""
import os
import random

import pytest

from blip_desktop import primeira_vez as pv
from blip_desktop.caixa import Caixa
from blip_desktop.comportamento import Comportamento
from blip_desktop.falas import Banco, carregar_falas
from blip_desktop.primeira_vez import PrimeiraVez
from blip_desktop.rosto import Humor

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DT = 1 / 60


@pytest.fixture(scope="module")
def falas():
    return carregar_falas(os.path.join(RAIZ, "falas_desktop.md"))


def andar(p, s, quieto=False):
    avisos = []
    for _ in range(round(s / DT)):
        avisos += p.passo(DT, quieto=quieto)
    return avisos


# ------------------------------------------------------------------ a máquina, sem Qt
def test_espera_o_momento_antes_de_cair():
    p = PrimeiraVez()
    assert p.estado == "esperando"
    assert andar(p, 5, quieto=True) == [] and p.estado == "esperando"
    assert andar(p, 0.1) == ["cair"] and p.estado == "caixa_caindo"


def test_desligado_nao_liga_sozinho_e_o_led_so_pisca_depois_da_espera():
    p = PrimeiraVez()
    andar(p, 0.1)
    p.caixa_abriu()
    assert p.estado == "desligado"
    assert "led" not in andar(p, pv.LED_ESPERA_S - 0.2)
    avisos = andar(p, 600)
    assert p.estado == "desligado"                        # 10 min: nunca liga sozinho
    n = avisos.count("led")
    assert abs(n - 600 / pv.LED_CADA_S) <= 2, n           # 1 vez a cada 3 s, nada mais
    assert set(avisos) == {"led"}


def test_clique_liga_e_a_projecao_segue_ate_as_opcoes():
    p = PrimeiraVez()
    andar(p, 0.1)
    p.caixa_abriu()
    assert p.ligar() and p.estado == "ligando"
    assert not p.ligar()                                  # de novo: nada
    andar(p, pv.LIGANDO_S + 0.05)
    assert p.estado == "logo" and p.projetando and p.desligado      # o projetor liga; ele não
    andar(p, pv.LOGO_S + 0.05)
    assert p.estado == "apresentacao" and p.tela == 1
    for i in range(2, pv.TELAS + 1):
        p.avancar()
        assert p.tela == i and p.tempo() == 0.0                  # tela nova: o tempo volta a 0
    p.avancar()
    assert p.estado == "opcoes" and p.desligado


def test_pular_salta_a_logo_e_a_apresentacao():
    p = PrimeiraVez()
    andar(p, 0.1)
    p.caixa_abriu()
    p.ligar()
    andar(p, pv.LIGANDO_S + 0.05)
    p.pular()
    assert p.estado == "apresentacao"
    p.pular()
    assert p.estado == "opcoes"


def test_pronto_recolhe_e_acorda():
    p = PrimeiraVez()
    andar(p, 0.1)
    p.caixa_abriu()
    p.ligar()
    andar(p, pv.LIGANDO_S + 0.05)
    p.pular()
    p.pular()
    p.pronto()
    assert p.estado == "recolhendo" and p.desligado
    assert andar(p, pv.RECOLHER_S + 0.05) == ["acordar"] and p.estado == "acordando"
    assert not p.desligado and not p.calado
    assert andar(p, 30) == [] and p.estado == "acordando"   # espera a cena dele
    assert p.terminar() == ["feito"] and p.estado == "feito"


def test_ligar_antes_de_a_caixa_abrir_liga_quando_abrir():
    p = PrimeiraVez()
    andar(p, 0.1)
    assert p.ligar()
    assert p.estado == "caixa_caindo"
    p.caixa_abriu()
    assert p.estado == "ligando"


def test_progresso_anda_de_0_a_1():
    p = PrimeiraVez()
    andar(p, 0.1)
    p.caixa_abriu()
    p.ligar()
    assert p.progresso() == pytest.approx(0.0, abs=0.02)
    andar(p, pv.LIGANDO_S / 2)
    assert 0.4 < p.progresso() < 0.6


def test_convite_so_desligado_depois_da_espera_e_nunca_no_quieto():
    p = PrimeiraVez()
    andar(p, 0.1)
    p.caixa_abriu()
    andar(p, pv.LED_ESPERA_S - 0.1)
    assert p.convite() == 0.0
    andar(p, pv.CONVITE_S + 0.2)
    assert p.convite() == 1.0
    assert andar(p, 3, quieto=True) == [] and p.convite() == 0.0    # reunião: sem convite nem LED
    p.ligar()
    assert p.convite() == 0.0


# ------------------------------------------------------------------ a caixa quieta
def test_caixa_quieta_nao_mexe_abre_sozinha_e_some():
    cx = Caixa(500, 1000, -60, 64, random.Random(1), quieta=True)
    abriu = False
    for _ in range(round(10 / DT)):
        abriu |= cx.passo(DT)
        assert cx.angulo() == 0.0                         # ele está desligado: a caixa não mexe
    assert abriu and cx.acabou


# ------------------------------------------------------------------ no Comportamento
def criar(falas, semente=1):
    c = Comportamento((0, 0, 1920, 1040), 64, Banco(falas, random.Random(semente)), random.Random(semente))
    return c


def chegar_desligado(c):
    c.iniciar_primeira_vez()
    for _ in range(round(6 / DT)):
        c.tick(DT, None)
    assert c.primeira.estado == "desligado" and c.caixa is not None and c.caixa.aberta


def test_desligado_nao_fala_nao_sorteia_nao_dorme_nao_anda_em_10_min(falas):
    c = criar(falas)
    ditos, iniciadas = [], []
    falar, iniciar = c._falar, c.diretora.iniciar
    c._falar = lambda f: (ditos.append(f.gatilho), falar(f))
    c.diretora.iniciar = lambda ev, a: (iniciadas.append(ev), iniciar(ev, a))[1]
    chegar_desligado(c)
    x0 = c.mundo.x
    rng = random.Random(3)
    for i in range(round(600 / DT)):
        cursor = (rng.uniform(0, 1920), rng.uniform(0, 1040)) if i % 90 < 10 else None
        s = c.tick(DT, cursor, hora=14)
        if i % 600 == 0:
            assert c.animador.humor_alvo == Humor.DESLIGADO
    assert ditos == [] and iniciadas == []
    assert c._sono == "acordado" and c.mundo.x == x0
    assert c.primeira.estado == "desligado" and s.caixa is None      # a caixa já foi


def test_desligado_sem_respirar_e_sem_olhos(falas):
    c = criar(falas)
    c.iniciar_primeira_vez()
    while not (c.primeira.estado == "desligado" and c.mundo.estado == "chao"):
        c.tick(DT, None)
    for _ in range(round(1.2 / DT)):                     # o pouso assenta
        c.tick(DT, None)
    bobs, leds = set(), []
    for i in range(round(1.5 / DT)):                     # antes da espera do LED
        s = c.tick(DT, None)
        bobs.add(round(s.quadro.bob, 3))
        leds.append(s.quadro.led)
    assert bobs == {0.0}
    assert max(leds) < 0.05                               # LED apagado até a espera
    from blip_desktop.rosto import Forma
    assert all(o.forma == Forma.NENHUM for o in s.quadro.rosto.olhos)


def test_led_pisca_devagar_depois_da_espera(falas):
    c = criar(falas)
    chegar_desligado(c)
    leds = []
    for _ in range(round(20 / DT)):
        leds.append(c.tick(DT, None).quadro.led)
    assert max(leds) > 0.5


def test_clique_na_caixa_liga(falas):
    c = criar(falas)
    chegar_desligado(c)
    cx = c.caixa
    assert c.clicar_caixa(cx.x, cx.y - cx.h / 2)
    assert c.primeira.estado == "ligando"


def test_bandeja_liga_igual(falas):
    c = criar(falas)
    chegar_desligado(c)
    assert c.pode_ligar
    c.ligar_blip()
    assert c.primeira.estado == "ligando" and not c.pode_ligar


def test_sem_primeira_vez_nada_disso(falas):
    c = criar(falas)
    assert c.primeira is None and not c.pode_ligar
    c.abrir("subir")
    for _ in range(round(4 / DT)):
        c.tick(DT, None)
    assert c.caixa is None and c.animador.humor_alvo != Humor.DESLIGADO


def test_em_tela_cheia_a_caixa_nao_cai(falas):
    from blip_desktop.tela_win import InfoJanela
    c = criar(falas)
    c.definir_janela_ativa(InfoJanela(9, tuple(float(v) for v in c.monitor), False, False, "Jogo"))
    c.iniciar_primeira_vez()
    for _ in range(round(5 / DT)):
        s = c.tick(DT, None)
    assert c.primeira.estado == "esperando" and c.caixa is None and s.caixa is None
    c.definir_janela_ativa(None)
    for _ in range(round(1 / DT)):
        c.tick(DT, None)
    assert c.primeira.estado == "caixa_caindo" and c.caixa is not None


def test_a_caixa_joga_ele_para_fora_e_ele_pousa_perto_do_meio(falas):
    for semente in (1, 2, 3):
        c = criar(falas, semente)
        chegar_desligado(c)
        m = c.mundo
        assert not m.sumido and m.estado == "chao" and m.altura_extra == 0.0
        assert abs(m.x - 960) < 0.75 * c.lado                # o painel acima dele fica no meio
        assert c.animador.humor_alvo == Humor.DESLIGADO


def test_desligado_durante_toda_a_projecao(falas):
    """Visor apagado e antenas caídas da logo até o painel recolher: quem fala é o painel."""
    c = criar(falas)
    chegar_desligado(c)
    c.ligar_blip()
    vistos = set()
    for i in range(round(25 / DT)):
        s = c.tick(DT, None)
        p = c.primeira
        if p is None or p.estado == "acordando":
            break
        vistos.add(p.estado)
        assert s.quadro.humor == Humor.DESLIGADO or c.animador.humor_alvo == Humor.DESLIGADO
        assert s.quadro.bob == 0.0
        if p.estado in ("apresentacao", "opcoes") and i % 240 == 0:
            p.avancar() if p.estado == "apresentacao" else p.pronto()
    assert {"ligando", "logo", "apresentacao", "opcoes", "recolhendo"} <= vistos


def test_projetando_o_clique_nele_nao_arrasta(falas):
    c = criar(falas)
    ate_as_opcoes(c)
    x0 = c.mundo.x
    x, y, w, h = c.cabeca()
    c.apertar(x + w / 2, y + h / 2)
    for i in range(30):
        c.tick(DT, (x + w / 2 + 10 * i, y + h / 2 - 5 * i))
    c.soltar_botao(x + w / 2 + 300, y + h / 2 - 150)
    for _ in range(30):
        c.tick(DT, None)
    assert c.mundo.x == x0 and c.mundo.estado == "chao" and c.primeira.estado == "opcoes"


def test_clique_na_cabeca_liga_e_no_fim_ele_acorda_no_chao(falas):
    c = criar(falas)
    c.silenciado = True
    chegar_desligado(c)
    x, y, w, h = c.cabeca()
    c.apertar(x + w / 2, y + h / 3)
    c.soltar_botao(x + w / 2, y + h / 3)
    assert c.primeira.estado == "ligando"
    for _ in range(round(2 / DT)):
        c.tick(DT, None)
    c.primeira.pular()
    c.primeira.pular()
    c.primeira.pronto()
    for _ in range(round(25 / DT)):                       # acorda devagar, acena, olha em volta
        c.tick(DT, None)
        if c.primeira is None:
            break
    assert c.primeira is None and c.mundo.estado == "chao" and c.mundo.altura_extra == 0.0
    assert ("primeira_feita",) in c.avisos()
    assert c.caixa is None and c.animador.humor_alvo != Humor.DESLIGADO


def ate_as_opcoes(c):
    chegar_desligado(c)
    c.ligar_blip()
    for _ in range(round(2 / DT)):
        c.tick(DT, None)
    c.primeira.pular()
    c.primeira.pular()
    assert c.primeira.estado == "opcoes"


def test_projetando_nada_de_cena_fala_ou_sono_e_nada_gravado(falas):
    c = criar(falas)
    ditos, iniciadas, avisos = [], [], []
    falar, iniciar = c._falar, c.diretora.iniciar
    c._falar = lambda f: (ditos.append(f.gatilho), falar(f))
    c.diretora.iniciar = lambda ev, a: (iniciadas.append(ev), iniciar(ev, a))[1]
    ate_as_opcoes(c)
    for _ in range(round(300 / DT)):                     # 5 min lendo as opções
        c.tick(DT, None, hora=14)
        avisos += c.avisos()
    assert ditos == [] and iniciadas == [] and c._sono == "acordado"
    assert ("primeira_feita",) not in avisos             # fechar aqui: nada gravado
    assert c.primeira.estado == "opcoes"


def test_depois_do_feito_o_diretor_volta(falas):
    c = criar(falas)
    c.silenciado = True
    ate_as_opcoes(c)
    c.primeira.pronto()
    for _ in range(round(15 / DT)):
        c.tick(DT, None, hora=14)
    assert c.primeira is None and c._chegada is None
    iniciadas = []
    iniciar = c.diretora.iniciar
    c.diretora.iniciar = lambda ev, a: (iniciadas.append(ev), iniciar(ev, a))[1]
    for _ in range(round(900 / DT)):
        c.tick(DT, (900.0, 500.0), hora=14)
    assert iniciadas


def test_acordou_e_disse_a_fala_dele(falas):
    c = criar(falas, semente=2)
    ditos = []
    falar = c._falar
    c._falar = lambda f: (ditos.append(f.gatilho), falar(f))
    ate_as_opcoes(c)
    c.primeira.pronto()
    for _ in range(round(30 / DT)):
        c.tick(DT, None)
    assert ditos == ["primeira_oi", "primeira_olhou"]       # acenou e, depois de olhar em volta, comentou


def test_acorda_devagar_sem_rodinha_acena_e_olha_em_volta(falas):
    """O fim da primeira vez: nada de rodinha. O visor começa apagado, os olhos abrem aos poucos
    (um bom tempo pela metade) e as antenas saem caídas; acena feliz quando diz oi e olha para os
    dois lados, atento, antes de comentar."""
    from blip_desktop.animacao import Gesto
    from blip_desktop.diretor import Evento
    c = criar(falas, semente=2)
    quadros, ditos = [], {}
    falar = c._falar
    c._falar = lambda f: (ditos.setdefault(f.gatilho, (len(quadros), c._reacao_humor,
                                                        c.animador.gesto_ativo)), falar(f))
    ate_as_opcoes(c)
    c.primeira.pronto()
    for _ in range(round(30 / DT)):
        q = c.tick(DT, None).quadro
        if c.diretora.ativa == Evento.ENTRADA_PRIMEIRA:
            quadros.append(q)
    assert quadros and Humor.CARREGANDO not in {q.humor for q in quadros}
    assert quadros[0].humor == Humor.DESLIGADO                       # o visor ainda apagado
    oi, humor_oi, gesto_oi = ditos["primeira_oi"]
    olhou = ditos["primeira_olhou"][0]
    acordando = [q for q in quadros[:oi] if q.humor == Humor.NORMAL]
    abertos = [1.0 - min(1.0, q.rosto.olhos[0].palp_cima) for q in acordando]
    assert abertos[0] < 0.1 and abertos[-1] > 0.9                    # fechados -> abertos
    assert sum(0.25 < v < 0.65 for v in abertos) * DT > 1.0          # um bom tempo pela metade
    assert acordando[0].rosto.queda_e > 0.8 and acordando[-1].rosto.queda_e < 0.3   # antenas sobem
    assert humor_oi == Humor.FELIZ and gesto_oi == Gesto.ACENAR      # oi: feliz, acenando
    xs = [q.olhar[0] for q in quadros[oi:olhou]]
    assert max(xs) > 0.6 and min(xs) < -0.6                          # olhou para os dois lados
    assert Humor.ATENTO in {q.humor for q in quadros[oi:olhou]}


def test_sem_a_cena_de_acordar_ele_nao_fica_preso(falas):
    c = criar(falas)
    ate_as_opcoes(c)
    c.diretora.iniciar = lambda ev, a: False
    c.primeira.pronto()
    for _ in range(round(3 / DT)):
        c.tick(DT, None)
    assert c.primeira is None and c._chegada is None


def test_parado_nas_opcoes_o_relogio_descansa(falas):
    """Peso (§5): com a projeção parada nas opções, ele sentado na caixa aberta e quieta não
    segura o relógio a 60 q/s (a caixa parada não anima nada)."""
    c = criar(falas)
    chegar_desligado(c)
    c.ligar_blip()
    for _ in range(round(4 / DT)):
        c.tick(DT, None)
    c.primeira.pular()
    c.primeira.pular()
    for _ in range(round(2 / DT)):
        c.tick(DT, None)
    assert c.primeira.estado == "opcoes"
    repouso = [c.tick(DT, None).repouso for _ in range(round(4 / DT))]
    assert sum(repouso) / len(repouso) > 0.8, sum(repouso) / len(repouso)
