import pytest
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


# o encaixe na cabeça e o ícone do inventário dependem destas caixas: o acabamento
# (Task 2 do plano visual-acabamento) não pode mexer nelas
CAIXA_FIXA = {
    "gorro_natal": (-7.8, -9.0, 16.9, 9.6),
    "cone_ano_novo": (-6.0, -9.6, 12.0, 9.9),
    "bone_cutuque": (-7.1, -7.6, 16.4, 8.0),
    "touca": (-12.1, -8.6, 18.8, 9.6),
    "coroa": (-7.2, -9.2, 14.4, 9.6),
}


def test_caixas_nao_mudaram():
    assert CAIXA == CAIXA_FIXA


def _limites(id, esc=20):
    """O retângulo pintado (x0, y0, x1, y1), em u."""
    w, h, ox, oy = 600, 400, 300, 300
    img = QImage(w, h, QImage.Format.Format_ARGB32); img.fill(0)
    p = QPainter(img); p.translate(ox, oy); p.scale(esc, esc)
    desenhar_chapeu(p, id); p.end()
    xs = [i for i in range(w) for j in range(0, h, 2) if img.pixelColor(i, j).alpha() > 40]
    ys = [j for j in range(h) for i in range(0, w, 2) if img.pixelColor(i, j).alpha() > 40]
    return ((min(xs) - ox) / esc, (min(ys) - oy) / esc,
            (max(xs) + 1 - ox) / esc, (max(ys) + 1 - oy) / esc)


@pytest.mark.parametrize("id", sorted(CAIXA_FIXA))
def test_forma_cabe_na_caixa(id):
    """A forma não muda: o desenho fica na caixa (com folga para o contorno) e a preenche."""
    x, y, w, h = CAIXA[id]
    x0, y0, x1, y1 = _limites(id)
    folga = 1.0
    assert x - folga <= x0 and x1 <= x + w + folga, (id, x0, x1)
    assert y - folga <= y0 and y1 <= y + h + folga, (id, y0, y1)
    assert (x1 - x0) >= 0.85 * w and (y1 - y0) >= 0.85 * h, (id, x1 - x0, y1 - y0)


def test_formas_montadas_uma_vez():
    """Unir e subtrair caminhos pesa: as formas fixas saem do cache nos quadros seguintes."""
    from blip_desktop import desenho_chapeus as dc
    for c in CHAPEUS:
        _pinta(c.id)
    antes = {n: f.cache_info().misses for n, f in vars(dc).items() if n.startswith("_formas_")}
    assert len(antes) == 5
    for c in CHAPEUS:
        _pinta(c.id)
    depois = {n: f.cache_info().misses for n, f in vars(dc).items() if n.startswith("_formas_")}
    assert depois == antes
