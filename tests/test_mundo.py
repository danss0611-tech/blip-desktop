import pytest

from blip_desktop.mundo import Mundo, Superficie

AREA = (0, 0, 1920, 1040)
DT = 1 / 60


def novo(area=AREA, lado=64):
    return Mundo(area, lado)


def rodar(m, segundos):
    eventos = []
    for _ in range(round(segundos / DT)):
        eventos += m.passo(DT)
    return eventos


def levantar(m, x, y, t=0.0):
    m.pegar(m.x, m.y, t)
    m.arrastar(x, y, t + DT)
    m.arrastar(x, y, t + 0.2)
    m.soltar(t + 0.2)


def test_comeca_no_chao():
    m = novo()
    assert m.y == 1040 and m.estado == "chao"
    assert m.x == pytest.approx(960)


def test_anda_acelera_e_freia():
    m = novo()
    alvo = m.x + 300
    m.andar_para(alvo)
    vs = []
    for _ in range(round(12 / DT)):
        m.passo(DT)
        vs.append(m.vel[0])
    assert vs[6] < vs[30]
    assert max(vs) <= 45 * 1.05
    assert m.chegou and abs(m.vel[0]) < 2 and m.x == pytest.approx(alvo, abs=1)
    assert 0 < max(abs(v) for v in vs) / 45 <= 1.05


def test_andando_normalizado():
    m = novo()
    m.andar_para(m.x - 400)
    rodar(m, 2)
    assert m.andando == pytest.approx(-1, abs=0.05)


def test_cai_com_gravidade_e_quica():
    m = novo()
    levantar(m, 960, 540)
    ev = rodar(m, 3)
    pousos = [v for nome, v in ev if nome == "pousou"]
    assert pousos[0] > 1000
    assert len(pousos) >= 2
    assert m.estado == "chao" and m.y == 1040


def test_jogar_usa_velocidade_do_arrasto():
    m = novo()
    m.pegar(m.x, m.y, 0.0)
    m.arrastar(960, 500, 0.5)                    # levanta e segura parado
    for i in range(1, 7):
        m.arrastar(960 + i * 200 / 6, 500, 0.5 + i * 0.1 / 6)
    m.soltar(0.6)
    assert m.vel[0] == pytest.approx(2000, rel=0.15)


def test_jogar_tem_teto():
    m = novo()
    m.pegar(m.x, m.y, 0.0)
    m.arrastar(960, 500, 0.01)
    m.arrastar(1500, 500, 0.02)
    m.soltar(0.02)
    assert abs(m.vel[0]) <= 2500 * 1.001


def test_parede():
    m = novo()
    m.pegar(m.x, m.y, 0.0)
    for i in range(1, 7):
        m.arrastar(400 - i * 50, 500, i * DT)
    m.soltar(6 * DT)
    ev = rodar(m, 2)
    assert any(nome == "parede" for nome, _ in ev)
    assert m.x >= 0.45 * 64 - 0.01


def test_chacoalhar_deixa_tonto():
    m = novo()
    m.pegar(m.x, m.y, 0.0)
    t, ev = 0.0, []
    for i in range(14):
        t += 1 / 30
        m.arrastar(900 + (60 if i % 2 else -60), 500, t)
        ev += m.passo(1 / 30)
    assert ("tonto", 0) in ev
    ev2 = []
    for i in range(14):
        t += 1 / 30
        m.arrastar(900 + (60 if i % 2 else -60), 500, t)
        ev2 += m.passo(1 / 30)
    assert ("tonto", 0) not in ev2


def sentar(m, sup):
    m.definir_janela(sup)
    m.pular_para((sup.x0 + sup.x1) / 2, sup.y)
    for _ in range(round(6 / DT)):
        m.passo(DT)
        if m.estado == "janela":
            return
    raise AssertionError(m.estado)


def test_senta_e_cai_da_janela():
    m = novo()
    sentar(m, Superficie(500, 1100, 800, "A"))
    assert m.y == pytest.approx(800)
    m.definir_janela(None)
    ev = rodar(m, 3)
    assert ("caiu_janela", 0) in ev
    assert m.estado == "chao" and m.y == 1040


def test_janela_se_move_e_ele_vai_junto():
    m = novo()
    sentar(m, Superficie(500, 1100, 800, "A"))
    x = m.x
    m.definir_janela(Superficie(550, 1150, 820, "A"))
    m.passo(DT)
    assert m.y == pytest.approx(820) and m.x == pytest.approx(x + 50)


