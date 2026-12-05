import math

import pytest
from PySide6.QtGui import QImage, QPainter
from PySide6.QtWidgets import QApplication

from blip_desktop.aderecos import Aviao, Bola
from blip_desktop.desenho_aderecos import desenhar_adereco

AREA = (0, 0, 1920, 1040)
DT = 1 / 60


def rodar_ate(obj, cond, limite, *args):
    t = 0.0
    while not cond() and t < limite:
        obj.passo(DT, *args)
        t += DT
    return t


def test_bola_rola_e_para():
    b = Bola(960, 1033, 7)
    b.chutar(600, -200)
    t = rodar_ate(b, lambda: b.parada, 10, AREA)
    assert b.parada and t < 8
    assert 7 <= b.x <= 1920 - 7 and b.y == pytest.approx(1040 - 7)


def test_bola_quica_na_parede_e_fica_dentro():
    b = Bola(1880, 1033, 7)
    b.chutar(900, -300)
    rodar_ate(b, lambda: b.vx < 0, 2, AREA)
    assert b.vx < 0 and b.x <= 1920 - 7
    rodar_ate(b, lambda: b.parada, 10, AREA)
    assert 7 <= b.x <= 1913


def test_peteleco_empurra_para_longe_do_clique():
    b = Bola(500, 1033, 7)
    rodar_ate(b, lambda: b.parada, 2, AREA)
    b.peteleco(490, 1036)
    assert b.vx > 0 and b.vy < 0 and not b.parada


def test_dt_grande_nao_atravessa():
    b = Bola(500, 500, 7)
    b.passo(5.0, AREA)
    assert b.y <= 1040 - 7 + 1e-6


def test_aviao_pousa():
    for direcao in (-1, 1):
        for x0 in (60, 960, 1860):
            a = Aviao(x0, 960, direcao, 1.0, AREA)
            t = rodar_ate(a, lambda: a.pousou, 8)
            assert a.pousou and t < 6, (direcao, x0, t)
            assert 0 <= a.x <= 1920 and a.y <= 1040


def test_aviao_derrubado_cai_rapido():
    a = Aviao(960, 900, 1, 1.0, AREA)
    a.passo(0.5)
    a.derrubar()
    t = rodar_ate(a, lambda: a.pousou, 4)
    assert a.pousou and t < 1.5


@pytest.fixture(scope="module")
def qapp():
    return QApplication.instance() or QApplication([])


@pytest.mark.parametrize("nome", ["bola", "cafe", "livro", "vassoura", "lupa", "aviao", "balao", "skate", "pipa", "tinta"])
def test_desenho_aderecos_sem_erro(qapp, nome):
    img = QImage(120, 120, QImage.Format.Format_ARGB32_Premultiplied)
    img.fill(0)
    p = QPainter(img)
    p.translate(60, 60)
    desenhar_adereco(p, nome, 64 / 26, {"t": 0.7, "pagina": 0.4, "angulo": 0.3, "varre": 0.5})
    p.end()
    assert any(img.pixelColor(x, y).alpha() > 0 for x in range(0, 120, 2) for y in range(0, 120, 2))


# ------------------------------------------------------------------ pegar e arrastar
from blip_desktop.aderecos import Livro  # noqa: E402

U = 64 / 26


def test_bola_na_mao_segue_e_arremessa():
    b = Bola(500, 500, 7, 1.0)
    b.pegar(500, 500)
    for i in range(30):
        b.arrastar(500 + i * 20, 500)
        b.passo(DT, AREA)
    assert b.pego and b.x > 1000
    b.soltar()
    assert not b.pego and b.vx > 800
    rodar_ate(b, lambda: b.parada, 10, AREA)
    assert b.parada


def test_soltar_parado_nao_arremessa():
    b = Bola(500, 500, 7, 1.0)
    b.pegar(500, 500)
    for i in range(20):
        b.arrastar(500 + i * 20, 500)
        b.passo(DT, AREA)
    for _ in range(20):                   # parou de mexer antes de soltar
        b.passo(DT, AREA)
    b.soltar()
    assert abs(b.vx) < 40


