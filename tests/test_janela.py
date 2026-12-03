from PySide6.QtCore import QPoint, QRect, QSize, Qt
from PySide6.QtGui import QGuiApplication
from PySide6.QtTest import QTest

from blip_desktop.comportamento import Estado, Pose
from blip_desktop.janela import JanelaBlip, posicao_balao

_app = QGuiApplication.instance() or __import__("PySide6.QtWidgets", fromlist=["QApplication"]).QApplication([])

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


class FakeComp:
    def __init__(self):
        self.chamadas = []

    def tick(self, dt, mouse):
        return Pose(Estado.OCIOSO, 500, 500, (0, 0), "normal", 0, False, None)

    def definir_tela(self, tela):
        pass

    def clicar(self):
        self.chamadas.append("clicar")

    def comecar_arrasto(self):
        self.chamadas.append("comecar")

    def arrastar_para(self, x, y):
        self.chamadas.append(("arrastar", x, y))

    def soltar(self):
        self.chamadas.append("soltar")


def preparar():
    fc = FakeComp()
    j = JanelaBlip(fc, lado=104)
    j._timer.stop()
    j.show()
    j.passo(0.033)
    return fc, j


def centro_local(j):
    r = j._blip_rect
    return QPoint(r.center().x() - j.x(), r.center().y() - j.y())


def test_clique_curto_chama_clicar():
    fc, j = preparar()
    p = centro_local(j)
    QTest.mouseClick(j, Qt.MouseButton.LeftButton, pos=p)
    assert fc.chamadas == ["clicar"]


def test_arrasto_nao_chama_clicar():
    fc, j = preparar()
    p = centro_local(j)
    QTest.mousePress(j, Qt.MouseButton.LeftButton, pos=p)
    QTest.mouseMove(j, p + QPoint(40, 0))
    QTest.mouseRelease(j, Qt.MouseButton.LeftButton, pos=p + QPoint(40, 0))
    assert "clicar" not in fc.chamadas
    assert "comecar" in fc.chamadas and fc.chamadas[-1] == "soltar"
    assert any(isinstance(c, tuple) for c in fc.chamadas)


def test_janela_nao_aceita_foco_e_fica_por_cima():
    _, j = preparar()
    f = j.windowFlags()
    assert f & Qt.WindowType.WindowDoesNotAcceptFocus
    assert f & Qt.WindowType.WindowStaysOnTopHint
    assert f & Qt.WindowType.FramelessWindowHint