def test_pulo_alto_vira_helice():
    m = novo()
    m.definir_janela(Superficie(500, 1100, 200, "A"))
    m.pular_para(800, 200)
    rodar(m, 0.3)
    assert m.estado == "helice"
    for _ in range(round(15 / DT)):
        m.passo(DT)
        if m.estado == "janela":
            break
    assert m.estado == "janela" and m.y == pytest.approx(200)


def test_sumir_e_voltar():
    m = novo()
    m.sumir(1.0)
    rodar(m, 3)
    assert m.sumido
    rec = m.recorte()
    assert rec is not None and rec[3] == 1040
    m.sumir(0.0)
    rodar(m, 3)
    assert not m.sumido and m.recorte() is None


def test_area_encolhe_traz_para_dentro():
    m = novo()
    m.andar_para(1850)
    rodar(m, 30)
    m.definir_area((0, 0, 1280, 720))
    m.passo(DT)
    assert m.x <= 1280 - 0.45 * 64 + 0.01
    assert m.y == 720


def test_dt_grande_nao_atravessa_chao():
    m = novo()
    levantar(m, 960, 200)
    m.passo(5.0)
    assert m.y == pytest.approx(1040) and m.estado == "chao"


def test_agarrado_no_meio_do_pulo_e_jogado_desliza():
    m = novo()
    m.pular_para(m.x + 100, m.y)
    rodar(m, 0.2)
    m.pegar(m.x, m.y, 0.0)
    m.arrastar(m.x, 900, 0.5)
    for i in range(1, 7):
        m.arrastar(m.x + 15, 900, 0.5 + i * 0.1 / 6)
    m.soltar(0.6)
    for _ in range(round(3 / DT)):
        m.passo(DT)
        if m.estado == "chao":
            break
    assert m.estado == "chao" and abs(m.vel[0]) > 50


def test_sumir_ja_comeca_escondido():
    m = novo()
    m.sumir(1.0, ja=True)
    assert m.sumido and m.sumir_valor == pytest.approx(1.0)
    m.sumir(0.0)
    rodar(m, 3)
    assert not m.sumido and m.recorte() is None


def test_colocar_poe_no_chao_parado():
    m = novo()
    levantar(m, 300, 400)
    m.colocar(1500)
    assert m.estado == "chao" and m.x == pytest.approx(1500) and m.y == 1040
    assert m.vel == (0.0, 0.0)
    rodar(m, 1)
    assert m.x == pytest.approx(1500) and m.y == 1040


def test_correr_chega_bem_mais_rapido_e_freia():
    m = novo()
    alvo = m.x + 400
    m.andar_para(alvo, rapido=True)
    vs = []
    t = 0.0
    while not m.chegou and t < 10:
        m.passo(DT)
        vs.append(m.vel[0])
        t += DT
    assert m.chegou and m.x == pytest.approx(alvo, abs=1)
    assert t < 4.5                      # andando levaria ~10 s
    assert max(vs) <= 130 * 1.05
    assert m.andando == 0.0


def test_descer_da_janela_vai_pro_chao_sem_pousar_nela_de_novo():
    m = novo()
    sup = Superficie(500, 1100, 800, "A")
    sentar(m, sup)
    assert m.estado == "janela"
    m.descer()
    ev = rodar(m, 2.0)
    m.definir_janela(sup)                 # a janela continua lá (ativa ou não)
    ev += rodar(m, 1.0)
    assert m.estado == "chao" and m.y == pytest.approx(1040)
    assert ("caiu_janela", 0) not in ev


def test_apoio_e_a_janela_em_que_esta_sentado():
    m = novo()
    assert m.apoio is None
    sentar(m, Superficie(500, 1100, 800, "A"))
    assert m.apoio == "A"


# ------------------------------------------------------------------ passeio voando
def _voar(m, segundos=20.0):
    ev = []
    for _ in range(round(segundos * 120)):
        ev += m.passo(1 / 120)
        if not m.voando:
            break
    return ev


def test_voar_vai_ao_ponto_e_paira():
    m = Mundo((0, 0, 1920, 1040), 64)
    m.voar_para(1200, 500)
    assert m.estado == "helice" and m.voando and m.no_ar
    _voar(m)
    assert not m.voando and m.estado == "helice"          # paira no ar
    assert (m.x, m.y) == pytest.approx((1200, 500), abs=1.5)
    for _ in range(120):
        m.passo(1 / 120)
    assert (m.x, m.y) == pytest.approx((1200, 500), abs=1.5) and m.estado == "helice"


