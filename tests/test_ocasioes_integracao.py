"""O Comportamento de verdade reagindo a programa em uso, hora do dia e sinais do sistema."""
import os
import random
from datetime import date

import pytest

from blip_desktop import ocasioes
from blip_desktop.comportamento import Comportamento
from blip_desktop.falas import Banco, carregar_falas
from blip_desktop.tela_win import InfoJanela

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DT = 1 / 30
QUA = date(2026, 12, 2).toordinal()
MONITOR = (0, 0, 1920, 1080)


@pytest.fixture(scope="module")
def falas():
    return carregar_falas(os.path.join(RAIZ, "falas_desktop.md"))


def criar(falas, seed=3):
    c = Comportamento((0, 0, 1920, 1040), 64, Banco(falas, random.Random(seed)), random.Random(seed))
    c.diretor.tick = lambda agora, ctx: None             # só as ocasiões
    return c


def rodar(c, segundos, hora=15, dia=0, janela=None, vistos=None):
    """O mouse se mexe um pouco a cada quadro (ele não dorme); devolve as falas ditas."""
    for i in range(round(segundos / DT)):
        if janela is not None and i % 3 == 0:
            c.definir_janela_ativa(janela)
        c.tick(DT, (100.0 + (i % 2) * 6.0, 100.0), hora, dia)
        if vistos is not None and c.ultima_fala is not None:
            vistos.add(c.ultima_fala.gatilho)
    return vistos


def abrir(c):
    rodar(c, 14)                                         # abertura e o oi passam


def janela(exe, classe="Janela", hwnd=7):
    return InfoJanela(hwnd, (300, 200, 900, 600), False, False, classe, False, exe)


def test_programa_em_uso_vira_fala_da_categoria(falas, monkeypatch):
    monkeypatch.setattr(ocasioes, "CHANCE_APP", 2.0)
    c = criar(falas)
    abrir(c)
    vistos = rodar(c, 25, janela=janela("notepad.exe"), vistos=set())
    assert "app_editor" in vistos


def test_programa_desconhecido_nao_reage(falas, monkeypatch):
    monkeypatch.setattr(ocasioes, "CHANCE_APP", 2.0)
    c = criar(falas)
    abrir(c)
    vistos = rodar(c, 40, janela=janela("code.exe"), vistos=set())
    assert not [v for v in vistos if v.startswith("app_")]


def test_janela_do_proprio_blip_e_da_barra_nao_contam(falas, monkeypatch):
    monkeypatch.setattr(ocasioes, "CHANCE_APP", 2.0)
    c = criar(falas)
    abrir(c)
    propria = InfoJanela(7, (300, 200, 900, 600), False, False, "Janela", True, "notepad.exe")
    barra = InfoJanela(8, (0, 1040, 1920, 40), False, False, "Shell_TrayWnd", False, "explorer.exe")
    for j in (propria, barra):
        vistos = rodar(c, 25, janela=j, vistos=set())
        assert not [v for v in vistos if v.startswith("app_")]


def test_so_depois_de_ficar_um_tempo_no_programa(falas, monkeypatch):
    monkeypatch.setattr(ocasioes, "CHANCE_APP", 2.0)
    c = criar(falas)
    abrir(c)
    vistos = set()
    for i in range(6):                                   # Alt+Tab entre dois programas
        rodar(c, 2.5, janela=janela("chrome.exe" if i % 2 else "notepad.exe", hwnd=10 + i % 2), vistos=vistos)
    assert not [v for v in vistos if v.startswith("app_")]


def test_volume_no_maximo_ele_reage(falas):
    c = criar(falas)
    abrir(c)
    c.definir_sinais(volume=0.4)
    rodar(c, 1)
    c.definir_sinais(volume=1.0)
    vistos = rodar(c, 15, vistos=set())
    assert "volume_max" in vistos
    assert c.diretora.ativa is None and c._mao is None


def test_rotina_do_almoco_com_lanche_uma_vez(falas):
    c = criar(falas)
    abrir(c)
    vistos = rodar(c, 300, hora=13, dia=QUA, vistos=set())
    assert "rotina_almoco" in vistos
    c.ultima_fala = None
    mais = rodar(c, 300, hora=13, dia=QUA, vistos=set())
    assert "rotina_almoco" not in mais                   # uma vez por dia


def test_rotina_guarda_para_nao_repetir_ao_reabrir(falas):
    c = criar(falas)
    salvo = []
    c.ocasioes.ao_marcar = lambda: salvo.append(dict(c.ocasioes.feitos))
    abrir(c)
    rodar(c, 300, hora=13, dia=QUA)
    assert salvo == [{"rot_almoco": QUA}]
    novo = criar(falas, seed=9)
    novo.ocasioes.carregar(salvo[-1])
    abrir(novo)
    assert "rotina_almoco" not in rodar(novo, 300, hora=13, dia=QUA, vistos=set())


def test_silenciado_ainda_faz_a_cena_sem_balao(falas):
    c = criar(falas)
    c.silenciar(True)
    abrir(c)
    fez = False
    for i in range(round(300 / DT)):
        s = c.tick(DT, (100.0 + (i % 2) * 6.0, 100.0), 13, QUA)
        assert s.balao is None
        fez = fez or c.diretora.ativa is not None
    assert fez


def test_tela_cheia_nao_dispara_ocasioes(falas):
    c = criar(falas)
    abrir(c)
    cheia = InfoJanela(9, (0, 0, 1920, 1080), False, False, "Janela", False, "notepad.exe")
    c.monitor = MONITOR
    c.definir_janela_ativa(cheia)
    c.definir_sinais(volume=0.2)
    c.definir_sinais(volume=1.0)
    for _ in range(round(10 / DT)):
        c.tick(DT, None, 13, QUA)
        assert c.diretora.ativa is None


def test_clique_no_meio_da_ocasiao_cancela_sem_travar(falas):
    c = criar(falas)
    abrir(c)
    c.definir_sinais(volume=0.2)
    c.definir_sinais(volume=1.0)
    rodar(c, 1.0)
    assert c.diretora.ativa is not None
    x, y, w, h = c.cabeca()
    c.apertar(x + w / 2, y + h / 2)
    c.tick(DT, None, 15, 0)
    c.soltar_botao(x + w / 2, y + h / 2)
    rodar(c, 5)
    assert c.diretora.ativa is None and c._mao is None
