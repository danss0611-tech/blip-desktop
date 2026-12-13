import dataclasses
import random

import pytest
from PySide6.QtCore import QPoint, QRect, QSize, Qt
from PySide6.QtTest import QTest
from PySide6.QtWidgets import QApplication

from blip_desktop.balao import GAP, MARGEM, JanelaBalao, posicao_balao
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


def test_balao_fica_no_lado_preferido_enquanto_cabe():
    blip = QRect(900, 500, 104, 104)                    # cabe em cima e embaixo
    assert posicao_balao(blip, BALAO, TELA).y() + BALAO.height() <= blip.top()
    assert posicao_balao(blip, BALAO, TELA, "baixo").y() > blip.bottom()
    no_chao = QRect(900, 950, 104, 104)                 # embaixo não cabe: volta para cima
    assert posicao_balao(no_chao, BALAO, TELA, "baixo").y() + BALAO.height() <= no_chao.top()


def test_geometria_fixa():
    r1, p1 = geometria(100.0, 500.0, 64)
    r2, p2 = geometria(100.6, 500.25, 64)
    assert r1.size() == r2.size() == QSize(round(2.2 * 64), round(2.2 * 64))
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
    j.aplicar(dataclasses.replace(s, balao=Balao([("oi", False)], False, 7, [("oi", False)])))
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
    b.mostrar(Balao([("Não", False)], False, 1, completo), blip, TELA)
    tam = b.size()
    b.mostrar(Balao(completo, False, 1, completo), blip, TELA)
    assert b.size() == tam
    maior = [("Uma fala bem mais comprida que a outra,\ncom mais linhas,\ne mais linhas\nainda.", False)]
    b.mostrar(Balao([], False, 2, maior), blip, TELA)
    assert b.size().height() > tam.height()
    caixa = QRect(b.pos(), b.size())
    assert not caixa.adjusted(MARGEM, MARGEM, -MARGEM, -MARGEM).intersects(blip)
    b.esconder()
    assert not b.isVisible()


def _pintados(w):
    img = w.grab().toImage()
    return sum(1 for x in range(0, img.width(), 2) for y in range(0, img.height(), 2)
               if img.pixelColor(x, y).alpha() > 0)


def _fala(b, texto, blip, tela=TELA, n=None, ident=1, quadros=1):
    completo = [(texto, False)]
    vis = [(texto[:n], False)] if n is not None else completo
    for _ in range(quadros):
        b.mostrar(Balao(vis, False, ident, completo), blip, tela)


def test_balao_aparece_pintado():
    b = JanelaBalao(); _fala(b, "Quarenta abas abertas.", QRect(900, 950, 54, 44), quadros=30)
    assert _pintados(b) > 60


def test_esconder_anima_a_saida():
    b = JanelaBalao(); _fala(b, "Oi.", QRect(900, 950, 54, 44), quadros=30)
    b.esconder(1 / 60, ja=False)
    assert b.isVisible() and b.saindo
    for _ in range(20):
        b.esconder(1 / 60, ja=False)
    assert not b.isVisible() and not b.saindo


def test_tela_cheia_esconde_na_hora():
    b = JanelaBalao(); _fala(b, "Oi.", QRect(900, 950, 54, 44), quadros=30)
    b.esconder(1 / 60, ja=True)
    assert not b.isVisible()


def test_balao_troca_de_lado_sem_sair_da_tela():
    tela = QRect(0, 0, 800, 600)
    b = JanelaBalao(); _fala(b, "Vista boa daqui.\nSua janela é minha agora.", QRect(380, 300, 54, 44), tela, quadros=40)
    for y in range(300, -1, -10):                       # sobe até o topo: o balão vai para baixo
        _fala(b, "Vista boa daqui.\nSua janela é minha agora.", QRect(380, y, 54, 44), tela, quadros=2)
        assert tela.contains(b.caixa.toAlignedRect())
    _fala(b, "Vista boa daqui.\nSua janela é minha agora.", QRect(380, 0, 54, 44), tela, quadros=60)
    assert b.caixa.top() > 44


def test_trocar_de_lado_desliza_sem_salto():
    """O alvo pula para baixo da cabeça: o balão vai pela mola, o limite de atraso
    não o arrasta de uma vez (sem ele seriam ~60 px num quadro)."""
    tela = QRect(0, 0, 800, 600)
    b = JanelaBalao(); _fala(b, "Oi.", QRect(380, 200, 54, 44), tela, quadros=40)
    antes, maior = b.caixa.top(), 0.0
    for y in range(200, -1, -1):                        # 60 px/s: o atraso normal nem aparece
        _fala(b, "Oi.", QRect(380, y, 54, 44), tela)
        maior, antes = max(maior, abs(b.caixa.top() - antes)), b.caixa.top()
    assert b.caixa.top() > 44 and maior < 40


