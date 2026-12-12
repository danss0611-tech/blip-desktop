"""Leitura dos adereços (V10 da análise): eles têm que ler sobre fundo claro e escuro.

Régua, não juiz: a folha `ferramentas/folha.py pecas` é quem decide.
"""
import math

import pytest
from PySide6.QtGui import QColor, QImage, QPainter
from PySide6.QtWidgets import QApplication

from blip_desktop.aderecos import BALAO_R, BOLA_R, CAUDA_SEG, PIPA_ALTO
from blip_desktop.desenho_aderecos import desenhar_adereco

U = 64 / 26


@pytest.fixture(scope="module", autouse=True)
def qapp():
    return QApplication.instance() or QApplication([])


def _pinta(nome, estado, u, w, h, ox, oy, fundo=(255, 255, 255)):
    img = QImage(w, h, QImage.Format.Format_ARGB32)
    img.fill(QColor(*fundo))
    p = QPainter(img)
    p.translate(ox, oy)
    desenhar_adereco(p, nome, u, estado)
    p.end()
    return img


def _lum(c: QColor) -> float:
    return 0.299 * c.red() + 0.587 * c.green() + 0.114 * c.blue()


def _mais_escuro(img, x0, x1, y0, y1) -> float:
    return min(_lum(img.pixelColor(x, y)) for x in range(int(x0), int(x1) + 1)
               for y in range(int(y0), int(y1) + 1))


def test_fio_do_balao_le_no_branco():
    """O barbante claro sumia no branco: precisa de uma borda escura."""
    img = _pinta("balao", {"t": 0.0}, U, 120, 160, 60, 40)
    ry = BALAO_R * 1.15
    y0, y1 = 40 + (ry + 2.0) * U, 40 + (ry + 5.0) * U        # abaixo do nó, só o barbante
    assert _mais_escuro(img, 50, 70, y0, y1) < 160


def test_fio_da_pipa_le_no_branco():
    u = 5.0
    img = _pinta("pipa", {"t": 0.0}, u, 120, 160, 60, 40)
    # entre o laço do 1º ponto da cauda e o do 3º: só a linha
    ya = PIPA_ALTO + CAUDA_SEG * 1 * 0.6 + 0.8
    yb = PIPA_ALTO + CAUDA_SEG * 3 * 0.6 - 0.9
    assert _mais_escuro(img, 60 - 1.0 * u, 60 + 1.6 * u, 40 + ya * u, 40 + yb * u) < 160


@pytest.mark.parametrize("angulo", [0.0, math.pi / 2, 0.7])
def test_bola_sem_faixa_reta(angulo):
    """A faixa branca reta de lado a lado lia como placa de "proibido"."""
    u = 10.0
    img = _pinta("bola", {"angulo": angulo}, u, 100, 100, 50, 50, fundo=(40, 40, 40))
    pontos = [(50 + math.cos(angulo) * s * u, 50 + math.sin(angulo) * s * u)
              for s in [BOLA_R * (k / 20 - 1) * 0.8 for k in range(41)]]
    brancos = sum(1 for x, y in pontos
                  if min(img.pixelColor(int(x), int(y)).getRgb()[:3]) > 215)
    assert brancos / len(pontos) < 0.25
