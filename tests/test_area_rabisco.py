from PySide6.QtCore import QPoint, Qt
from PySide6.QtTest import QTest

from blip_desktop import rabisco as r
from blip_desktop.area_rabisco import PainelRabisco


def _arrastar(area, de, ate, botao=Qt.MouseButton.LeftButton):
    QTest.mousePress(area, botao, Qt.KeyboardModifier.NoModifier, QPoint(*de))
    QTest.mouseMove(area, QPoint(*ate))
    QTest.mouseRelease(area, botao, Qt.KeyboardModifier.NoModifier, QPoint(*ate))


def painel(so_ler=False):
    p = PainelRabisco()
    p.definir(r.VAZIO, so_ler)
    p.area.setFixedSize(240, 160)
    p.show()
    return p


def test_arrastar_risca_a_linha_toda():
    p = painel()
    p.escolher_cor(2)
    _arrastar(p.area, (2, 2), (238, 2))
    assert all(r.valor(p.pontos, x, 0) == 2 for x in range(48))
    p.close()


def test_botao_direito_apaga_e_limpar():
    p = painel()
    _arrastar(p.area, (2, 80), (238, 80))
    assert not r.vazio(p.pontos) and p.cor == 1
    _arrastar(p.area, (2, 80), (238, 80), Qt.MouseButton.RightButton)
    assert r.vazio(p.pontos)
    _arrastar(p.area, (2, 80), (100, 80))
    p.limpar()
    assert p.pontos == r.VAZIO
    p.close()


def test_so_ler_nao_muda_e_esconde_botoes():
    p = painel(so_ler=True)
    _arrastar(p.area, (2, 2), (238, 2))
    assert p.pontos == r.VAZIO and not p.botoes.isVisible()
    p.close()


def test_mouse_fora_da_area_nao_quebra():
    p = painel()
    _arrastar(p.area, (5, 5), (-50, 400))
    assert len(p.pontos) == 48 * 32
    p.close()


def test_definir_conferido():
    p = PainelRabisco()
    p.definir("lixo", False)
    assert p.pontos == r.VAZIO