def test_arremesso_tem_teto():
    b = Bola(100, 500, 7, 1.0)
    b.pegar(100, 500)
    b.arrastar(1800, 500)
    b.passo(DT, AREA)
    b.soltar()
    assert abs(b.vx) <= 3200 + 1


@pytest.mark.parametrize("aberto", [False, True])
@pytest.mark.parametrize("angulo,vx", [(0.0, 0), (0.3, 300), (1.2, -400), (2.5, 800), (0.8, 2000)])
def test_livro_cai_e_pousa_dentro_da_tela(angulo, vx, aberto):
    l = Livro(960, 300, U, 1.0, aberto)
    l.angulo, l.vx = angulo, vx
    t = rodar_ate(l, lambda: l.parada, 10, AREA)
    assert l.parada and t < 6
    for rx, ry in l.cantos():
        assert -1 <= l.x + rx <= 1921 and l.y + ry <= 1040 + 1


def test_livro_deixado_cair_de_chapa_nao_rodopia():
    l = Livro(960, 300, U, 1.0)
    rodar_ate(l, lambda: l.parada, 10, AREA)
    assert l.parada and abs(l.angulo) < 0.01 and l.y == pytest.approx(1040 - l.h / 2, abs=1.0)


def test_livro_abre_e_muda_de_tamanho():
    l = Livro(960, 1000, U, 1.0)
    rodar_ate(l, lambda: l.parada, 10, AREA)
    w = l.w
    l.alternar()
    assert l.aberto and l.w > w * 1.5 and not l.parada and l.vy < 0
    rodar_ate(l, lambda: l.parada, 10, AREA)
    assert l.pagina == 1.0
    l.alternar()
    assert not l.aberto and l.pagina == 0.0


def test_livro_arremessado_gira():
    l = Livro(500, 800, U, 1.0)
    l.pegar(500, 800)
    for i in range(20):
        l.arrastar(500 + i * 25, 800)
        l.passo(DT, AREA)
    l.soltar()
    assert abs(l.giro) > 1.0


def test_aviao_arremessado_planeia_para_o_lado_do_arremesso():
    a = Aviao(960, 500, 1, 1.0, AREA)
    a.pegar(960, 500)
    for i in range(10):
        a.arrastar(960 - i * 40, 500)
        a.passo(DT)
    a.soltar()
    assert not a.caindo and a.dir == -1 and a.vx < 0
    x0 = a.x
    for _ in range(30):
        a.passo(DT)
    assert a.x < x0 - 100
    rodar_ate(a, lambda: a.pousou, 10)
    assert a.pousou


def test_aviao_solto_devagar_cai():
    a = Aviao(960, 500, 1, 1.0, AREA)
    a.pegar(960, 500)
    a.passo(DT)
    a.soltar()
    assert a.caindo
    rodar_ate(a, lambda: a.pousou, 5)
    assert a.pousou


def test_aviao_pousado_pode_ser_pego_de_novo():
    a = Aviao(960, 1000, 1, 1.0, AREA)
    rodar_ate(a, lambda: a.pousou, 10)
    a.pegar(a.x, a.y)
    assert a.pego and not a.pousou and not a.em_repouso


# ------------------------------------------------------------------ objetos que respondem e avisam
from blip_desktop.aderecos import FABRICAS  # noqa: E402


def test_fabricas_na_ordem_do_menu():
    assert list(FABRICAS)[:3] == ["bola", "livro", "aviao"]
    assert FABRICAS["aviao"][0] == "Avião"


@pytest.mark.parametrize("nome", ["bola", "livro", "aviao"])
def test_fabrica_cria_objeto_com_nome(nome):
    o = FABRICAS[nome][1](500, 500, U, 1.0, AREA)
    assert o.nome == nome and o.avisos() == []


def test_clicar_bola_avisa_fala_e_esvazia():
    b = Bola(500, 500, 7, 1.0)
    b.clicar(490, 500)
    assert b.vx > 0
    assert ("fala", "bola_peteleco", 0.5) in b.avisos()
    assert b.avisos() == []


