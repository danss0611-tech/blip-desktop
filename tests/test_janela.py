import dataclasses
import random

import pytest
from PySide6.QtCore import QPoint, QRect, QSize, Qt
from PySide6.QtTest import QTest
from PySide6.QtWidgets import QApplication

from blip_desktop.balao import JanelaBalao, posicao_balao
from blip_desktop.comportamento import Balao, Comportamento
from blip_desktop.falas import Banco
from blip_desktop.janela import JanelaBlip, geometria

_app = QApplication.instance() or QApplication([])

TELA = QRect(0, 0, 1920, 1080)
BALAO = QSize(280, 70)


def checar(blip, balao=BALAO, tela=TELA):
    pos = posicao_balao(blip, balao, tela)
    r = QRect(pos, balao)
    assert tela.contains(r), (r, tela)
    assert not r.intersects(blip), (r, blip)


def test_balao_fica_dentro_da_tela_no_canto_superior_esquerdo():
    checar(QRect(0, 0, 104, 104))


def test_balao_fica_dentro_da_tela_no_canto_inferior_direito():
    checar(QRect(1816, 976, 104, 104))


def test_balao_de_4_linhas_cabe_na_tela_pequena():
    checar(QRect(350, 0, 104, 104), QSize(290, 100), QRect(0, 0, 800, 600))


def test_balao_prefere_ficar_em_cima():
    pos = posicao_balao(QRect(900, 900, 104, 104), BALAO, TELA)
    assert pos.y() + BALAO.height() <= 900


def test_geometria_fixa():
    r1, p1 = geometria(100.0, 500.0, 64)
    r2, p2 = geometria(100.6, 500.25, 64)
    assert r1.size() == r2.size() == QSize(round(2.2 * 64), round(2.0 * 64))
    assert abs(r1.x() - r2.x()) <= 1 and abs(r1.y() - r2.y()) <= 1
    assert r1.x() + p1.x() == pytest.approx(100.0)        # canto do quadro na tela
    assert r2.x() + p2.x() == pytest.approx(100.6)
    assert r2.y() + p2.y() == pytest.approx(500.25)
    assert p2.x() - p1.x() == pytest.approx(0.6 - (r2.x() - r1.x()))


class Espiao(Comportamento):
    def __init__(self):
        super().__init__((0, 0, 1920, 1040), 64, Banco([]), random.Random(1))
        self.apertos = []

    def apertar(self, gx, gy):
        self.apertos.append((gx, gy))
        super().apertar(gx, gy)


def preparar():
    comp = Espiao()
    s = None
    for _ in range(180):
        s = comp.tick(1 / 60, None)
    j = JanelaBlip(comp)
    j.aplicar(s)
    j.show()
    return comp, j, s


def test_janela_nao_muda_de_tamanho_com_balao():
    comp, j, s = preparar()
    tam = j.size()
    j.aplicar(dataclasses.replace(s, balao=Balao([("oi", False)], False, 1.0, 7, [("oi", False)])))
    assert j.size() == tam
    j.aplicar(s)
    assert j.size() == tam


def test_clique_fora_da_cabeca_ignorado():
    comp, j, s = preparar()
    QTest.mouseClick(j, Qt.MouseButton.LeftButton, pos=QPoint(2, 2))
    assert comp.apertos == []
    x, y, w, h = comp.cabeca()
    dentro = QPoint(round(x + w / 2) - j.x(), round(y + h / 2) - j.y())
    QTest.mouseClick(j, Qt.MouseButton.LeftButton, pos=dentro)
    assert len(comp.apertos) == 1


def test_balao_tamanho_fixo_durante_a_fala():
    b = JanelaBalao()
    completo = [("Não sou fofo.\nSou compacto.\nÉ diferente.", False)]
    blip = QRect(900, 950, 54, 44)
    b.mostrar(Balao([("Não", False)], False, 1.0, 1, completo), blip, TELA)
    tam = b.size()
    b.mostrar(Balao(completo, False, 1.0, 1, completo), blip, TELA)
    assert b.size() == tam
    maior = [("Uma fala bem mais comprida que a outra,\ncom mais linhas,\ne mais linhas\nainda.", False)]
    b.mostrar(Balao([], False, 1.0, 2, maior), blip, TELA)
    assert b.size().height() > tam.height()
    caixa = QRect(b.pos(), b.size())
    assert not caixa.adjusted(10, 10, -10, -10).intersects(blip)
    b.esconder()
    assert not b.isVisible()
