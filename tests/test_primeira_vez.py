"""A primeira vez (primeira_vez.py e as ligações no Comportamento): a caixa cai uma vez, ele
chega desligado dentro dela e só liga com o clique (ou a bandeja). Nunca liga sozinho."""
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


def test_desligado_nao_liga_sozinho_e_o_led_so_pisca_depois_de_15_s():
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
    avisos = andar(p, pv.LIGANDO_S + 0.05)
    assert "projetar" in avisos and p.estado == "logo"
    andar(p, pv.LOGO_S + 0.05)
    assert p.estado == "apresentacao" and p.tela == 1
    p.avancar()
    assert p.tela == 2
    p.avancar()
    p.avancar()
    assert p.estado == "opcoes"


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
    assert p.estado == "recolhendo"
    assert andar(p, pv.RECOLHER_S + 0.05) == ["acordar"] and p.estado == "acordando"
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


# ------------------------------------------------------------------ a caixa que segura
def test_caixa_que_segura_nao_mexe_nao_some_e_abre_sozinha():
    cx = Caixa(500, 1000, -60, 64, random.Random(1), segura=True)
    abriu = False
    for _ in range(round(10 / DT)):
        abriu |= cx.passo(DT)
        assert cx.angulo() == 0.0                         # ele está desligado: a caixa não mexe
    assert abriu and cx.aberta and cx.alfa == 1.0 and not cx.acabou
    assert cx.com_blip
    cx.soltar()
    assert not cx.com_blip
    for _ in range(round(6 / DT)):
        cx.passo(DT)
    assert cx.acabou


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
    assert c.primeira.estado == "desligado" and s.caixa is not None


def test_desligado_sem_respirar_e_sem_olhos(falas):
    c = criar(falas)
    chegar_desligado(c)
    bobs, leds = set(), []
    for i in range(round(8 / DT)):                       # antes dos 15 s desligado
        s = c.tick(DT, None)
        bobs.add(round(s.quadro.bob, 3))
        leds.append(s.quadro.led)
    assert bobs == {0.0}
    assert max(leds) < 0.05                               # LED apagado até os 15 s
    from blip_desktop.rosto import Forma
    assert all(o.forma == Forma.NENHUM for o in s.quadro.rosto.olhos)


def test_led_pisca_devagar_depois_de_15_s(falas):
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


def test_sentado_na_caixa_so_a_cabeca_aparece(falas):
    c = criar(falas)
    chegar_desligado(c)
    cx = c.caixa
    assert not c.mundo.sumido and c.mundo.x == pytest.approx(cx.x)
    x, y, w, h = c.cabeca()
    topo_caixa = cx.y - cx.h
    assert y < topo_caixa - 0.3 * h                     # o visor aparece por cima da borda
    assert y + h > topo_caixa                          # o corpo fica atrás da frente
    for _ in range(round(30 / DT)):
        c.tick(DT, None)
    assert c.cabeca()[1] == pytest.approx(y)           # não cai do isopor


def test_clique_na_cabeca_liga_e_o_fim_tira_ele_da_caixa(falas):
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
    for _ in range(round(12 / DT)):
        c.tick(DT, None)
        if c.primeira is None:
            break
    assert c.primeira is None and c.mundo.estado == "chao" and c.mundo.altura_extra == 0.0
    assert ("primeira_feita",) in c.avisos()
    for _ in range(round(6 / DT)):
        c.tick(DT, None)
    assert c.caixa is None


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
    assert c.caixa is not None and c.primeira.estado == "opcoes"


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
    for _ in range(round(15 / DT)):
        c.tick(DT, None)
    assert ditos == ["primeira_acordou"]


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
