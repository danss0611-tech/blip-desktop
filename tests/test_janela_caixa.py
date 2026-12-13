"""Janela da caixa: só redesenha quando algo nela muda (peso, §5)."""
import random

import pytest

pytest.importorskip("PySide6")

from PySide6.QtWidgets import QApplication

from blip_desktop.caixa import Caixa
from blip_desktop.janela_caixa import JanelaCaixa


@pytest.fixture(scope="module")
def app():
    return QApplication.instance() or QApplication([])


def _contar(j):
    n = []
    j.update = lambda *a: n.append(1)
    return n


def test_caixa_parada_com_ele_dentro_nao_redesenha(app):
    cx = Caixa(500, 900, 0, 64, random.Random(1), segura=True)
    for _ in range(600):                       # cai, assenta, abre e o isopor pousa
        cx.passo(1 / 60)
    assert cx.parada
    j = JanelaCaixa(None)
    n = _contar(j)
    j.aplicar(cx, 0)
    antes = len(n)
    for _ in range(30):
        j.aplicar(cx, 0)
    assert len(n) == antes
    j.close()


def test_caixa_mexendo_redesenha_todo_quadro(app):
    cx = Caixa(500, 900, 0, 64, random.Random(1))
    j = JanelaCaixa(None)
    n = _contar(j)
    for _ in range(30):
        cx.passo(1 / 60)
        j.aplicar(cx, 0)
    assert len(n) == 30
    j.close()