def test_voar_e_rapido_o_bastante_para_cruzar_a_tela():
    m = Mundo((0, 0, 1920, 1040), 64)
    m.voar_para(200, 600)
    _voar(m)
    m.voar_para(1700, 600)
    t = 0.0
    while m.voando:
        m.passo(1 / 120)
        t += 1 / 120
    assert t < 9.0


def test_voar_pousa_no_chao_e_na_janela():
    from blip_desktop.mundo import Superficie
    m = Mundo((0, 0, 1920, 1040), 64)
    m.voar_para(800, 400)
    _voar(m)
    m.voar_para(900, 1040)
    ev = _voar(m)
    assert m.estado == "chao" and m.y == 1040 and ("pousou", 0.0) in ev and not m.no_ar
    m.definir_janela(Superficie(500, 1300, 300, "j"))
    m.voar_para(900, 300)
    _voar(m)
    assert m.estado == "janela" and m.apoio == "j" and m.y == 300


def test_voar_respeita_os_limites_da_tela():
    m = Mundo((0, 0, 1920, 1040), 64)
    m.voar_para(-500, -500)
    _voar(m)
    assert m.x >= 0 and m.y >= 64 - 1.5


def test_encerrar_voo_desce_ao_chao_e_pegar_cancela():
    m = Mundo((0, 0, 1920, 1040), 64)
    m.voar_para(900, 300)
    _voar(m)
    m.encerrar_voo()
    assert m.voando
    _voar(m)
    assert m.estado == "chao" and m.y == 1040
    m.voar_para(900, 300)
    m.pegar(900, 300, 0.0)
    assert m.estado == "arrastado" and not m.voando


def test_voar_so_do_chao_ou_janela():
    m = Mundo((0, 0, 1920, 1040), 64)
    m.pegar(900, 500, 0.0)
    m.voar_para(100, 100)
    assert m.estado == "arrastado"


def test_altura_extra_levanta_o_chao():
    m = Mundo((0, 0, 1920, 1040), 64)
    m.colocar(900)
    assert m.y == 1040
    m.altura_extra = 20.0
    m.andar_para(950)
    for _ in range(30):
        m.passo(1 / 60)
    assert m.y == 1020
    m.altura_extra = 0.0
    for _ in range(5):
        m.passo(1 / 60)
    assert m.y == 1040


def test_frear_no_ar_para_e_desce_devagar():
    m = novo()
    levantar(m, 960, 400)
    assert m.estado == "ar" and m.acima_do_chao == pytest.approx(640, abs=5)
    assert m.frear_no_ar()
    assert m.estado == "helice" and m.no_ar
    rodar(m, 0.5)
    assert abs(m.vel[0]) < 50 and 0 < m.vel[1] <= 140 * 1.01      # desce devagar
    eventos = rodar(m, 6)
    assert m.estado == "chao" and m.y == pytest.approx(1040) and ("pousou", 0.0) in eventos


def test_freio_amortece_o_arremesso():
    m = novo()
    m.pegar(m.x, m.y, 0.0)
    m.arrastar(400, 500, 0.5)
    for i in range(1, 7):
        m.arrastar(400 + i * 200 / 6, 500, 0.5 + i * 0.1 / 6)
    m.soltar(0.6)
    rodar(m, DT)
    x0 = m.x
    assert m.frear_no_ar()
    rodar(m, 1.0)
    assert m.x - x0 < 250                        # sem o freio, andaria uns 2000 px


def test_frear_so_no_ar():
    m = novo()
    assert not m.frear_no_ar() and m.estado == "chao"


def test_pegar_no_meio_do_freio_volta_a_cair_normal():
    m = novo()
    levantar(m, 960, 400)
    m.frear_no_ar()
    rodar(m, 0.1)
    levantar(m, 960, 400, t=1.0)
    rodar(m, 0.3)
    assert m.estado == "ar" and m.vel[1] > 300


