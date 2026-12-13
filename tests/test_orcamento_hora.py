"""Trava do orçamento de movimento, de ponta a ponta: 1 h de Blip headless (o laço do
`ferramentas/simular.py`, enxuto) e os tetos por hora (movimento.py), para ninguém voltar a
soltar o movimento sem querer."""
import os
import random
from collections import Counter
from datetime import date

import pytest

from blip_desktop.comportamento import Comportamento
from blip_desktop.diretor import _ENTRADA, Categoria
from blip_desktop.falas import Banco, carregar_falas
from blip_desktop.folego import sozinho
from blip_desktop.movimento import ORCAMENTO_HORA
from blip_desktop.tela_win import InfoJanela

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
AREA, MONITOR = (0.0, 0.0, 1920.0, 1040.0), (0.0, 0.0, 1920.0, 1080.0)
DT = 0.1
QUA = date(2026, 12, 9).toordinal()
EDITOR = InfoJanela(7, (240.0, 180.0, 1300.0, 700.0), False, False, "Janela", False, "winword.exe")


@pytest.fixture(scope="module")
def falas():
    return carregar_falas(os.path.join(RAIZ, "falas_desktop.md"))


def uma_hora(falas, semente, agitacao, perfil, fase=None):
    """`perfil(t, rng)` -> ("mouse" | "digita" | "pausa"). Devolve as contagens da hora.
    `fase`: segura essa fase (fase.py) a hora inteira."""
    c = Comportamento(AREA, 64, Banco(falas, random.Random(semente)), rng=random.Random(semente),
                      monitor=MONITOR)
    c.definir_agitacao(agitacao)
    if fase is not None:
        c.fase.forcar(fase, 0.0, duracao_s=1e9)
    rng = random.Random(semente + 1000)
    n = Counter()
    iniciar, falar = c.diretora.iniciar, c._falar

    def contar_cena(ev, ator):
        ok = iniciar(ev, ator)
        e = _ENTRADA.get(ev)
        if ok and e is not None:
            n[e.mov] += 1
            n["atos"] += e.cat == Categoria.ATO
        return ok

    def contar_fala(f):
        n["sozinho"] += sozinho(f.gatilho) or f.gatilho == "papo"
        falar(f)

    c.diretora.iniciar, c._falar = contar_cena, contar_fala
    cursor, ultima, t = [960.0, 400.0], 0.0, 0.0
    for i in range(round(3600 / DT)):
        modo = perfil(t, rng)
        if modo == "mouse" and i % 5 == 0:
            cursor = [rng.uniform(0, 1920), rng.uniform(0, 1000)]
            ultima = t
        if i % 10 == 0:
            if modo == "digita" and rng.random() < 0.7:
                ultima = t
            c.definir_ocioso(t - ultima)
            c.definir_janela_ativa(EDITOR)
        c.tick(DT, tuple(cursor), hora=10, dia=QUA)
        n["helice_s"] += DT if c.mundo.estado == "helice" else 0.0
        t += DT
    return n


def digitando(t, rng):
    return "digita"


class Alternando:
    """Trabalho curto (mouse ou teclado) e pausas de até 85 s (antes de ele ficar sonolento):
    o pior caso para o orçamento, com muita pausa acordado."""

    def __init__(self):
        self.fim, self.modo = 0.0, "pausa"

    def __call__(self, t, rng):
        if t >= self.fim:
            if self.modo == "pausa":
                self.modo, dur = rng.choice(("mouse", "digita")), rng.uniform(10.0, 60.0)
            else:
                self.modo, dur = "pausa", rng.uniform(30.0, 85.0)
            self.fim = t + dur
        return self.modo


@pytest.mark.parametrize("semente", (1, 2))
def test_uma_hora_digitando_nada_comeca(falas, semente):
    n = uma_hora(falas, semente, "normal", digitando)
    assert n["atos"] == 0 and n["sozinho"] == 0, n
    assert n["anda"] == 0 and n["cruza"] == 0, n
    assert n["fica"] > 0, n                                 # mas ele não congela


@pytest.mark.parametrize("semente", (1, 2))
@pytest.mark.parametrize("agitacao,atos", (("normal", 12), ("calmo", 6)))
def test_uma_hora_alternando_dentro_do_orcamento(falas, semente, agitacao, atos):
    n = uma_hora(falas, semente, agitacao, Alternando())
    assert 0 < n["atos"] <= atos, n
    assert n["anda"] <= ORCAMENTO_HORA["anda"][agitacao], n
    assert n["cruza"] <= ORCAMENTO_HORA["cruza"][agitacao], n
    if agitacao == "normal":
        assert n["helice_s"] <= 90.0, n                     # antes: ~200–480 s por hora


@pytest.mark.parametrize("fase", ("brincalhao", "curioso"))
def test_a_fase_que_mais_mexe_continua_dentro_do_orcamento(falas, fase):
    """O viés só troca *qual* cena sai: com a fase que mais puxa bola, skate e borda da tela
    segurada a hora inteira, a cota de atos e os tetos de movimento são os mesmos."""
    n = uma_hora(falas, 1, "normal", Alternando(), fase=fase)
    assert 0 < n["atos"] <= 12, n
    assert n["anda"] <= ORCAMENTO_HORA["anda"]["normal"], n
    assert n["cruza"] <= ORCAMENTO_HORA["cruza"]["normal"], n