def test_livro_clicar_abre_e_nao_surpreende():
    lv = Livro(500, 500, U)
    lv.clicar(500, 500)
    assert lv.aberto and not lv.surpreende
    assert ("fala", "livro_abriu", 0.6) in lv.avisos()
    assert lv.estado_desenho()["aberto"] is True


def test_aviao_voando_clicado_cai_e_avisa():
    a = Aviao(500, 300, 1, 1.0, AREA)
    a.passo(0.2)
    a.clicar(500, 300)
    assert a.caindo and ("fala", "aviao_caiu", 0.6) in a.avisos()
    assert a.estado_desenho()["lado"] == 1


# ------------------------------------------------------------------ balão de festa
from blip_desktop.aderecos import BALAO_MURCHA_S, BalaoFesta  # noqa: E402


def passar(obj, s, dt=DT, area=AREA):
    for _ in range(round(s / dt)):
        obj.passo(dt, area)


def test_balao_no_menu_depois_do_aviao():
    assert list(FABRICAS)[3] == "balao" and FABRICAS["balao"][0] == "Balão"


@pytest.mark.parametrize("lado", [48, 88])
def test_balao_sobe_ate_o_teto_e_assenta(lado):
    k, u = lado / 64, lado / 26
    b = BalaoFesta(900, 700, u, k, AREA)
    passar(b, 7.0)
    assert AREA[1] <= b.y < AREA[1] + 6 * u
    assert not b.em_repouso
    passar(b, 4.5)
    assert b.em_repouso and AREA[0] < b.x < AREA[2]


def test_balao_murcha_e_desce_ao_chao():
    b = BalaoFesta(900, 700, U, 1.0, AREA)
    passar(b, 6.0 + BALAO_MURCHA_S)
    assert b.murcho and not b.em_repouso
    passar(b, 25.0)
    assert b.em_repouso and b.y > AREA[3] - 80


def test_balao_arremessado_desacelera_e_volta_a_subir():
    b = BalaoFesta(900, 600, U, 1.0, AREA)
    b.pegar(900, 600)
    for i in range(10):
        b.arrastar(900 + i * 25, 600)
        b.passo(DT, AREA)
    b.soltar()
    assert b.vx > 300
    passar(b, 2.0)
    assert abs(b.vx) < 30 and b.vy < 0


def test_balao_pego_murcho_continua_murcho():
    b = BalaoFesta(900, 700, U, 1.0, AREA)
    passar(b, 6.0 + BALAO_MURCHA_S)
    b.pegar(b.x, b.y)
    b.arrastar(900, 500)
    b.passo(DT, AREA)
    b.soltar()
    passar(b, 1.0)
    assert b.murcho and b.vy >= 0


def test_balao_clicado_estoura_e_avisa_acabou_uma_vez():
    b = BalaoFesta(900, 500, U, 1.0, AREA)
    b.clicar(900, 500)
    b.clicar(900, 500)
    assert "estouro" in b.estado_desenho()
    passar(b, 0.6)
    avisos = b.avisos()
    assert avisos.count(("acabou",)) == 1
    assert avisos.count(("fala", "balao_estourou", 1.0)) == 1
    passar(b, 0.6)
    assert b.avisos() == []


def test_balao_dt_grande_nao_atravessa_teto():
    b = BalaoFesta(900, 300, U, 1.0, AREA)
    b.vy = -3000
    passar(b, 5.0, dt=0.1)
    assert b.y >= AREA[1]


@pytest.mark.parametrize("estado", [{"murcho": 1.0}, {"estouro": 0.5}, {"icone": True}, {"fio": 0.6}])
def test_desenho_balao_em_cada_estado(qapp, estado):
    img = QImage(120, 120, QImage.Format.Format_ARGB32_Premultiplied)
    img.fill(0)
    p = QPainter(img)
    p.translate(60, 60)
    desenhar_adereco(p, "balao", 64 / 26, estado)
    p.end()
    assert any(img.pixelColor(x, y).alpha() > 0 for x in range(0, 120, 2) for y in range(0, 120, 2))


