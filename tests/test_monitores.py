"""Mais de um monitor: ele acha o vizinho do lado e passa para lá (andando ou de hélice)."""
from blip_desktop.cenas import CENAS
from blip_desktop.diretor import Evento
from blip_desktop.mundo import Mundo

from test_comportamento import DT, criar, rodar

A = (0.0, 0.0, 1920.0, 1032.0)          # principal, barra de tarefas embaixo
A_MON = (0.0, 0.0, 1920.0, 1080.0)
B = (1920.0, 0.0, 900.0, 1440.0)        # em pé à direita, sem barra
B_MON = B
C = (1920.0, 0.0, 1920.0, 1040.0)       # do mesmo tamanho, chão quase igual


def test_acha_o_monitor_do_lado():
    m = Mundo(A, 64)
    assert m.saidas() == []
    m.definir_telas([(A, A_MON), (B, B_MON)])
    assert m.saidas() == [("direita", B, B_MON)]
    m2 = Mundo(B, 64)
    m2.definir_telas([(A, A_MON), (B, B_MON)])
    assert m2.saidas() == [("esquerda", A, A_MON)]


def test_monitor_em_cima_ou_longe_nao_conta():
    m = Mundo(A, 64)
    m.definir_telas([(A, A_MON), ((0.0, -1080.0, 1920.0, 1080.0), (0.0, -1080.0, 1920.0, 1080.0)),
                     ((5000.0, 0.0, 800.0, 600.0), (5000.0, 0.0, 800.0, 600.0))])
    assert m.saidas() == []


def _andar(m, segundos):
    for _ in range(round(segundos / DT)):
        m.passo(DT)


def test_chao_quase_igual_passa_andando():
    m = Mundo(A, 64)
    m.definir_telas([(A, A_MON), (C, C)])
    m.colocar(1900)
    assert m.degrau(C)
    assert m.atravessar(C, C, 2050)
    _andar(m, 8)
    assert m.area == C and m.monitor == C and not m.atravessando
    assert m.estado == "chao" and abs(m.x - 2050) < 1 and m.y == 1040


def test_chao_bem_mais_baixo_vai_de_helice():
    m = Mundo(A, 64)
    m.definir_telas([(A, A_MON), (B, B_MON)])
    m.colocar(1880)
    assert not m.degrau(B)
    m.voar_para(m.limites_x()[1], 1032 - 96)
    _andar(m, 3)
    assert m.atravessar(B, B_MON, 2100)
    _andar(m, 8)
    assert m.area == B and m.estado == "chao" and m.y == 1440 and abs(m.x - 2100) < 1


def test_largou_no_meio_volta_para_o_proprio_monitor():
    m = Mundo(A, 64)
    m.definir_telas([(A, A_MON), (C, C)])
    m.colocar(1700)
    m.atravessar(C, C, 2050)
    _andar(m, 0.5)
    m.parar()
    _andar(m, 3)
    assert m.area == A and m.x <= m.limites_x()[1]


def test_cena_leva_para_o_outro_monitor_e_o_comportamento_acompanha():
    c = criar()
    rodar(c, 12)
    c.definir_area(A, A_MON)
    c.mundo.definir_telas([(A, A_MON), (B, B_MON)])
    assert c._contexto().outra_tela
    assert c.diretora.iniciar(Evento.OUTRA_TELA, c)
    for _ in range(round(60 / DT)):
        c.tick(DT, (100.0, 100.0))
        if c.diretora.ativa is None:
            break
    assert c.diretora.ativa is None
    assert c.area == B and c.monitor == B_MON and c.mundo.estado == "chao"
    assert 1920 < c.mundo.x < 1920 + 900


def test_com_um_monitor_so_a_cena_nao_entra_no_sorteio():
    c = criar()
    rodar(c, 12)
    assert not c._contexto().outra_tela
    assert Evento.OUTRA_TELA in CENAS
