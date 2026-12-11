import os
import sys

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
if os.path.isdir(r"C:\Windows\Fonts"):        # sem isso o offscreen não tem fonte: letra vira caixa
    os.environ.setdefault("QT_QPA_FONTDIR", r"C:\Windows\Fonts")       # e as medidas de texto mentem
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from PySide6.QtWidgets import QApplication  # noqa: E402

_app = QApplication.instance() or QApplication([])


import pytest  # noqa: E402


@pytest.fixture(autouse=True)
def _folego_livre(monkeypatch, request):
    """O fôlego (folego.py) calaria as falas que os testes de cena esperam; quem testa o
    fôlego marca com @pytest.mark.folego."""
    if request.node.get_closest_marker("folego") is None:
        from blip_desktop.folego import Folego
        monkeypatch.setattr(Folego, "descansado", lambda self, t: True)


def pytest_configure(config):
    config.addinivalue_line("markers", "folego: deixa o fôlego das falas ligado")