# ------------------------------------------------------------------ skate
from blip_desktop.aderecos import Skate  # noqa: E402


def _skate_no_chao(x=300.0, lado=64):
    u, k = lado / 26, lado / 64
    s = Skate(x, AREA[3] - 40, u, k)
    passar(s, 1.0)
    assert s.no_chao and s.em_repouso
    return s


def test_skate_no_menu_depois_do_balao():
    assert list(FABRICAS)[4] == "skate" and FABRICAS["skate"][0] == "Skate"


def test_skate_tem_um_e_meio_do_tamanho_antigo():
    from blip_desktop.aderecos import SKATE_MEIO
    assert SKATE_MEIO == pytest.approx(8.25)


def test_skate_rola_mais_longe_que_a_bola():
    s = _skate_no_chao()
    b = Bola(300, AREA[3] - 7, 7, 1.0)
    passar(b, 1.0)
    s.vx = b.vx = 900
    passar(s, 2.0)
    passar(b, 2.0)
    assert s.x > b.x + 300


@pytest.mark.parametrize("lado", [48, 88])
def test_skate_bate_na_parede_volta_gira_e_fica_dentro(lado):
    s = _skate_no_chao(AREA[2] - 200, lado)
    s.vx = 1500 * lado / 64
    giros = []
    for _ in range(60):
        s.passo(DT, AREA)
        giros.append(s.estado_desenho().get("giro", 0.0))
    assert s.vx < 0 and AREA[0] < s.x < AREA[2]
    assert max(giros) > 0


def test_kickflip_pula_e_volta_parado_de_rodas_para_baixo():
    s = _skate_no_chao()
    y0 = s.y
    s.clicar(s.x, s.y)
    assert ("fala", "skate_kickflip", 0.5) in s.avisos()
    passar(s, 0.15)
    assert s.y < y0 - 10 and 0 < s.estado_desenho()["flip"] < 1
    passar(s, 3.0)
    assert s.em_repouso and s.estado_desenho().get("flip", 0.0) == 0.0 and abs(s.y - y0) < 1


def test_clique_no_ar_nao_faz_kickflip():
    s = Skate(300, 300, U, 1.0)
    s.clicar(300, 300)
    assert s.avisos() == [] and "flip" not in s.estado_desenho()


def test_skate_arremessado_chega_a_repouso():
    s = Skate(900, 500, U, 1.0)
    s.pegar(900, 500)
    for i in range(10):
        s.arrastar(900 + i * 40, 480)
        s.passo(DT, AREA)
    s.soltar()
    passar(s, 15.0)
    assert s.em_repouso and AREA[0] < s.x < AREA[2]


@pytest.mark.parametrize("dt", [DT, 0.1])
def test_skate_jogado_para_cima_nao_passa_do_teto(dt):
    s = Skate(900, 200, U, 1.0)
    s.vy = -4000
    ys = []
    for _ in range(int(2.0 / dt)):
        s.passo(dt, AREA)
        ys.append(s.y)
    assert min(ys) >= AREA[1]


def test_skate_dt_grande_nao_atravessa():
    s = Skate(900, 300, U, 1.0)
    s.vx, s.vy = 4000, 3000
    passar(s, 5.0, dt=0.1)
    assert AREA[0] < s.x < AREA[2] and s.y <= AREA[3]


# ------------------------------------------------------------------ pipa
from blip_desktop.aderecos import PIPA_ALTO, PIPA_LINHA, Pipa  # noqa: E402


def test_pipa_no_menu_depois_do_skate():
    assert list(FABRICAS)[5] == "pipa" and FABRICAS["pipa"][0] == "Pipa"


def _ancora(p):
    a = p.estado_desenho()["inclina"]
    return -math.sin(a) * PIPA_ALTO, math.cos(a) * PIPA_ALTO


