import dataclasses
import random

import pytest
from PySide6.QtCore import QPoint, QRect, QSize, Qt
from PySide6.QtTest import QTest
from PySide6.QtWidgets import QApplication

from blip_desktop.balao import JanelaBalao, posicao_balao
from blip_desktop.comportamento import Balao, Comportamento
from blip_desktop.falas import Banco
from blip_desktop.janela import JanelaBlip, geometria

_app = QApplication.instance() or QApplication([])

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


def test_geometria_fixa():
    r1, p1 = geometria(100.0, 500.0, 64)
    r2, p2 = geometria(100.6, 500.25, 64)
    assert r1.size() == r2.size() == QSize(round(2.2 * 64), round(2.0 * 64))
    assert abs(r1.x() - r2.x()) <= 1 and abs(r1.y() - r2.y()) <= 1
    assert r1.x() + p1.x() == pytest.approx(100.0)        # canto do quadro na tela
    assert r2.x() + p2.x() == pytest.approx(100.6)
    assert r2.y() + p2.y() == pytest.approx(500.25)
    assert p2.x() - p1.x() == pytest.approx(0.6 - (r2.x() - r1.x()))


class Espiao(Comportamento):
    def __init__(self):
        super().__init__((0, 0, 1920, 1040), 64, Banco([]), random.Random(1))
        self.apertos = []

    def apertar(self, gx, gy):
        self.apertos.append((gx, gy))
        super().apertar(gx, gy)


def preparar():
    comp = Espiao()
    s = None
    for _ in range(180):
        s = comp.tick(1 / 60, None)
    j = JanelaBlip(comp)
    j.aplicar(s)
    j.show()
    return comp, j, s


def test_janela_nao_muda_de_tamanho_com_balao():
    comp, j, s = preparar()
    tam = j.size()
    j.aplicar(dataclasses.replace(s, balao=Balao([("oi", False)], False, 1.0, 7, [("oi", False)])))
    assert j.size() == tam
    j.aplicar(s)
    assert j.size() == tam


def test_clique_fora_da_cabeca_ignorado():
    comp, j, s = preparar()
    QTest.mouseClick(j, Qt.MouseButton.LeftButton, pos=QPoint(2, 2))
    assert comp.apertos == []
    x, y, w, h = comp.cabeca()
    dentro = QPoint(round(x + w / 2) - j.x(), round(y + h / 2) - j.y())
    QTest.mouseClick(j, Qt.MouseButton.LeftButton, pos=dentro)
    assert len(comp.apertos) == 1


def test_balao_tamanho_fixo_durante_a_fala():
    b = JanelaBalao()
    completo = [("Não sou fofo.\nSou compacto.\nÉ diferente.", False)]
    blip = QRect(900, 950, 54, 44)
    b.mostrar(Balao([("Não", False)], False, 1.0, 1, completo), blip, TELA)
    tam = b.size()
    b.mostrar(Balao(completo, False, 1.0, 1, completo), blip, TELA)
    assert b.size() == tam
    maior = [("Uma fala bem mais comprida que a outra,\ncom mais linhas,\ne mais linhas\nainda.", False)]
    b.mostrar(Balao([], False, 1.0, 2, maior), blip, TELA)
    assert b.size().height() > tam.height()
    caixa = QRect(b.pos(), b.size())
    assert not caixa.adjusted(10, 10, -10, -10).intersects(blip)
    b.esconder()
    assert not b.isVisible()


def _pintados(w):
    img = w.grab().toImage()
    return sum(1 for x in range(0, img.width(), 2) for y in range(0, img.height(), 2)
               if img.pixelColor(x, y).alpha() > 0)


