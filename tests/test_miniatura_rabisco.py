"""A miniatura do rabisco é montada uma vez por conteúdo (regra 5: não desenhar o que não
mudou) e pinta as mesmas cores do desenho."""
from PySide6.QtGui import QGuiApplication, QImage, QPainter

from blip_desktop import desenho_aderecos as d
from blip_desktop import rabisco as grade

_app = QGuiApplication.instance() or QGuiApplication([])


def _desenho(cor="2"):
    cel = ["0"] * (grade.W * grade.H)
    for y in range(5, 15):
        for x in range(10, 30):
            cel[y * grade.W + x] = cor
    cel[6 * grade.W + 3] = "4"
    return "".join(cel)


def test_mesmo_conteudo_usa_a_mesma_miniatura():
    d._MINIATURAS.clear()
    a = d._miniatura(_desenho(), 10.0)
    assert d._miniatura(_desenho(), 10.0) is a
    assert [c for c, _ in a] == ["2", "4"]
    assert d._miniatura(_desenho("3"), 10.0) is not a


def test_cache_tem_teto():
    d._MINIATURAS.clear()
    for k in range(d.MINIATURAS_MAX + 5):
        d._miniatura(_desenho(str(1 + k % 5)), 10.0 + k)
    assert len(d._MINIATURAS) == d.MINIATURAS_MAX


def test_desenho_aparece_na_folha():
    img = QImage(200, 160, QImage.Format.Format_ARGB32)
    img.fill(0)
    p = QPainter(img)
    p.translate(100, 80)
    d.desenhar_adereco(p, "rabisco", 12.0, {"pontos": _desenho()})
    p.end()
    alvo = d._cor(d.PALETA_TINTA[1])
    perto = sum(1 for x in range(200) for y in range(160)
                if abs(img.pixelColor(x, y).red() - alvo.red()) < 8
                and abs(img.pixelColor(x, y).green() - alvo.green()) < 8
                and abs(img.pixelColor(x, y).blue() - alvo.blue()) < 8)
    assert perto > 20
