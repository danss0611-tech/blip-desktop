from PySide6.QtGui import QGuiApplication, QImage, QPainter
from blip_desktop.chapeus import CHAPEUS
from blip_desktop.desenho_chapeus import CAIXA, desenhar_chapeu

_app = QGuiApplication.instance() or QGuiApplication([])

def _pinta(id):
    img = QImage(80, 80, QImage.Format.Format_ARGB32); img.fill(0)
    p = QPainter(img); p.translate(40, 60); p.scale(3, 3)
    ok = desenhar_chapeu(p, id); p.end()
    return ok, sum(img.pixelColor(x, y).alpha() > 0 for x in range(80) for y in range(80))

def test_todo_chapeu_desenha_e_tem_caixa():
    for c in CHAPEUS:
        ok, n = _pinta(c.id)
        assert ok and n > 40, c.id
        assert CAIXA[c.id][3] > 0

def test_desconhecido_nao_desenha():
    assert _pinta("cartola") == (False, 0)
