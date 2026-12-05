import dataclasses
import random

import pytest
from PySide6.QtGui import QColor, QGuiApplication, QImage, QPainter

from blip_desktop.animacao import Animador
from blip_desktop.corpo import COR_OLHOS, COR_ROSA, COR_VISOR, desenhar_blip
from blip_desktop.rosto import Humor

_app = QGuiApplication.instance() or QGuiApplication([])
LADO = 64


def quadro(h=Humor.NORMAL, **kw):
    a = Animador(random.Random(3))
    a.definir_ja(h)
    q = a.passo(1 / 60)
    q = dataclasses.replace(q, bob=0.0, **kw)
    return q


def render(q, lado=LADO):
    img = QImage(lado, lado, QImage.Format.Format_ARGB32)
    img.fill(0)
    p = QPainter(img)
    desenhar_blip(p, q, lado)
    p.end()
    return img


def perto(c: QColor, ref, tol=14):
    return c.alpha() > 200 and all(abs(a - b) <= tol for a, b in zip((c.red(), c.green(), c.blue()), ref))


def conta(img, ref, x0=0, x1=LADO, y0=0, y1=LADO, tol=14):
    return sum(perto(img.pixelColor(x, y), ref, tol) for x in range(x0, x1) for y in range(y0, y1))


def test_visor_no_centro():
    assert perto(render(quadro()).pixelColor(32, 40), COR_VISOR)


def test_olho_normal_tem_cor_dos_olhos():
    img = render(quadro())
    assert conta(img, COR_OLHOS, 8, 30, 28, 50) > 20
    assert conta(img, COR_OLHOS, 34, 56, 28, 50) > 20


def test_coracao_rosa():
    assert conta(render(quadro(Humor.CORACAO)), COR_ROSA, 8, 56, 28, 50) > 20


def test_hal_um_olho_so():
    img = render(quadro(Humor.HAL))
    assert conta(img, COR_OLHOS, 8, 26, 28, 50) == 0
    assert conta(img, (255, 70, 70), 8, 56, 28, 50, tol=30) > 3


def test_piscando_quase_sem_olho():
    aberto = conta(render(quadro()), COR_OLHOS, 8, 56, 26, 52)
    fechado = conta(render(quadro(abertura=0.05)), COR_OLHOS, 8, 56, 26, 52)
    assert fechado < 0.15 * aberto


def test_suavizado():
    img = render(quadro())
    alfas = {img.pixelColor(x, y).alpha() for x in range(LADO) for y in range(LADO)}
    assert any(30 < a < 220 for a in alfas)


@pytest.mark.parametrize("h", list(Humor))
def test_todos_os_humores_desenham_sem_erro(h):
    for helice in (0.0, 2.0):
        img = render(quadro(h, helice=helice))
        assert conta(img, COR_VISOR, 10, 54, 28, 50) > 50


def test_carregando_rodinha_gira():
    a = Animador(random.Random(3))
    a.definir_ja(Humor.CARREGANDO)
    q1 = dataclasses.replace(a.passo(1 / 60), bob=0.0)
    for _ in range(12):
        a.passo(1 / 60)
    q2 = dataclasses.replace(a.passo(1 / 60), bob=0.0)
    assert q1.rosto.olhos[0].giro != q2.rosto.olhos[0].giro      # o giro chega ao quadro
    i1, i2 = render(q1), render(q2)
    assert conta(i1, COR_OLHOS, 8, 30, 28, 50) > 10                # a rodinha tem a cor dos olhos
    assert conta(i1, COR_OLHOS, 34, 56, 28, 50) > 10
    difere = sum(i1.pixel(x, y) != i2.pixel(x, y) for x in range(8, 56) for y in range(28, 50))
    assert difere > 5                                              # e gira


def test_chapeu_aparece_acima_da_cabeca():
    sem, com = render(quadro()), render(quadro(chapeu="cone_ano_novo", antenas=0.0))
    topo = lambda img: min((y for y in range(LADO) for x in range(LADO) if img.pixelColor(x, y).alpha() > 200), default=LADO)
    assert topo(com) <= topo(sem)
    # id desconhecido não desenha nada: igual ao quadro sem chapéu
    assert render(quadro(chapeu="cartola")) == sem


def test_chapeu_na_mao():
    q = quadro(chapeu="touca", chapeu_lugar="mao")
    sem, com = render(quadro()), render(q)
    mx, my = q.maos[1]
    k = LADO / 26.0
    cx, cy = int(mx * k), int(my * k)

    def opacos(img):
        return {(x, y) for x in range(max(0, cx - 8), min(LADO, cx + 8))
                for y in range(max(0, cy - 8), min(LADO, cy + 8)) if img.pixelColor(x, y).alpha() > 200}
    assert len(opacos(com) - opacos(sem)) > 10


def test_antenas_zero_some_com_as_antenas():
    assert render(quadro(antenas=0.0)) != render(quadro())