def test_adereco_na_mao_aparece_no_desenho():
    comp, j, s = preparar()
    sem = j.grab().toImage()
    j.aplicar(dataclasses.replace(s, mao=("cafe", {"t": 0.5}, (22.0, 21.0))))
    com = j.grab().toImage()
    mudou = sum(1 for x in range(0, sem.width(), 2) for y in range(0, sem.height(), 2)
                if sem.pixelColor(x, y) != com.pixelColor(x, y))
    assert mudou > 40


def test_janela_de_adereco_solto_segue_e_repassa_clique():
    from blip_desktop.aderecos import Solto
    from blip_desktop.janela_adereco import JanelaAdereco
    comp, j, s = preparar()
    cliques = []
    comp.clicar_solto = lambda ident, gx, gy: cliques.append((ident, gx, gy))
    w = JanelaAdereco(comp, 7, "bola", 64)
    w.aplicar(Solto(7, "bola", 500.4, 1000.7, 0.3, {"alfa": 1.0, "angulo": 0.3}))
    assert w.isVisible()
    c = w.geometry().center()
    assert abs(c.x() - 500.4) <= 1.5 and abs(c.y() - 1000.7) <= 1.5
    assert _pintados(w) > 5
    QTest.mouseClick(w, Qt.MouseButton.LeftButton, pos=QPoint(w.width() // 2, w.height() // 2))
    assert len(cliques) == 1 and cliques[0][0] == 7
    tam = w.size()
    w.aplicar(Solto(7, "bola", 620.0, 990.0, 0.9, {"alfa": 0.5, "angulo": 0.9}))
    assert w.size() == tam and abs(w.geometry().center().x() - 620) <= 1.5



def _motor_em_tela_cheia():
    from blip_desktop import app as A
    from blip_desktop.tela_win import InfoJanela, TelaFalsa
    comp = Comportamento((0, 0, 1920, 1040), 64, Banco([]), random.Random(1))
    motor = A.Motor(comp, JanelaBlip(comp), JanelaBalao())
    motor.quadro()                                   # área e monitor da tela de verdade
    for _ in range(400):
        comp.tick(1 / 60, None)
    jogo = InfoJanela(9, tuple(float(v) for v in comp.monitor), False, False, "Jogo")
    motor.tela = TelaFalsa(ativa=jogo)
    motor.ler_tela()
    for _ in range(120):
        comp.tick(1 / 60, None)
    motor.quadro()
    assert comp.tela_cheia and comp.mundo.sumido
    return A, comp, motor


def test_escondido_em_tela_cheia_o_relogio_cai_para_o_ritmo_da_leitura_da_tela():
    """Tela cheia: nada aparece, então nada de 60 quadros/s (só o que basta para notar a volta)."""
    A, comp, motor = _motor_em_tela_cheia()
    assert motor._timer.interval() == A.ESCONDIDO_MS == A.LER_TELA_MS


def test_saindo_da_tela_cheia_o_primeiro_quadro_nao_salta():
    """O tempo que o relógio lento deixou passar não pode virar um salto na subida."""
    A, comp, motor = _motor_em_tela_cheia()
    QTest.qWait(150)
    motor.tela.ativa = None
    motor.ler_tela()
    motor.quadro()
    assert comp.mundo.sumir_valor > 0.9
    assert motor._timer.interval() == A.QUADRO_MS


def test_escondido_numa_cena_o_relogio_nao_cai():
    """Espiar pela borda, esconder na barra, chegada: a volta nasce dentro de um tick,
    então o tick precisa ser curto (senão o primeiro quadro da volta salta)."""
    from blip_desktop import app as A
    comp = Comportamento((0, 0, 1920, 1040), 64, Banco([]), random.Random(1))
    motor = A.Motor(comp, JanelaBlip(comp), JanelaBalao())
    motor.quadro()
    for _ in range(400):
        comp.tick(1 / 60, None)
    comp.mundo.sumir(1.0, "baixo", ja=True)
    motor.quadro()
    assert comp.mundo.sumido and not comp.tela_cheia
    assert motor._timer.interval() == A.QUADRO_MS