def test_subir_e_sair_pelo_topo():
    m = novo()
    m.subir_e_sair()
    eventos = []
    for _ in range(60 * 20):
        eventos += m.passo(DT)
        if ("saiu_topo", 0.0) in eventos:
            break
    assert ("saiu_topo", 0.0) in eventos and m.fora_do_topo
    assert m.estado == "helice" and ("pousou", 0.0) not in eventos
    rodar(m, 1.0)                                   # fica lá em cima, parado
    assert m.fora_do_topo and m.estado == "helice"


def test_subir_e_sair_de_cima_da_janela():
    m = novo()
    m.definir_janela(Superficie(800, 1100, 600, "j"))
    m.voar_para(950, 600)
    rodar(m, 6)
    assert m.estado == "janela"
    m.subir_e_sair()
    assert ("saiu_topo", 0.0) in rodar(m, 10) and m.fora_do_topo


def test_encerrar_voo_cancela_a_saida():
    m = novo()
    m.subir_e_sair()
    rodar(m, 0.3)
    m.encerrar_voo()
    assert ("saiu_topo", 0.0) not in rodar(m, 10)
    assert not m.fora_do_topo


def test_sair_pelo_topo_ignora_a_leitura_de_janela():
    m = novo()
    m.subir_e_sair()
    eventos = []
    for i in range(60 * 20):
        if i % 6 == 0:
            m.definir_janela(None)              # o app lê a tela a cada 100 ms: sem janela
        eventos += m.passo(DT)
        if ("saiu_topo", 0.0) in eventos:
            break
    assert ("saiu_topo", 0.0) in eventos and m.fora_do_topo


def test_voo_livre_nao_cai_sem_janela_ativa():
    """Janela maximizada ou área de trabalho em foco: o app manda definir_janela(None) a cada
    100 ms. O passeio voando não pode ser derrubado por isso."""
    m = Mundo((0, 0, 1920, 1040), 64)
    m.voar_para(1200, 500)
    for _ in range(60):
        m.definir_janela(None)
        m.passo(1 / 60)
    assert m.estado == "helice" and m.y < 1040 - 100


def test_voo_livre_para_a_janela_que_sumiu_desce_ao_chao():
    m = Mundo((0, 0, 1920, 1040), 64)
    m.definir_janela(Superficie(500, 1300, 300, "j"))
    m.voar_para(900, 300)
    m.passo(1 / 60)
    m.definir_janela(None)
    assert m.estado == "helice" and m.voando
    _voar(m)
    assert m.estado == "chao" and m.y == 1040


# ------------------------------------------------------------------ giro no próprio eixo
import math  # noqa: E402

from blip_desktop import giro  # noqa: E402
from blip_desktop.rosto import MAO_REPOUSO_DX, MAO_REPOUSO_Y, Rosto, ponta_antena_u  # noqa: E402


def _pendurar(m, presa, segundos=3.0, t0=0.0, mexer=None):
    """Pega pelo ponto `presa` (u do corpo), levanta 300 px em meio segundo e segura (ou
    `mexer(t)` -> dx)."""
    u = m.lado / 26
    gx = m.x + (presa[0] - 13.0) * u
    gy = m.y - (25.0 - presa[1]) * u
    m.pegar(gx, gy, t0, presa=presa)
    t = t0
    eventos = []
    for _ in range(round(segundos / DT)):
        t += DT
        m.arrastar(gx + (mexer(t) if mexer else 0.0), gy - 300 * min(1.0, (t - t0) / 0.5), t)
        eventos += m.passo(DT)
    return t, eventos


@pytest.mark.parametrize("lado", [-1, 1])
def test_pego_pela_antena_pende_para_o_lado_dela(lado):
    m = novo()
    _pendurar(m, ponta_antena_u(Rosto(), 0.0, lado))
    assert m.estado == "arrastado" and m.pendurado
    assert -lado * m.ang > 0.3 and abs(m.ang) < 1.2
    assert m.ponto_preso is not None


def test_pego_pela_patinha_fica_de_ponta_cabeca():
    m = novo()
    _pendurar(m, (13.0 + MAO_REPOUSO_DX, MAO_REPOUSO_Y))
    assert abs(giro.normal(m.ang)) > 2.3


def test_pego_pela_cabeca_fica_em_pe_e_balanca_pouco():
    m = novo()
    m.pegar(m.x, m.y - 30, 0.0)
    t, angs = 0.0, []
    for i in range(round(2.0 / DT)):
        t += DT
        m.arrastar(m.x + (20 if i % 20 < 10 else -20), m.y - 30, t)
        m.passo(DT)
        angs.append(abs(m.ang))
    assert max(angs) <= 0.3 and not m.pendurado


