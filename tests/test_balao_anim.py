import math

from blip_desktop import balao_anim as A
from blip_desktop.balao_anim import AnimBalao, lado

DT = 1 / 60

def rodar(a, s, alvo, letras=0):
    for _ in range(round(s / DT)):
        a.passo(DT, alvo, letras)

def test_comeca_no_alvo_sem_deslizar():
    a = AnimBalao(); a.comecar((100.0, 50.0)); a.passo(DT, (100.0, 50.0), 0)
    assert a.pos == (100.0, 50.0)

def test_segue_o_alvo_suave_e_chega():
    a = AnimBalao(); a.comecar((0.0, 0.0)); a.passo(DT, (40.0, 0.0), 0)
    assert 0 < a.pos[0] < 40
    rodar(a, 1.0, (40.0, 0.0))
    assert abs(a.pos[0] - 40) < 0.5

def test_atraso_tem_limite():
    a = AnimBalao(); a.comecar((0.0, 0.0)); a.passo(DT, (500.0, 0.0), 0)
    assert 500 - a.pos[0] <= A.ATRASO_MAX + 1e-6

def test_troca_de_lado_desliza_sem_limite_e_o_limite_volta():
    a = AnimBalao(); a.comecar((0.0, 0.0)); a.deslizar(); a.passo(DT, (0.0, 120.0), 0)
    assert 0 < a.pos[1] < 120 - A.ATRASO_MAX                # deslizou, não saltou
    rodar(a, 1.0, (0.0, 120.0))
    assert abs(a.pos[1] - 120) < 0.5
    a.passo(DT, (0.0, 620.0), 0)
    assert 620 - a.pos[1] <= A.ATRASO_MAX + 1e-6

def test_troca_de_lado_arrastando_rapido_o_atraso_nao_cresce():
    """Troca de lado e o alvo segue correndo (arrasto/jogada a 2000 px/s): durante o
    deslize o atraso só encolhe, nunca passa do salto inicial."""
    a = AnimBalao(); a.comecar((0.0, 0.0)); rodar(a, 0.5, (0.0, 0.0))
    a.deslizar(); x = 0.0
    a.passo(DT, (x, 60.0), 0)                              # o lado trocou: o alvo saltou 60 px
    salto = math.dist(a.pos, (x, 60.0))
    assert A.ATRASO_MAX < salto < 60                       # deslizando, não arrastado
    maior = 0.0
    for _ in range(30):                                    # 0,5 s
        x += 2000 * DT
        a.passo(DT, (x, 60.0), 0)
        maior = max(maior, math.dist(a.pos, (x, 60.0)))
    assert maior <= salto + 1e-6                           # sem o raio que encolhe: ~81 px
    rodar(a, 1.0, (x, 60.0))                               # parou: chega e o limite normal volta
    a.passo(DT, (x + 500, 60.0), 0)
    assert math.dist(a.pos, (x + 500, 60.0)) <= A.ATRASO_MAX + 1e-6

def test_pop_passa_um_pouco_e_volta():
    a = AnimBalao(); a.comecar((0.0, 0.0))
    assert a.escala == A.ESCALA_INICIO
    pico = 0.0
    for _ in range(60):
        a.passo(DT, (0.0, 0.0), 0); pico = max(pico, a.escala)
    assert 1.0 < pico < 1.12 and abs(a.escala - 1) < 0.01

def test_opacidade_entra_em_ENTRADA_S():
    a = AnimBalao(); a.comecar((0.0, 0.0))
    a.passo(A.ENTRADA_S / 2, (0.0, 0.0), 0); assert 0.4 < a.opacidade < 0.6
    a.passo(A.ENTRADA_S, (0.0, 0.0), 0); assert a.opacidade == 1.0

def test_letra_aparece_com_fade_e_sobe():
    a = AnimBalao(); a.comecar((0.0, 0.0)); a.passo(DT, None, 3)
    assert a.letra(5) == (0.0, A.LETRA_SOBE)              # ainda não apareceu
    a.passo(A.LETRA_FADE_S / 2, None, 3)
    alfa, dy = a.letra(0); assert 0.3 < alfa < 0.8 and 0 < dy < A.LETRA_SOBE
    a.passo(A.LETRA_FADE_S, None, 3)
    assert a.letra(2) == (1.0, 0.0)

def test_completar_faz_as_restantes_entrarem_juntas():
    a = AnimBalao(); a.comecar((0.0, 0.0)); a.passo(DT, None, 2); a.passo(DT, None, 10)
    assert a.letra(2) == a.letra(9)

def test_saida_encolhe_e_apaga():
    a = AnimBalao(); a.comecar((0.0, 0.0)); rodar(a, 1.0, (0.0, 0.0))
    a.sair(); a.passo(A.SAIDA_S / 2, None, 0)
    assert a.saindo and 0 < a.opacidade < 1 and a.escala < 1 and not a.acabou
    a.passo(A.SAIDA_S, None, 0)
    assert a.acabou and a.opacidade == 0.0 and abs(a.escala - A.SAIDA_ESCALA) < 0.02

def test_nova_fala_durante_a_saida_recomeca():
    a = AnimBalao(); a.comecar((0.0, 0.0)); rodar(a, 1.0, (0.0, 0.0), 5)
    a.sair(); a.passo(0.05, None, 5)
    a.comecar((30.0, 10.0))
    assert not a.saindo and a.escala == A.ESCALA_INICIO and a.pos == (30.0, 10.0)
    assert a.letra(0) == (0.0, A.LETRA_SOBE)

def test_bolinhas_do_pensamento_em_sequencia():
    a = AnimBalao(); a.comecar((0.0, 0.0)); a.passo(A.BOLINHA_ATRASO_S * 1.5, None, 0)
    assert a.bolinha(0) > a.bolinha(1) > a.bolinha(2) == 0.0
    rodar(a, 1.0, None)
    assert [a.bolinha(k) for k in range(3)] == [1.0, 1.0, 1.0]

def test_lado():
    cab = (100.0, 100.0, 40.0, 40.0)
    assert lado((60.0, 20.0, 120.0, 60.0), cab) == "cima"
    assert lado((60.0, 160.0, 120.0, 60.0), cab) == "baixo"
    assert lado((160.0, 90.0, 120.0, 60.0), cab) == "direita"
    assert lado((-140.0, 90.0, 120.0, 60.0), cab) == "esquerda"
    assert lado((60.0, 50.0, 120.0, 60.0), cab) == "cima"   # no meio do deslize: vence o eixo de maior folga