def test_pipa_solta_no_ar_cai_e_fica_deitada():
    p = Pipa(900, 600, U, 1.0)
    passar(p, 2.5)
    assert p.deitada and p.estado_desenho()["deitada"]
    passar(p, 3.0)
    assert abs(abs(p.estado_desenho()["inclina"]) - math.pi / 2) < 0.05     # de lado no chão
    assert p.em_repouso


def test_pipa_cai_bem_mais_rapido_que_antes():
    p = Pipa(900, AREA[3] - 300, U, 1.0)
    passar(p, 2.5)
    assert p.no_chao


@pytest.mark.parametrize("lado", [48, 88])
def test_pipa_pousa_dentro_da_area_e_assenta(lado):
    p = Pipa(900, 300, lado / 26, lado / 64)
    passar(p, 25.0)
    assert p.em_repouso and AREA[0] < p.x < AREA[2] and p.y < AREA[3]
    cauda = p.estado_desenho()["cauda"]
    assert len(cauda) >= 4 and all(p.y + dy * lado / 26 <= AREA[3] + 0.5 for _, dy in cauda)


@pytest.mark.parametrize("vx", [0.0, 300.0])
def test_cauda_da_pipa_fica_estendida_no_chao(vx):
    p = Pipa(900, 600, U, 1.0)
    p.vx = vx
    passar(p, 25.0)
    assert p.em_repouso
    xs = [dx for dx, _ in p.estado_desenho()["cauda"]]
    assert max(xs) - min(xs) > 4.0          # em u: deitada, não amontoada num ponto
    pts = [_ancora(p)] + list(p.estado_desenho()["cauda"])
    for (ax, ay), (bx, by) in zip(pts, pts[1:]):
        assert math.hypot(bx - ax, by - ay) > 1.0


def _empinar(p, x0, y0, passos=120, dx=2.0):
    p.pegar(x0, y0)
    for i in range(passos):
        p.arrastar(x0 + i * dx, y0)
        p.passo(DT, AREA)


def test_pipa_com_linha_voa_acima_da_mao():
    p = Pipa(900, 900, U, 1.0)
    _empinar(p, 900, 900)
    L = PIPA_LINHA * 26 * U
    assert p.segura is not None and not p.deitada
    assert p.y < 900 - 0.6 * L
    assert math.hypot(p.x - p.segura[0], p.y - p.segura[1]) <= L + 1


def test_pipa_fica_atras_de_quem_anda():
    p = Pipa(900, 900, U, 1.0)
    _empinar(p, 900, 900, dx=4.0)                         # andando para a direita
    assert p.x < p.segura[0]


def test_parado_a_pipa_baixa_um_pouco_mas_nao_cai():
    p = Pipa(900, 900, U, 1.0)
    _empinar(p, 900, 900, dx=4.0)
    y_andando = p.y
    for _ in range(240):
        p.arrastar(*p.segura)
        p.passo(DT, AREA)
    L = PIPA_LINHA * 26 * U
    assert y_andando < p.y < p.segura[1] - 0.5 * L


def test_velocidade_da_mao_cai_quando_a_mao_para():
    p = Pipa(900, 900, U, 1.0)
    _empinar(p, 900, 900, passos=60, dx=8.0)          # ~480 px/s
    assert p.velocidade_mao > 200
    for _ in range(60):                                 # o mouse parou: nenhum evento novo
        p.passo(DT, AREA)
    assert abs(p.velocidade_mao) < 30


def test_velocidade_da_mao_e_por_segundo_nao_por_evento():
    p = Pipa(900, 900, U, 1.0)
    p.pegar(900, 900)
    x = 900.0
    for _ in range(60):                                 # mouse rápido: 8 eventos de 1 px por quadro
        for _ in range(8):
            x += 1
            p.arrastar(x, 900)
        p.passo(DT, AREA)
    assert p.velocidade_mao > 300                       # 480 px/s


def test_mao_parada_sem_eventos_a_pipa_baixa():
    p = Pipa(900, 900, U, 1.0)
    _empinar(p, 900, 900, dx=6.0)
    y_andando = p.y
    for _ in range(240):
        p.passo(DT, AREA)
    assert p.y > y_andando + 5


