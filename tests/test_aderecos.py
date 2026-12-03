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


@pytest.mark.parametrize("nome", ["bola", "cafe", "livro", "vassoura", "lupa", "aviao"])
def test_desenho_aderecos_sem_erro(qapp, nome):
    img = QImage(120, 120, QImage.Format.Format_ARGB32_Premultiplied)
    img.fill(0)
    p = QPainter(img)
    p.translate(60, 60)
    desenhar_adereco(p, nome, 64 / 26, {"t": 0.7, "pagina": 0.4, "angulo": 0.3, "varre": 0.5})
    p.end()
    assert any(img.pixelColor(x, y).alpha() > 0 for x in range(0, 120, 2) for y in range(0, 120, 2))