def test_cabeca_tremendo_no_limite_nao_faz_vaivem():
    """A cabeça treme 1 px em volta do limite de caber em cima (mão no mouse): depois
    da primeira troca o balão fica do lado em que está, sem ir e voltar pela cara."""
    tela = QRect(0, 0, 1920, 1040)
    texto = "Isso é sequestro.\nAnotado."
    b = JanelaBalao(); _fala(b, texto, QRect(900, 600, 54, 44), tela, quadros=30)
    lim = GAP + b._tam.height()                         # cabeça em y >= lim: cabe em cima
    lados = []
    for k in range(60):
        _fala(b, texto, QRect(900, lim + (0, -1, 0, 1)[k % 4], 54, 44), tela)
        lados.append(b._lado_alvo)
    trocas = sum(1 for k in range(1, 60) if lados[k] != lados[k - 1])
    assert trocas <= 1, lados
    assert b.caixa.top() > lim + 44                     # e chegou lá: embaixo da cabeça
    _fala(b, texto, QRect(900, 600, 54, 44), tela, ident=2)
    assert b._lado_alvo == "cima"                       # fala nova: volta a preferir em cima


def test_linha_mista_cabe_na_caixa():
    from blip_desktop.balao import LARGURA_MAX
    b = JanelaBalao()
    completo = [("Não tenho emoções.\n", False), ("...foi bom, foi muito bom, foi bom demais.", True)]
    b.mostrar(Balao(completo, False, 1, completo), QRect(900, 950, 54, 44), TELA)
    assert b.caixa.width() <= LARGURA_MAX + 2 * 12 + 1
    for ln in b._linhas:
        assert b._medir_linha(ln) <= LARGURA_MAX


