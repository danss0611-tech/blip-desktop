"""Janela da caixa: anima enquanto existe (cai, abre e some em poucos segundos)."""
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


def test_caixa_mexendo_redesenha_todo_quadro(app):
    cx = Caixa(500, 900, 0, 64, random.Random(1))
    j = JanelaCaixa(None)
    n = _contar(j)
    for _ in range(30):
        cx.passo(1 / 60)
        j.aplicar(cx, 0)
    assert len(n) == 30
    j.close()