def _ate_parar(m, segundos=8.0):
    eventos = []
    for _ in range(round(segundos / DT)):
        eventos += m.passo(DT)
        if m.estado == "chao" and m.ang == 0.0 and any(e[0] in ("levantou", "pousou") for e in eventos):
            break
    return [e[0] for e in eventos]


def test_solto_balancando_da_antena_cai_girando_tomba_e_levanta():
    m = novo()
    t, _ = _pendurar(m, ponta_antena_u(Rosto(), 0.0, -1), 1.6, mexer=lambda t: 260 * math.sin(t * 9))
    m.soltar(t)
    assert m.estado == "ar" and m.giro != 0.0
    ev = _ate_parar(m)
    assert m.estado == "chao" and m.ang == 0.0 and m.y == pytest.approx(1040)
    assert "tombou" in ev


def test_jogado_pela_cabeca_cai_em_pe_como_sempre():
    m = novo()
    m.pegar(m.x, m.y - 30, 0.0)
    m.arrastar(m.x + 200, m.y - 400, 0.05)
    m.passo(0.05)
    m.arrastar(m.x + 260, m.y - 60, 0.1)
    m.passo(0.05)
    m.soltar(0.1)
    ev = _ate_parar(m)
    assert "tombou" not in ev and "pousou" in ev and m.ang == 0.0


def test_tombar_deita_espera_e_levanta_sozinho():
    m = novo()
    m.tombar(0.0, -260.0, 7.0)                 # (outros impulsos rolam e caem de pé: vale também)
    ev, deitado = [], False
    for _ in range(round(8 / DT)):
        ev += [e[0] for e in m.passo(DT)]
        deitado |= m.deitado
        if "levantou" in ev:
            break
    assert ev.index("tombou") < ev.index("deitou") < ev.index("levantou")
    assert deitado and m.estado == "chao" and m.ang == 0.0 and m.y == pytest.approx(1040)


def test_deitado_nao_afunda_quando_a_area_muda():
    m = novo()
    m.tombar(0.0, -200.0, 12.0)
    for _ in range(round(3 / DT)):
        m.passo(DT)
        if m.deitado:
            break
    assert m.deitado
    m.definir_area((0, 0, 1920, 1000))
    assert m.cy + giro.fundo(m.ang, m.u) <= 1000 + 1e-6


def test_levantar_em_segura_deitado():
    m = novo()
    m.tombar(0.0, -200.0, 12.0)
    for _ in range(round(3 / DT)):
        m.passo(DT)
        if m.deitado:
            break
    m.levantar_em(5.0)
    rodar(m, 3.0)
    assert m.deitado
    m.levantar()
    rodar(m, 1.0)
    assert m.estado == "chao" and m.ang == 0.0


def test_deitado_na_janela_cai_quando_ela_some():
    m = novo()
    sup = Superficie(700, 1300, 600, "j")
    m.definir_janela(sup)
    m.x = 960
    m.y = 560
    m.tombar(0.0, 0.0, 9.0)
    for _ in range(round(3 / DT)):
        m.passo(DT)
        if m.deitado:
            break
    assert m.deitado and m.cy + giro.fundo(m.ang, m.u) == pytest.approx(600, abs=1)
    m.definir_janela(None)
    assert m.estado == "ar"
    _ate_parar(m)
    assert m.estado == "chao" and m.y == pytest.approx(1040)


def test_colocar_endireita():
    m = novo()
    m.tombar(0.0, -200.0, 12.0)
    rodar(m, 0.3)
    m.colocar(500)
    assert m.estado == "chao" and m.ang == 0.0 and m.giro == 0.0


def test_ponto_preso_estica_no_chao_e_escapa():
    m = novo()
    presa = ponta_antena_u(Rosto(), 0.0, 1)
    u = m.lado / 26
    gx, gy = m.x + (presa[0] - 13.0) * u, m.y - (25.0 - presa[1]) * u
    m.pegar(gx, gy, 0.0, presa=presa)
    t, ev = 0.0, []
    for i in range(round(1.5 / DT)):
        t += DT
        m.arrastar(gx, gy + min(1.0, t) * 220, t)
        ev += [e[0] for e in m.passo(DT)]
        assert m.cy + giro.fundo(m.ang, m.u) <= 1040 + 1e-6
    assert "escapou" in ev