def test_intervalo_do_relogio():
    from blip_desktop import app as A
    assert A.intervalo_relogio(False, True, False) == A.REPOUSO_MS
    assert A.intervalo_relogio(False, True, True) == A.QUADRO_MS       # saída do balão a 60 q/s
    assert A.intervalo_relogio(False, False, False) == A.QUADRO_MS
    assert A.intervalo_relogio(True, True, True) == A.ESCONDIDO_MS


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
    comp.apertar_solto = lambda ident, gx, gy: cliques.append(("aperta", ident))
    comp.soltar_solto = lambda ident, gx, gy: cliques.append(("solta", ident))
    comp.botao_direito_solto = lambda ident: cliques.append(("guarda", ident))
    w = JanelaAdereco(comp, 7, "bola", 64)
    w.aplicar(Solto(7, "bola", 500.4, 1000.7, 0.3, {"alfa": 1.0, "angulo": 0.3}))
    assert w.isVisible()
    c = w.geometry().center()
    assert abs(c.x() - 500.4) <= 1.5 and abs(c.y() - 1000.7) <= 1.5
    assert _pintados(w) > 5
    QTest.mouseClick(w, Qt.MouseButton.LeftButton, pos=QPoint(w.width() // 2, w.height() // 2))
    assert cliques == [("aperta", 7), ("solta", 7)]
    QTest.mouseClick(w, Qt.MouseButton.RightButton, pos=QPoint(w.width() // 2, w.height() // 2))
    assert cliques[-1] == ("guarda", 7)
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


# ------------------------------------------------------------------ linha da pipa
def test_janela_linha_so_repinta_quando_muda():
    from blip_desktop.janela_linha import JanelaLinha
    from blip_desktop.linhas import Linha
    j = JanelaLinha(None, 64)
    l = Linha(1, 500.0, 900.0, 600.0, 700.0, 1.0, "cursor")
    assert j.aplicar(l)
    assert not j.aplicar(Linha(1, 500.0, 900.0, 600.0, 700.0, 1.0, "cursor"))
    assert j.aplicar(Linha(1, 520.0, 900.0, 600.0, 700.0, 1.0, "cursor"))
    g = j.geometry()
    assert g.contains(520, 900) and g.contains(600, 700)
    j.close()


def test_janela_linha_clique_na_faixa_corta():
    import os
    import random as _r
    from blip_desktop.falas import Banco, carregar_falas
    from blip_desktop.janela_linha import JanelaLinha
    from blip_desktop.linhas import ponto
    raiz = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    comp = Comportamento((0, 0, 1920, 1040), 64, Banco(carregar_falas(os.path.join(raiz, "falas_desktop.md")), _r.Random(3)),
                         _r.Random(3))
    for _ in range(300):
        comp.tick(1 / 60, None)
    x, y = comp.mundo.x, comp.mundo.y - 20
    ident = comp.pegar_do_menu("pipa", x, y)
    comp.mover_solto(ident, x, y)
    comp.soltar_solto(ident, x, y)
    for _ in range(480):
        comp.tick(1 / 60, None)
    l = comp.tick(1 / 60, None).linhas[0]
    j = JanelaLinha(comp, 64)
    j.aplicar(l)
    mx, my = ponto(l, 0.5)
    QTest.mouseClick(j, Qt.MouseButton.LeftButton, pos=QPoint(round(mx - j.x()), round(my - j.y())))
    assert comp.pipa_do_blip is None and comp.solto(ident).ponta_solta is not None
    j.close()


# ------------------------------------------------------------------ manchas de tinta
def test_janela_de_mancha_deixa_o_clique_passar():
    from blip_desktop.janela_mancha import JanelaMancha
    from blip_desktop.manchas import Mancha
    j = JanelaMancha(64)
    assert j.windowFlags() & Qt.WindowType.WindowTransparentForInput
    j.aplicar(Mancha(1, 500.0, 900.0, 2, 77))
    assert j.isVisible() and _pintados(j) > 50
    c = j.geometry().center()
    assert abs(c.x() - 500) <= 1.5 and abs(c.y() - 900) <= 1.5


def test_janela_de_mancha_so_repinta_quando_o_alfa_muda():
    from blip_desktop.janela_mancha import JanelaMancha
    from blip_desktop.manchas import Mancha
    j = JanelaMancha(64)
    m = Mancha(1, 500.0, 900.0, 2, 77)
    j.aplicar(m)
    assert j.aplicar(m) is False
    m.idade = 6.5
    assert j.aplicar(m) is True


def test_motor_cria_e_fecha_janelas_de_mancha():
    from blip_desktop import app as A
    comp = Comportamento((0, 0, 1920, 1040), 64, Banco([]), random.Random(1))
    motor = A.Motor(comp, JanelaBlip(comp), JanelaBalao())
    motor.quadro()
    for _ in range(400):                              # a chegada (escondido, sem manchas) passa
        comp.tick(1 / 60, None)
    comp.manchas.nova(600, 900, 1, 5)
    motor.quadro()
    assert len(motor._manchas) == 1
    ids = motor.proprias()
    assert int(next(iter(motor._manchas.values())).winId()) in ids
    comp.manchas.passo(10.0)
    motor.quadro()
    assert motor._manchas == {}



def test_tema_do_balao_le_o_windows_na_abertura_e_no_maximo_por_minuto(monkeypatch):
    from blip_desktop import app as A
    from blip_desktop import balao as B
    comp = Comportamento((0, 0, 1920, 1040), 64, Banco([]), random.Random(1))
    motor = A.Motor(comp, JanelaBlip(comp), JanelaBalao())
    lidas = []

    class Sinais:
        claro = True

        def tema_claro(self):
            lidas.append(1)
            return self.claro
    relogio = [1000.0]
    monkeypatch.setattr(A.time, "monotonic", lambda: relogio[0])
    motor.sinais = Sinais()
    try:
        motor.definir_tema_balao("auto")                  # abertura: lê na hora
        assert B.tema() == "claro" and len(lidas) == 1
        motor._ler_tema()                                 # 1 s depois: não lê de novo
        relogio[0] += 30
        motor._ler_tema()
        assert len(lidas) == 1
        motor.sinais.claro = False
        relogio[0] += 31
        motor._ler_tema()
        assert len(lidas) == 2 and B.tema() == "escuro"
        motor.definir_tema_balao("claro")                 # forçado: o Windows não manda
        assert B.tema() == "claro"
    finally:
        B.definir_tema("escuro")


def test_sombra_de_contato_so_quando_pisa_em_algo():
    """O mundo sabe se ele pisa (chão ou janela); no ar ou arrastado, a sombra não vai junto."""
    from blip_desktop import app as A
    comp = Comportamento((0, 0, 1920, 1040), 64, Banco([]), random.Random(1))
    motor = A.Motor(comp, JanelaBlip(comp), JanelaBalao())
    motor.quadro()
    assert motor._janela._quadro.no_chao
    for estado in ("ar", "arrastado", "helice"):
        comp.mundo.estado = estado
        motor.quadro()
        assert not motor._janela._quadro.no_chao, estado
    comp.mundo.estado = "chao"
    motor.quadro()
    assert motor._janela._quadro.no_chao


def _roda(j, local, delta=120):
    from PySide6.QtCore import QPointF
    from PySide6.QtGui import QWheelEvent
    glob = j.mapToGlobal(local)
    ev = QWheelEvent(QPointF(local), QPointF(glob), QPoint(0, 0), QPoint(0, delta),
                     Qt.MouseButton.NoButton, Qt.KeyboardModifier.NoModifier,
                     Qt.ScrollPhase.NoScrollPhase, False)
    j.wheelEvent(ev)
    return ev


def test_rodinha_so_dentro_dele():
    comp, j, s = preparar()
    giros = []
    comp.rodinha = lambda delta: giros.append(delta)
    fora = _roda(j, QPoint(2, 2))
    assert giros == [] and not fora.isAccepted()
    x, y, w, h = comp.cabeca()
    dentro = _roda(j, QPoint(round(x + w / 2) - j.x(), round(y + h / 2) - j.y()), -240)
    assert giros == [-240] and dentro.isAccepted()