def test_soltar_a_linha_derruba_a_pipa():
    p = Pipa(900, 900, U, 1.0)
    _empinar(p, 900, 900)
    p.avisos()
    p.soltar()
    assert ("fala", "pipa_caiu", 0.3) in p.avisos() and p.segura is None
    passar(p, 5.0)
    assert p.deitada and p.em_repouso


@pytest.mark.parametrize("cx,cy", [(5, 5), (1915, 30), (960, -200), (1919, 1039)])
def test_pipa_empinada_no_canto_fica_dentro(cx, cy):
    p = Pipa(900, 900, U, 1.0)
    p.pegar(900, 900)
    for i in range(1, 61):
        p.arrastar(900 + (cx - 900) * i / 60, 900 + (cy - 900) * i / 60)
        p.passo(DT, AREA)
    for _ in range(120):
        p.arrastar(cx, cy)
        p.passo(DT, AREA)
    assert AREA[0] <= p.x <= AREA[2] and AREA[1] <= p.y <= AREA[3]
    assert math.hypot(p.x - cx, p.y - cy) > 0


def test_clique_na_pipa_caida_da_pulinho():
    p = Pipa(900, 600, U, 1.0)
    passar(p, 5.0)
    y0 = p.y
    p.clicar(p.x, p.y)
    passar(p, 0.15)
    assert p.y < y0 - 5
    passar(p, 4.0)
    assert p.deitada


def test_pipa_dt_grande_nao_atravessa():
    p = Pipa(900, 300, U, 1.0)
    p.vx, p.vy = 4000, -3000
    passar(p, 5.0, dt=0.1)
    assert AREA[0] < p.x < AREA[2] and AREA[1] <= p.y <= AREA[3]


# ------------------------------------------------------------------ bomba de tinta
from blip_desktop.aderecos import TINTA_R, BombaTinta  # noqa: E402


def _tipos(avisos):
    return [a[0] for a in avisos]


def test_tinta_no_menu_por_ultimo():
    assert list(FABRICAS)[-6:] == ["tinta", "papel", "rabisco", "carta", "caixa", "embrulho"] and FABRICAS["tinta"][0] == "Tinta"


def test_bomba_jogada_estoura_uma_vez_no_chao():
    b = BombaTinta(900, 500, U, 1.0, cor=3)
    b.vx = 300
    passar(b, 1.5)
    av = b.avisos()
    assert _tipos(av).count("mancha") == 1 and _tipos(av).count("acabou") == 1
    mancha = next(a for a in av if a[0] == "mancha")
    assert mancha[3] == 3 and abs(mancha[2] - AREA[3]) < 20
    passar(b, 1.0)
    assert b.avisos() == []


def test_bomba_pousada_devagar_nao_estoura():
    b = BombaTinta(900, AREA[3] - TINTA_R * U - 3, U, 1.0)
    passar(b, 3.0)
    assert "mancha" not in _tipos(b.avisos()) and b.em_repouso


def test_bomba_clicada_estoura():
    b = BombaTinta(900, AREA[3] - TINTA_R * U - 3, U, 1.0)
    passar(b, 1.0)
    b.clicar(b.x, b.y)
    assert _tipos(b.avisos()).count("mancha") == 1


@pytest.mark.parametrize("lado", [48, 88])
def test_bomba_estoura_na_parede_dentro_da_area(lado):
    b = BombaTinta(AREA[2] - 200, 300, lado / 26, lado / 64)
    b.vx = 2000 * lado / 64
    passar(b, 0.3)
    m = next(a for a in b.avisos() if a[0] == "mancha")
    assert AREA[0] <= m[1] <= AREA[2] and m[2] < 400


def test_bomba_dt_grande_nao_atravessa():
    b = BombaTinta(900, 300, U, 1.0)
    b.vx, b.vy = 100, 100
    passar(b, 3.0, dt=0.1)
    assert b.y <= AREA[3]


# ------------------------------------------------------------ presente
from blip_desktop.aderecos import CaixaPapelao, Papel, PapelPresente, Rabisco  # noqa: E402

