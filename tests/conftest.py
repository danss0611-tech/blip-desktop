import os
import sys

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from PySide6.QtWidgets import QApplication  # noqa: E402

_app = QApplication.instance() or QApplication([])


import pytest  # noqa: E402


@pytest.fixture(autouse=True)
def _sem_voo_espontaneo(monkeypatch, request):
    """O voo por conta própria atravessaria as simulações longas dos outros testes; quem testa
    o voo marca com @pytest.mark.voo."""
    if request.node.get_closest_marker("voo") is None:
        from blip_desktop.comportamento import Comportamento
        monkeypatch.setattr(Comportamento, "voo_espontaneo", False)


@pytest.fixture(autouse=True)
def _folego_livre(monkeypatch, request):
    """O fôlego (folego.py) calaria as falas que os testes de cena esperam; quem testa o
    fôlego marca com @pytest.mark.folego."""
    if request.node.get_closest_marker("folego") is None:
        from blip_desktop.folego import Folego
        monkeypatch.setattr(Folego, "descansado", lambda self, t: True)


def pytest_configure(config):
    config.addinivalue_line("markers", "voo: deixa o voo espontâneo ligado")
    config.addinivalue_line("markers", "folego: deixa o fôlego das falas ligado")