AREA_P = (0, 0, 1920, 1040)


def test_caixa_embrulha_so_fechada():
    c = CaixaPapelao(100, 100, 1)
    assert c.embrulhar(5) and c.embrulho == 1
    assert not c.embrulhar(2)                         # já embrulhada
    c2 = CaixaPapelao(100, 100, 1)
    c2.alternar()
    assert not c2.embrulhar(0)                        # aberta
    c3 = CaixaPapelao(100, 100, 1)
    c3.enviar()
    assert not c3.embrulhar(0)                        # indo embora


def test_embrulhada_nao_abre_nem_aceita():
    c = CaixaPapelao(100, 100, 1)
    c.embrulhar(0)
    c.alternar()
    assert not c.aberta and not c.por({"tipo": "bola"})


def test_rasgar_e_depois_abrir_dois_cliques():
    c = CaixaPapelao(100, 100, 1)
    c.embrulhar(2)
    c.de = "Ana"
    c.conteudo = [{"tipo": "bola"}]
    c.clicar(100, 100)
    assert c.embrulho is None and not c.aberta and ("rasgou",) in c.avisos()
    assert c.estado_desenho()["rasgado"] == 2 and not c.parada
    c.clicar(100, 100)                                # ainda na cena: nada
    assert not c.aberta and c.avisos() == []
    for _ in range(90):
        c.passo(1 / 60, AREA_P)
    assert c.estado_desenho()["rasgo"] == 1.0
    c.clicar(c.x, c.y)
    assert c.aberta and ("espalhar",) in c.avisos()


def test_presente_que_chega_avisa_pouso_de_presente():
    c = CaixaPapelao(100, 100, 1)
    c.de = "Ana"
    c.embrulhar(1)
    for _ in range(240):
        c.passo(1 / 60, AREA_P)
    assert ("pousou", "presente") in c.avisos()


def test_folhas_novas():
    r = Rabisco(10, 10, 1)
    assert not isinstance(r, Papel) and r.menu == "rabiscar" and "pontos" in r.estado_desenho()
    e = PapelPresente(10, 10, 1)
    assert e.nome == "embrulho" and e.menu == "" and e.estado_desenho()["estampa"] == 0
    p = Papel(10, 10, 1)
    assert set(p.estado_desenho()) == {"escrito", "inclina", "de", "deitado"}


from blip_desktop import rabisco as _r  # noqa: E402

_ESTADOS_NOVOS = [
    ("rabisco", {"pontos": _r.VAZIO}),
    ("rabisco", {"pontos": "5" * 1536, "de": "Ana"}),
    ("rabisco", {"pontos": "lixo", "icone": True}),
    ("rabisco", {}),
    *[("embrulho", {"estampa": e}) for e in range(4)],
    ("embrulho", {"estampa": 99}),
    *[("caixa", {"embrulho": e}) for e in range(4)],
    *[("caixa", {"rasgo": r, "rasgado": 1}) for r in (0.0, 0.5, 1.0)],
    ("caixa", {"rasgo": 0.5, "rasgado": None}),
    ("caixa", {"embrulho": 2, "de": "Ana", "balanco": 0.5}),
]


@pytest.mark.parametrize("nome,estado", _ESTADOS_NOVOS)
def test_desenho_rabisco_e_presente(qapp, nome, estado):
    img = QImage(200, 200, QImage.Format.Format_ARGB32)
    img.fill(0)
    p = QPainter(img)
    p.translate(100, 100)
    desenhar_adereco(p, nome, 64 / 26, estado)
    p.end()
    assert any(img.pixel(x, y) >> 24 for x in range(0, 200, 4) for y in range(0, 200, 4))


def test_chapeu_cai_e_assenta():
    from blip_desktop.aderecos import Chapeu
    c = Chapeu(500, 100, 2.5, 1.0, "touca")
    for _ in range(600):
        c.passo(1 / 60, (0, 0, 1920, 1040))
    assert c.no_chao and c.parada and c.estado_desenho()["modelo"] == "touca"
