import os
import random

import pytest
from PySide6.QtCore import QPoint, QPointF, QRect, QRectF, Qt
from PySide6.QtTest import QTest

from blip_desktop.aderecos import Aviao, Bola, Livro
from blip_desktop.comportamento import GATILHOS_SOLTOS, Comportamento
from blip_desktop.falas import Banco, carregar_falas
from blip_desktop.inventario import JanelaInventario
from blip_desktop.janela import JanelaBlip

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
AREA = (0, 0, 1920, 1040)
DT = 1 / 60


@pytest.fixture
def comp():
    falas = carregar_falas(os.path.join(RAIZ, "falas_desktop.md"))
    c = Comportamento(AREA, 64, Banco(falas, random.Random(3)), random.Random(3))
    c.diretor.tick = lambda agora, ctx: None          # só o que o teste faz (sem cenas sorteadas)
    for _ in range(300):
        c.tick(DT, None)
    return c


def rodar(c, s=1.0):
    for _ in range(round(s / DT)):
        c.tick(DT, None)


def test_todo_gatilho_dos_objetos_tem_fala():
    falas = carregar_falas(os.path.join(RAIZ, "falas_desktop.md"))
    for g in GATILHOS_SOLTOS:
        assert sum(1 for f in falas if f.gatilho == g) >= 3, g


@pytest.mark.parametrize("nome,tipo", [("bola", Bola), ("livro", Livro), ("aviao", Aviao)])
def test_pegar_do_menu_nasce_na_mao_e_so_um_de_cada(comp, nome, tipo):
    ident = comp.pegar_do_menu(nome, 800, 400)
    assert ident is not None and isinstance(comp.solto(ident), tipo) and comp.solto(ident).pego
    assert nome in comp.nomes_fora()
    assert comp.pegar_do_menu(nome, 100, 100) is None
    s = comp.tick(DT, None)
    assert [x.nome for x in s.soltos] == [nome]


def test_nome_desconhecido_nao_pega(comp):
    assert comp.pegar_do_menu("lupa", 100, 100) is None


def test_arrastar_e_soltar_arremessa_a_bola(comp):
    ident = comp.pegar_do_menu("bola", 500, 500)
    for i in range(20):
        comp.mover_solto(ident, 500 + i * 20, 500)
        comp.tick(DT, None)
    comp.soltar_solto(ident, 880, 500)
    b = comp.solto(ident)
    assert not b.pego and b.vx > 600
    rodar(comp, 20)
    assert b.parada


def test_livro_do_menu_cai_pousa_e_clique_abre(comp):
    ident = comp.pegar_do_menu("livro", 900, 300)
    comp.soltar_solto(ident, 900, 300)
    rodar(comp, 3)
    o = comp.solto(ident)
    assert o.parada and not o.aberto
    comp.apertar_solto(ident, o.x, o.y)
    comp.soltar_solto(ident, o.x, o.y)
    assert o.aberto
    comp.apertar_solto(ident, o.x, o.y)
    comp.soltar_solto(ident, o.x, o.y)
    assert not o.aberto


def test_clique_curto_em_objeto_do_menu_nao_arrasta(comp):
    ident = comp.pegar_do_menu("bola", 900, 300)
    comp.soltar_solto(ident, 900, 300)
    rodar(comp, 4)
    b = comp.solto(ident)
    comp.apertar_solto(ident, b.x, b.y)
    comp.mover_solto(ident, b.x + 2, b.y)
    assert not b.pego
    comp.soltar_solto(ident, b.x + 2, b.y)
    assert b.vy < 0                         # peteleco


def test_arrastar_objeto_ja_solto_pega_de_novo(comp):
    ident = comp.pegar_do_menu("aviao", 900, 300)
    comp.soltar_solto(ident, 900, 300)
    rodar(comp, 4)
    a = comp.solto(ident)
    assert a.pousou
    comp.apertar_solto(ident, a.x, a.y)
    comp.mover_solto(ident, a.x + 60, a.y - 80)
    assert a.pego
    comp.soltar_solto(ident, a.x + 60, a.y - 80)
    assert not a.pego


def test_guardar_some_e_libera_o_icone(comp):
    ident = comp.pegar_do_menu("livro", 900, 300)
    comp.soltar_solto(ident, 900, 300)
    comp.guardar_solto(ident)
    assert "livro" not in comp.nomes_fora()
    rodar(comp, 1)
    assert comp.solto(ident) is None
    assert comp.pegar_do_menu("livro", 100, 100) is not None


def test_fim_de_cena_nao_leva_embora_objeto_do_menu(comp):
    ident = comp.pegar_do_menu("bola", 900, 300)
    comp.soltar_solto(ident, 900, 300)
    comp.fim_de_cena("clique")
    rodar(comp, 1)
    assert comp.solto(ident) is not None


def test_objeto_do_menu_nao_deixa_o_relogio_em_repouso_ate_parar(comp):
    ident = comp.pegar_do_menu("bola", 900, 300)
    comp.soltar_solto(ident, 900, 300)
    assert not comp.tick(DT, None).repouso
    rodar(comp, 8)
    assert comp.solto(ident).parada


def test_falas_de_objetos_tem_folga_entre_si(comp):
    antes = comp._fala_id
    for _ in range(4):                       # quatro ações seguidas, no mesmo segundo
        ident = comp.pegar_do_menu("bola", 900, 300)
        comp.guardar_solto(ident)
    assert comp._fala_id - antes <= 1


# ------------------------------------------------------------------ a janela
def _inv(comp):
    w = JanelaInventario(comp)
    w.abrir(QRect(900, 900, 104, 104), QRect(*AREA), set())
    return w


def test_inventario_abre_perto_do_blip_e_dentro_da_tela(comp):
    w = _inv(comp)
    assert w.aberto and w.isVisible()
    assert QRect(*AREA).contains(w.geometry().adjusted(26, 26, -26, -26))
    for _ in range(12):                      # o pop termina
        w.passo(DT, QRect(900, 900, 104, 104), QRect(*AREA), set(), QPointF(950, 950))
    img = w.grab().toImage()
    assert sum(1 for x in range(0, img.width(), 2) for y in range(0, img.height(), 2)
               if img.pixelColor(x, y).alpha() > 0) > 500


def test_inventario_arrastar_do_icone_cria_o_objeto(comp):
    w = _inv(comp)
    i = [n for n, _ in comp.itens_menu()].index("livro")
    centro = w._celula(i).center().toPoint()
    QTest.mousePress(w, Qt.MouseButton.LeftButton, pos=centro)
    assert comp.nomes_fora() == {"livro"} and not w.aberto
    ident = next(iter(comp._soltos))
    assert comp.solto(ident).pego
    QTest.mouseMove(w, centro + QPoint(0, -300))
    QTest.mouseRelease(w, Qt.MouseButton.LeftButton, pos=centro + QPoint(0, -300))
    assert not comp.solto(ident).pego and not w.isVisible()


def test_inventario_icone_de_objeto_fora_nao_pega(comp):
    comp.pegar_do_menu("bola", 10, 10)
    w = JanelaInventario(comp)
    w.abrir(QRect(900, 900, 104, 104), QRect(*AREA), comp.nomes_fora())
    centro = w._celula(0).center().toPoint()
    QTest.mousePress(w, Qt.MouseButton.LeftButton, pos=centro)
    assert len([s for s in comp._soltos.values() if s.obj.nome == "bola"]) == 1
    QTest.mouseRelease(w, Qt.MouseButton.LeftButton, pos=centro)


def test_inventario_fecha_sozinho_sem_o_mouse_por_perto(comp):
    w = _inv(comp)
    for _ in range(round(6 / DT)):
        w.passo(DT, QRect(900, 900, 104, 104), QRect(*AREA), set(), QPointF(5, 5))
    assert not w.isVisible() and not w.aberto


def test_botao_direito_na_cabeca_pede_o_inventario(comp):
    j = JanelaBlip(comp)
    pedidos = []
    j.menu_pedido.connect(lambda: pedidos.append(1))
    s = comp.tick(DT, None)
    j.aplicar(s)
    cx, cy, cw, ch = comp.cabeca()
    g = QPoint(round(cx + cw / 2), round(cy + ch / 2))
    QTest.mouseClick(j, Qt.MouseButton.RightButton, pos=j.mapFromGlobal(g))
    assert pedidos == [1]
    QTest.mouseClick(j, Qt.MouseButton.RightButton, pos=QPoint(1, 1))
    assert pedidos == [1]


def test_soltar_em_cima_do_inventario_aberto_guarda(comp):
    w = _inv(comp)
    comp.zona_guardar = w.contem
    ident = comp.pegar_do_menu("livro", 1500, 300)      # tirou do menu e levou para longe
    comp.mover_solto(ident, 1500, 300)
    assert comp.segurando
    centro = w.geometry().center()
    comp.mover_solto(ident, centro.x(), centro.y())
    w.passo(DT, QRect(900, 900, 104, 104), QRect(*AREA), comp.nomes_fora(), QPointF(centro), True)
    assert w._recebe
    comp.soltar_solto(ident, centro.x(), centro.y())
    assert "livro" not in comp.nomes_fora()


def test_soltar_fora_do_inventario_nao_guarda(comp):
    w = _inv(comp)
    comp.zona_guardar = w.contem
    ident = comp.pegar_do_menu("livro", 1500, 300)
    comp.soltar_solto(ident, 1500, 300)
    assert "livro" in comp.nomes_fora()


def test_pegar_e_soltar_no_proprio_inventario_cai_no_chao(comp):
    w = _inv(comp)
    comp.zona_guardar = w.contem
    centro = w._celula(1).center().toPoint()
    QTest.mousePress(w, Qt.MouseButton.LeftButton, pos=centro)
    QTest.mouseRelease(w, Qt.MouseButton.LeftButton, pos=centro)
    assert comp.nomes_fora() != set() and not w.aberto     # ficou na tela, não voltou


def _global(w, p):
    g = w.mapToGlobal(p)
    return g.x(), g.y()


def test_arrastar_item_do_inventario_fecha_e_nao_guarda_ao_soltar_na_caixa(comp):
    w = _inv(comp)
    comp.zona_guardar = w.contem
    c = w._celula(1).center().toPoint()
    QTest.mousePress(w, Qt.MouseButton.LeftButton, pos=c)
    QTest.mouseMove(w, pos=c + QPoint(40, 0))
    assert w.saindo and not w.contem(*_global(w, c))
    QTest.mouseRelease(w, Qt.MouseButton.LeftButton, pos=c)   # soltou de volta em cima da caixa
    assert comp.nomes_fora() != set() and not w.aberto


def test_inventario_que_some_ainda_entrega_o_arrasto(comp):
    w = _inv(comp)
    c = w._celula(1).center().toPoint()
    QTest.mousePress(w, Qt.MouseButton.LeftButton, pos=c)
    QTest.mouseMove(w, pos=c + QPoint(200, 0))
    for _ in range(60):
        w.passo(DT, QRect(900, 900, 104, 104), QRect(*AREA), comp.nomes_fora(), QPointF(0, 0), True)
    assert w.isVisible() and w._pegado is not None        # não se escondeu no meio do arrasto
    QTest.mouseRelease(w, Qt.MouseButton.LeftButton, pos=c + QPoint(200, 0))
    assert not w.aberto and not w.isVisible() and not comp.segurando


def test_tremidinha_no_clique_nao_fecha(comp):
    w = _inv(comp)
    c = w._celula(1).center().toPoint()
    QTest.mousePress(w, Qt.MouseButton.LeftButton, pos=c)
    QTest.mouseMove(w, pos=c + QPoint(2, 0))
    assert not w.saindo
    QTest.mouseRelease(w, Qt.MouseButton.LeftButton, pos=c + QPoint(2, 0))
    assert comp.nomes_fora() == {w.item_na_celula(1)}      # soltou: cai no chão, não volta


def test_botao_direito_no_inventario_fecha(comp):
    w = _inv(comp)
    QTest.mouseClick(w, Qt.MouseButton.RightButton, pos=QPoint(60, 60))
    for _ in range(round(0.5 / DT)):
        w.passo(DT, QRect(900, 900, 104, 104), QRect(*AREA), set(), QPointF(950, 950))
    assert not w.isVisible()


def test_objeto_de_cena_nao_fala(comp):
    b = Bola(900, 500, 7, 1.0)
    ident = comp.soltar(b)                  # sem do_menu
    comp.locutor.calar()
    comp._fala_solto_em = -1e9
    antes = comp._fala_id
    comp.clicar_solto(ident, 890, 500)
    comp.tick(DT, None)
    assert comp._fala_id == antes


# ------------------------------------------------------------------ carrossel
from PySide6.QtCore import QPoint as _P  # noqa: E402
from PySide6.QtGui import QWheelEvent  # noqa: E402
from PySide6.QtWidgets import QApplication  # noqa: E402

BLIP = QRect(900, 900, 104, 104)


@pytest.fixture
def muitos(monkeypatch, comp):
    """Mais itens que células (até os itens novos chegarem, com adereços de cena)."""
    antes = comp.itens_menu()
    monkeypatch.setattr(comp, "itens_menu", lambda: antes + [("cafe", "Café"), ("lupa", "Lupa")])


def test_seta_mostra_o_proximo_item(comp, muitos):
    w = _inv(comp)
    QTest.mouseClick(w, Qt.MouseButton.LeftButton, pos=w._seta(+1).center().toPoint())
    assert w.carrossel.indices()[0] == 1
    assert w.item_na_celula(0) == "livro"
    QTest.mouseClick(w, Qt.MouseButton.LeftButton, pos=w._seta(-1).center().toPoint())
    QTest.mouseClick(w, Qt.MouseButton.LeftButton, pos=w._seta(-1).center().toPoint())
    assert w.item_na_celula(0) == comp.itens_menu()[-1][0] == "lupa"


def test_clicar_na_seta_nao_pega_objeto(comp, muitos):
    w = _inv(comp)
    QTest.mouseClick(w, Qt.MouseButton.LeftButton, pos=w._seta(+1).center().toPoint())
    assert comp.nomes_fora() == set() and w.aberto


def test_rodinha_anda_o_carrossel(comp, muitos):
    w = _inv(comp)
    pos = w._celula(1).center()
    ev = QWheelEvent(pos, w.mapToGlobal(pos), _P(0, 0), _P(0, -120), Qt.MouseButton.NoButton,
                     Qt.KeyboardModifier.NoModifier, Qt.ScrollPhase.NoScrollPhase, False)
    QApplication.sendEvent(w, ev)
    assert w.carrossel.indices()[0] == 1


def test_inventario_fecha_com_mouse_longe(comp):
    w = _inv(comp)
    w.passo(DT, BLIP, QRect(*AREA), set(), QPointF(w.geometry().center()))
    longe = QPointF(w.geometry().right() + 400, w.geometry().center().y())
    w.passo(DT, BLIP, QRect(*AREA), set(), longe)
    assert w._saindo


def test_inventario_nao_fecha_longe_se_segurando(comp):
    w = _inv(comp)
    longe = QPointF(w.geometry().right() + 400, w.geometry().center().y())
    w.passo(DT, BLIP, QRect(*AREA), set(), longe, True)
    assert not w._saindo


def test_carrossel_lembra_entre_aberturas(comp, muitos):
    w = _inv(comp)
    w.carrossel.andar(+1)
    w.fechar(ja=True)
    w.abrir(BLIP, QRect(*AREA), set())
    assert w.carrossel.indices()[0] == 1


def test_pegar_pela_celula_depois_de_andar(comp, muitos):
    w = _inv(comp)
    w.carrossel.andar(+1)
    w.carrossel.passo(1.0)
    QTest.mousePress(w, Qt.MouseButton.LeftButton, pos=w._celula(0).center().toPoint())
    assert comp.nomes_fora() == {"livro"}


def _clicar(comp, ident, x, y):
    comp.apertar_solto(ident, x, y)
    comp.soltar_solto(ident, x, y)


def test_balao_estourado_volta_ao_inventario(comp):
    ident = comp.pegar_do_menu("balao", 900, 500)
    comp.soltar_solto(ident, 900, 500)
    _clicar(comp, ident, 900, 500)
    assert "balao" in comp.nomes_fora()
    rodar(comp, 1.0)
    assert "balao" not in comp.nomes_fora() and comp.solto(ident) is None


def test_guardar_balao_durante_estouro_nao_duplica(comp):
    ident = comp.pegar_do_menu("balao", 900, 500)
    comp.soltar_solto(ident, 900, 500)
    _clicar(comp, ident, 900, 500)
    comp.guardar_solto(ident)
    _clicar(comp, ident, 900, 500)
    rodar(comp, 1.0)
    assert comp.solto(ident) is None
    assert comp.pegar_do_menu("balao", 100, 100) is not None


# ------------------------------------------------------------------ o Blip anda de skate
from blip_desktop.diretor import Evento  # noqa: E402
from blip_desktop.rosto import Humor  # noqa: E402


def _entregar(comp):
    x, y = comp.mundo.x, comp.mundo.y - 20
    ident = comp.pegar_do_menu("skate", x, y)
    comp.soltar_solto(ident, x, y)
    return ident


def _skates(comp):
    return [s for s in comp._soltos.values() if s.obj.nome == "skate"]


def test_skate_entregue_comeca_a_volta_e_termina_limpo(comp):
    _entregar(comp)
    assert comp.diretora.ativa == Evento.SKATE
    rodar(comp, 2.0)
    assert comp.mundo.altura_extra > 0 and "skate" in comp.nomes_fora()
    assert _skates(comp) == []
    assert comp.tick(DT, None).mao[0] == "skate"
    x0 = comp.mundo.x
    rodar(comp, 3.0)
    assert abs(comp.mundo.x - x0) > 20                       # andou em cima dele
    rodar(comp, 14.0)
    assert comp.diretora.ativa is None and comp.mundo.altura_extra == 0
    assert comp.skate_largado() is not None and "skate" in comp.nomes_fora()
    assert comp._mao is None


def test_skate_solto_longe_nao_comeca_cena(comp):
    x = comp.mundo.x + 500
    ident = comp.pegar_do_menu("skate", x, 900)
    comp.soltar_solto(ident, x, 900)
    assert comp.diretora.ativa is None


def test_skate_entregue_dormindo_nao_comeca_cena(comp):
    comp._sono = "dormindo"
    _entregar(comp)
    assert comp.diretora.ativa is None


@pytest.mark.parametrize("t", [0.2, 1.5, 4.0, 9.0])
def test_clique_cancela_a_volta_e_deixa_o_skate(comp, t):
    _entregar(comp)
    rodar(comp, t)
    x, y, w, h = comp.cabeca()
    comp.apertar(x + w / 2, y + h / 2)
    comp.tick(DT, None)
    comp.soltar_botao(x + w / 2, y + h / 2)
    rodar(comp, 1.0)
    assert comp.diretora.ativa is None and comp.mundo.altura_extra == 0
    sk = _skates(comp)
    assert len(sk) == 1 and sk[0].do_menu and not sk[0].sumindo
    assert "skate" in comp.nomes_fora() and comp._mao is None


def test_evento_skate_so_com_skate_parado_no_chao(comp):
    assert Evento.SKATE not in comp._contexto().permitidos
    x = comp.mundo.x + 250
    ident = comp.pegar_do_menu("skate", x, 900)
    comp.soltar_solto(ident, x, 900)
    rodar(comp, 3.0)
    assert Evento.SKATE in comp._contexto().permitidos
    comp.locutor.calar()
    rodar(comp, 0.1)
    assert comp.encenar(Evento.SKATE)
    rodar(comp, 30.0)
    assert comp.diretora.ativa is None and comp.mundo.altura_extra == 0
    assert abs(comp.mundo.x - x) < 6 * 64 and comp.skate_largado() is not None


def test_skate_arremessado_passando_assusta(comp):
    y = comp.mundo.y - 10
    x = comp.mundo.x - 300
    ident = comp.pegar_do_menu("skate", x, y)
    for i in range(6):
        comp.mover_solto(ident, x + i * 30, y)
        comp.tick(DT, None)
    comp.soltar_solto(ident, x + 150, y)
    assert comp.diretora.ativa is None
    vistos = set()
    for _ in range(90):
        comp.tick(DT, None)
        vistos.add(comp._reacao_humor)
    assert Humor.SURPRESO in vistos


def test_skate_desce_ao_lado_dele(comp):
    _entregar(comp)
    rodar(comp, 19.0)
    ident = comp.skate_largado()
    assert comp.diretora.ativa is None and ident is not None
    assert abs(comp.solto(ident).x - comp.mundo.x) >= 0.6 * 64


def test_skate_jogado_com_forca_perto_dele_nao_e_entrega(comp):
    x, y = comp.mundo.x - 180, comp.mundo.y - 20
    ident = comp.pegar_do_menu("skate", x, y)
    for i in range(7):
        comp.mover_solto(ident, x + i * 30, y)
        comp.tick(DT, None)
    comp.soltar_solto(ident, comp.mundo.x, y)
    assert comp.diretora.ativa is None


def test_skate_encostado_na_parede_da_para_subir(comp):
    borda = comp.area[0] + comp.area[2] - 3
    ident = comp.pegar_do_menu("skate", borda, 900)
    comp.soltar_solto(ident, borda, 900)
    rodar(comp, 3.0)
    comp.locutor.calar()
    rodar(comp, 0.1)
    assert comp.encenar(Evento.SKATE)
    subiu = False
    for _ in range(round(30.0 / DT)):
        comp.tick(DT, None)
        subiu = subiu or comp.mundo.altura_extra > 0
    assert subiu


def test_bomba_no_blip_dormindo_nao_acorda_falando(comp):
    comp._sono = "dormindo"
    x = comp.mundo.x
    ident = comp.pegar_do_menu("tinta", x, comp.mundo.y - 200)
    comp.soltar_solto(ident, x, comp.mundo.y - 200)
    vistos = set()
    for _ in range(90):
        comp.tick(DT, None)
        vistos.add(comp._reacao_humor)
    s = comp.tick(DT, None)
    assert len(s.manchas) == 1
    assert comp.ultima_fala is None or comp.ultima_fala.gatilho != "tinta_quase"
    assert Humor.SURPRESO not in vistos


def _arrastar_blip_e_soltar(comp, tx, ty):
    x, y, w, h = comp.cabeca()
    x, y = x + w / 2, y + h / 2
    comp.apertar(x, y)
    comp.tick(DT, (x, y))
    for i in range(1, 11):
        px, py = x + (tx - x) * i / 10, y + (ty - y) * i / 10
        comp.mover(px, py)
        comp.tick(DT, (px, py))
    for _ in range(30):
        comp.tick(DT, (tx, ty))
    comp.soltar_botao(tx, ty)


def _skate_parado(comp, x):
    ident = comp.pegar_do_menu("skate", x, 900)
    comp.soltar_solto(ident, x, 900)
    rodar(comp, 3.0)
    comp.locutor.calar()
    return ident


def _subiu(comp, s=3.0):
    subiu = False
    for _ in range(round(s / DT)):
        comp.tick(DT, None)
        subiu = subiu or comp.mundo.altura_extra > 0
    return subiu


@pytest.mark.parametrize("altura", [150, 12])          # quicando e assentando de primeira
def test_blip_solto_em_cima_do_skate_parado_anda(comp, altura):
    x = comp.mundo.x + 300
    _skate_parado(comp, x)
    _arrastar_blip_e_soltar(comp, x, comp.mundo.y - altura)
    assert _subiu(comp)
    assert comp.diretora.ativa == Evento.SKATE


def test_blip_solto_longe_do_skate_nao_monta(comp):
    x = comp.mundo.x + 300
    _skate_parado(comp, x)
    _arrastar_blip_e_soltar(comp, x + 4 * 64, comp.mundo.y - 150)
    assert not _subiu(comp)


def test_blip_solto_em_skate_rolando_nao_monta(comp):
    x = comp.mundo.x + 300
    ident = _skate_parado(comp, x)
    _arrastar_blip_e_soltar(comp, x, comp.mundo.y - 150)
    comp.solto(ident).vx = 600            # ainda rolando quando ele pousa
    assert not _subiu(comp, 1.0)


# ------------------------------------------------------------------ pipa com linha
def test_saida_tem_linha_so_enquanto_seguram(comp):
    ident = comp.pegar_do_menu("pipa", 900, 800)
    s = comp.tick(DT, None)
    assert [l.dono for l in s.linhas] == ["cursor"] and not s.repouso
    assert (s.linhas[0].x0, s.linhas[0].y0) == (900, 800)
    comp.mover_solto(ident, 950, 800)
    comp.soltar_solto(ident, 1300, 800)
    assert [l.dono for l in comp.tick(DT, None).linhas] == ["fade"]
    rodar(comp, 1.0)
    assert comp.tick(DT, None).linhas == []


def test_pegar_a_pipa_caida_cria_a_linha_de_novo(comp):
    ident = comp.pegar_do_menu("pipa", 1300, 800)
    comp.mover_solto(ident, 1310, 800)
    comp.soltar_solto(ident, 1310, 800)
    rodar(comp, 6.0)
    p = comp.solto(ident)
    assert p.deitada
    comp.apertar_solto(ident, p.x, p.y)
    comp.mover_solto(ident, p.x + 30, p.y - 30)
    assert [l.dono for l in comp.tick(DT, None).linhas] == ["cursor"]


def test_guardar_a_pipa_voando_some_com_a_linha(comp):
    ident = comp.pegar_do_menu("pipa", 900, 800)
    comp.tick(DT, None)
    comp.guardar_solto(ident)
    rodar(comp, 1.5)
    assert comp.tick(DT, None).linhas == [] and "pipa" not in comp.nomes_fora()


def _entregar_pipa(comp):
    x, y = comp.mundo.x, comp.mundo.y - 20
    ident = comp.pegar_do_menu("pipa", x, y)
    comp.mover_solto(ident, x, y)
    comp.soltar_solto(ident, x, y)
    return ident


def test_pipa_entregue_ele_empina_e_guarda(comp):
    ident = _entregar_pipa(comp)
    assert comp.diretora.ativa == Evento.PIPA
    rodar(comp, 6.0)
    s = comp.tick(DT, None)
    assert [l.dono for l in s.linhas] == ["blip"]
    assert comp.solto(ident).y < comp.mundo.y - 64
    rodar(comp, 25.0)
    assert comp.diretora.ativa is None and "pipa" not in comp.nomes_fora()
    rodar(comp, 1.0)
    assert comp.tick(DT, None).linhas == []


def test_o_blip_segura_a_linha_na_mao(comp):
    _entregar_pipa(comp)
    rodar(comp, 5.0)
    l = comp.tick(DT, None).linhas[0]
    mx, my = comp.ponto_da_mao("dir")
    assert abs(l.x0 - mx) < 8 and abs(l.y0 - my) < 8


@pytest.mark.parametrize("t", [0.5, 4.0, 10.0, 16.0])
def test_clique_no_blip_cancela_e_a_pipa_cai_deitada(comp, t):
    ident = _entregar_pipa(comp)
    rodar(comp, t)
    if comp.diretora.ativa != Evento.PIPA or "pipa" not in comp.nomes_fora():
        pytest.skip("a volta já tinha acabado (ou ele já guardou)")
    x, y, w, h = comp.cabeca()
    comp.apertar(x + w / 2, y + h / 2)
    comp.tick(DT, None)
    comp.soltar_botao(x + w / 2, y + h / 2)
    rodar(comp, 6.0)
    p = comp.solto(ident)
    assert comp.diretora.ativa != Evento.PIPA and comp.pipa_do_blip is None
    assert p is not None and p.deitada and comp.tick(DT, None).linhas == []


def test_clique_na_pipa_do_blip_cancela(comp):
    ident = _entregar_pipa(comp)
    rodar(comp, 6.0)
    assert comp.diretora.ativa == Evento.PIPA
    p = comp.solto(ident)
    comp.apertar_solto(ident, p.x, p.y)
    comp.soltar_solto(ident, p.x, p.y)
    rodar(comp, 6.0)
    assert comp.diretora.ativa != Evento.PIPA and comp.solto(ident).deitada


def test_pipa_entregue_dormindo_so_cai(comp):
    comp._sono = "dormindo"
    ident = _entregar_pipa(comp)
    assert comp.diretora.ativa is None
    rodar(comp, 5.0)
    assert comp.solto(ident).deitada


def _cortar_no_meio(comp):
    ident = _entregar_pipa(comp)
    rodar(comp, 8.0)
    l = comp.tick(DT, None).linhas[0]
    from blip_desktop.linhas import ponto
    mx, my = ponto(l, 0.5)
    return ident, l, comp.clicar_linha(l.id, mx, my)


def test_cortar_a_linha_do_blip(comp):
    ident, l, r = _cortar_no_meio(comp)
    assert r == "cortou"
    linhas = comp.tick(DT, None).linhas
    assert sorted(x.dono for x in linhas) == ["fade", "solta"] and comp.diretora.ativa is None
    assert comp.pipa_do_blip is None
    assert comp.ultima_fala is not None and comp.ultima_fala.gatilho == "pipa_cortou"
    solta = next(x for x in linhas if x.dono == "solta")
    assert solta.id == l.id and comp.solto(ident).ponta_solta is not None


def test_agarrar_a_linha_solta_volta_a_empinar(comp):
    ident, l, _ = _cortar_no_meio(comp)
    rodar(comp, 0.2)
    sol = next(x for x in comp.tick(DT, None).linhas if x.dono == "solta")
    assert comp.clicar_linha(sol.id, sol.x0, sol.y0) == "agarrou"
    comp.mover_solto(ident, sol.x0 + 40, sol.y0)
    donos = [x.dono for x in comp.tick(DT, None).linhas if x.id == sol.id]
    assert donos == ["cursor"] and comp.segurando
    comp.soltar_solto(ident, sol.x0 + 40, sol.y0)
    rodar(comp, 6.0)
    assert comp.solto(ident).deitada


def test_linha_solta_some_quando_a_pipa_pousa(comp):
    ident, _, _ = _cortar_no_meio(comp)
    rodar(comp, 8.0)
    assert comp.tick(DT, None).linhas == [] and comp.solto(ident).deitada


def test_clicar_no_pedaco_em_fade_nao_faz_nada(comp):
    ident, _, _ = _cortar_no_meio(comp)
    fade = next(x for x in comp.tick(DT, None).linhas if x.dono == "fade")
    assert comp.clicar_linha(fade.id, fade.x0, fade.y0) == ""
    assert sum(1 for x in comp.tick(DT, None).linhas if x.dono != "fade") == 1


# ------------------------------------------------------------------ recolher o que ficou no chão
def _largar(comp, nome, x, y=900):
    ident = comp.pegar_do_menu(nome, x, y)
    comp.mover_solto(ident, x, y)
    comp.soltar_solto(ident, x, y)
    return ident


def test_item_esquecido_40s_ele_recolhe(comp):
    x = comp.mundo.x + 300
    _largar(comp, "bola", x)
    rodar(comp, 38.0)
    assert "bola" in comp.nomes_fora() and comp.diretora.ativa != Evento.GUARDAR
    rodar(comp, 20.0)
    assert "bola" not in comp.nomes_fora()


def test_mexer_no_item_zera_a_contagem(comp):
    x = comp.mundo.x + 300
    ident = _largar(comp, "livro", x)
    rodar(comp, 30.0)
    o = comp.solto(ident)
    comp.apertar_solto(ident, o.x, o.y)
    comp.mover_solto(ident, o.x + 20, o.y - 20)
    comp.soltar_solto(ident, o.x + 20, o.y - 20)
    rodar(comp, 20.0)
    assert "livro" in comp.nomes_fora()


def test_nao_recolhe_enquanto_o_dono_segura_algo(comp):
    x = comp.mundo.x + 300
    _largar(comp, "bola", x)
    rodar(comp, 30.0)
    outro = comp.pegar_do_menu("livro", 200, 300)
    for i in range(round(25.0 / DT)):
        comp.mover_solto(outro, 200 + (i % 2), 300)
        comp.tick(DT, None)
        assert comp.diretora.ativa != Evento.GUARDAR
    assert "bola" in comp.nomes_fora()


def test_dono_pega_o_item_no_caminho_a_cena_desiste(comp):
    x = comp.mundo.x + 700
    ident = _largar(comp, "bola", x)
    for _ in range(round(70.0 / DT)):
        comp.tick(DT, None)
        if comp.diretora.ativa == Evento.GUARDAR:
            break
    assert comp.diretora.ativa == Evento.GUARDAR
    rodar(comp, 0.5)
    o = comp.solto(ident)
    comp.apertar_solto(ident, o.x, o.y)
    comp.mover_solto(ident, o.x - 300, o.y - 200)
    rodar(comp, 0.5)
    assert comp.diretora.ativa != Evento.GUARDAR and "bola" in comp.nomes_fora()
    comp.soltar_solto(ident, o.x - 300, o.y - 200)


def test_varios_itens_pausas_diferentes(comp):
    for i, nome in enumerate(("bola", "livro", "aviao")):
        _largar(comp, nome, 300 + i * 150)
    pausas = []
    antes = comp.diretora.ativa
    for _ in range(round(200.0 / DT)):
        comp.tick(DT, None)
        if antes == Evento.GUARDAR and comp.diretora.ativa != Evento.GUARDAR:
            pausas.append(comp._recolher_em - comp.agora)
        antes = comp.diretora.ativa
        if not ({"bola", "livro", "aviao"} & comp.nomes_fora()):
            break
    assert not ({"bola", "livro", "aviao"} & comp.nomes_fora())
    assert len(pausas) >= 2 and all(2.9 <= p <= 12.1 for p in pausas) and len(set(pausas)) == len(pausas)


def test_balao_no_teto_nao_conta(comp):
    ident = _largar(comp, "balao", comp.mundo.x + 300, 600)
    rodar(comp, 25.0)
    assert comp._soltos[ident].parado_s == 0.0


def test_bomba_nao_entra(comp):
    x = comp.mundo.x + 300
    ident = comp.pegar_do_menu("tinta", x, comp.area[3] - 10)
    comp.soltar_solto(ident, x, comp.area[3] - 10)
    rodar(comp, 3.0)
    s = comp._soltos.get(ident)
    if s is not None:
        rodar(comp, 45.0)
        assert comp._soltos[ident].parado_s == 0.0


def test_skate_as_vezes_da_uma_volta_antes(comp, monkeypatch):
    x = comp.mundo.x + 300
    _largar(comp, "skate", x)
    monkeypatch.setattr(comp._rng, "random", lambda: 0.1)
    vistos = []
    for _ in range(round(120.0 / DT)):
        comp.tick(DT, None)
        if comp.diretora.ativa is not None and (not vistos or vistos[-1] != comp.diretora.ativa):
            vistos.append(comp.diretora.ativa)
        if "skate" not in comp.nomes_fora():
            break
    assert "skate" not in comp.nomes_fora()
    i = vistos.index(Evento.SKATE)
    assert Evento.GUARDAR in vistos[i + 1:]


def test_clique_cancela_o_recolhimento(comp):
    x = comp.mundo.x + 700
    ident = _largar(comp, "bola", x)
    for _ in range(round(70.0 / DT)):
        comp.tick(DT, None)
        if comp.diretora.ativa == Evento.GUARDAR:
            break
    assert comp.diretora.ativa == Evento.GUARDAR
    x, y, w, h = comp.cabeca()
    comp.apertar(x + w / 2, y + h / 2)
    comp.tick(DT, None)
    comp.soltar_botao(x + w / 2, y + h / 2)
    comp.tick(DT, None)
    assert comp.diretora.ativa != Evento.GUARDAR and "bola" in comp.nomes_fora()
    assert comp._soltos[ident].parado_s < 1.0


def test_correr_com_a_pipa_parar_e_entregar_devagar(comp):
    x, y = comp.mundo.x, comp.mundo.y - 20
    ident = comp.pegar_do_menu("pipa", x - 400, y)
    for i in range(1, 21):                              # rápido até ele
        comp.mover_solto(ident, x - 400 + 20 * i, y)
        comp.tick(DT, None)
    rodar(comp, 2.0)                                    # parou do lado dele
    comp.soltar_solto(ident, x, y)
    assert comp.diretora.ativa == Evento.PIPA


def _ate_montar(comp, s=120.0):
    for _ in range(round(s / DT)):
        comp.tick(DT, None)
        if comp.mundo.altura_extra > 0:
            return True
    return False


def test_volta_antes_de_guardar_cancelada_nao_guarda_logo(comp, monkeypatch):
    x = comp.mundo.x + 300
    _largar(comp, "skate", x)
    monkeypatch.setattr(comp._rng, "random", lambda: 0.1)
    assert _ate_montar(comp)
    hx, hy, w, h = comp.cabeca()
    comp.apertar(hx + w / 2, hy + h / 2)
    comp.tick(DT, None)
    comp.soltar_botao(hx + w / 2, hy + h / 2)
    rodar(comp, 15.0)
    assert "skate" in comp.nomes_fora()


def test_volta_antes_cancelada_na_caminhada_nao_marca_o_proximo_skate(comp, monkeypatch):
    x = comp.mundo.x + 600
    _largar(comp, "skate", x)
    monkeypatch.setattr(comp._rng, "random", lambda: 0.1)
    for _ in range(round(70.0 / DT)):
        comp.tick(DT, None)
        if comp.diretora.ativa == Evento.SKATE:
            break
    assert comp.diretora.ativa == Evento.SKATE and comp.mundo.altura_extra == 0
    hx, hy, w, h = comp.cabeca()
    comp.apertar(hx + w / 2, hy + h / 2)
    comp.tick(DT, None)
    comp.soltar_botao(hx + w / 2, hy + h / 2)
    comp.tick(DT, None)
    assert not comp.skate.para_guardar and not comp.skate.ja_em_cima


# ------------------------------------------------------------------ bomba de tinta e manchas
def test_bomba_do_menu_deixa_mancha_e_volta_ao_inventario(comp):
    x = comp.mundo.x + 500
    ident = comp.pegar_do_menu("tinta", x, 400)
    comp.soltar_solto(ident, x, 400)
    rodar(comp, 1.5)
    s = comp.tick(DT, None)
    assert "tinta" not in comp.nomes_fora() and comp.solto(ident) is None
    assert len(s.manchas) == 1 and abs(s.manchas[0].x - x) < 64
    assert s.manchas[0].cor in range(5)


def test_bomba_no_blip_mancha_ao_lado_e_fala_quase(comp):
    x = comp.mundo.x
    ident = comp.pegar_do_menu("tinta", x, comp.mundo.y - 200)
    comp.soltar_solto(ident, x, comp.mundo.y - 200)
    rodar(comp, 1.5)
    s = comp.tick(DT, None)
    assert len(s.manchas) == 1 and abs(s.manchas[0].x - comp.mundo.x) >= 0.75 * 64
    assert comp.ultima_fala is not None and comp.ultima_fala.gatilho == "tinta_quase"


def test_mancha_no_fade_tira_o_repouso(comp):
    comp.manchas.nova(500, 900, 0, 1)
    rodar(comp, 6.3)
    assert not comp.tick(DT, None).repouso


def test_inventario_mostra_o_cabide_quando_tem_chapeu_e_refaz_o_carrossel(comp):
    w = _inv(comp)
    n0 = w.carrossel.n
    assert "acessorios" not in [n for n, _ in comp.itens_menu()]     # sem acessório, sem cabide
    comp.colecao.ganhar("touca")
    w.abrir(BLIP, QRect(*AREA), set())
    assert w.carrossel.n == n0                    # pendente: só aparece depois da cena
    comp.colecao.cena_feita("touca", 0)
    w.abrir(BLIP, QRect(*AREA), set())
    assert w.carrossel.n == n0 + 1                # o cabide, não um item por chapéu
    comp.colecao.ganhar("coroa"); comp.colecao.cena_feita("coroa", 0)
    w.abrir(BLIP, QRect(*AREA), set())
    assert w.carrossel.n == n0 + 1
    assert not any(n.startswith("chapeu:") for n, _ in comp.itens_menu())
    assert comp.itens_acessorios() == [("chapeu:touca", "Touca"), ("chapeu:coroa", "Coroa")]
    w.carrossel.inicio = n0 - 1
    assert w.item_na_celula(1) == "acessorios"
    w.grab()                                      # desenha o cabide sem estourar


def _com_arara(comp, *chapeus):
    for c in chapeus or ("touca", "coroa"):
        comp.colecao.ganhar(c); comp.colecao.cena_feita(c, 0)
    w = _inv(comp)
    w.carrossel.inicio = w.carrossel.n - 2        # o cabide na célula do meio
    assert w.item_na_celula(1) == "acessorios"
    return w


def _passos(w, s=1.0, cursor=QPointF(950, 880), segurando=False):
    for _ in range(round(s / DT)):
        w.passo(DT, BLIP, QRect(*AREA), w._comp.nomes_fora(), cursor, segurando)


def _clicar_cabide(w):
    QTest.mouseClick(w, Qt.MouseButton.LeftButton, pos=w._celula(1).center().toPoint())


def test_clicar_no_cabide_abre_a_coluna_em_cima_dele_e_nao_pega_nada(comp):
    w = _com_arara(comp)
    caixa_antes = QRectF(w._pos, w._tam.toSizeF())
    _clicar_cabide(w)
    assert w.arara_aberta and comp.nomes_fora() == set()
    _passos(w, 1.2)
    assert abs(w.arara.abertura - 1.0) < 0.02
    col = w.caixa_coluna()
    assert col.bottom() == pytest.approx(w._pos.y()) and col.top() < w._pos.y() - 150   # sobe do inventário
    cab = w._celula(1).translated(w._pos.x() - 26, w._pos.y() - w._topo)
    assert abs(col.center().x() - cab.center().x()) < 1                                  # em cima do cabide
    assert QRectF(w._pos, w._tam.toSizeF()) == caixa_antes                             # o inventário não sai do lugar
    assert w.geometry().top() <= col.top()                                             # a janela cresceu para caber
    assert [l.nome for l in w.linhas_arara] == ["chapeu", "chapeu:touca", "chapeu:coroa"]
    w.grab()


def test_clicar_de_novo_no_cabide_recolhe_e_a_janela_volta_ao_tamanho(comp):
    w = _com_arara(comp)
    alto = w.height()
    _clicar_cabide(w)
    _passos(w, 1.0)
    assert w.height() > alto
    _clicar_cabide(w)
    assert not w.arara_aberta and w.caixa_coluna() is not None     # recolhe animando
    _passos(w, 1.0)
    assert w.caixa_coluna() is None and w.height() == alto and w.aberto


def test_pegar_chapeu_na_coluna_nasce_na_mao_e_soltar_larga(comp):
    from blip_desktop.aderecos import Chapeu
    w = _com_arara(comp)
    _clicar_cabide(w)
    _passos(w, 1.2)
    i = [l.nome for l in w.linhas_arara].index("chapeu:coroa")
    pos = w.centro_da_linha(i).toPoint()
    QTest.mousePress(w, Qt.MouseButton.LeftButton, pos=pos)
    assert "chapeu:coroa" in comp.nomes_fora() and w.segurando_objeto
    ident = w._pegado
    assert isinstance(comp.solto(ident), Chapeu) and comp.solto(ident).pego
    QTest.mouseRelease(w, Qt.MouseButton.LeftButton, pos=pos)
    assert not w.segurando_objeto and not w.isVisible()
    assert not comp.solto(ident).pego


def test_chapeu_fora_aparece_apagado_e_nao_pega_de_novo(comp):
    w = _com_arara(comp)
    comp.pegar_do_menu("chapeu:touca", 300, 300)
    w.abrir(BLIP, QRect(*AREA), comp.nomes_fora())
    w.carrossel.inicio = w.carrossel.n - 2
    _clicar_cabide(w)
    _passos(w, 1.2)
    i = [l.nome for l in w.linhas_arara].index("chapeu:touca")
    QTest.mousePress(w, Qt.MouseButton.LeftButton, pos=w.centro_da_linha(i).toPoint())
    assert not w.segurando_objeto


def _muitos(comp, monkeypatch, n=9):
    monkeypatch.setattr(comp, "itens_acessorios", lambda: [(f"chapeu:c{i}", f"C{i}") for i in range(n)])


def test_coluna_com_muitos_itens_rola_com_a_rodinha(comp, monkeypatch):
    w = _com_arara(comp)
    _muitos(comp, monkeypatch)
    _clicar_cabide(w)
    _passos(w, 1.0)
    assert w._col_rolagem_max() > 0
    centro = w.centro_da_linha(2)
    ev = QWheelEvent(centro, w.mapToGlobal(centro), _P(0, 0), _P(0, -120), Qt.MouseButton.NoButton,
                     Qt.KeyboardModifier.NoModifier, Qt.ScrollPhase.NoScrollPhase, False)
    QApplication.sendEvent(w, ev)
    assert w.arara.rolagem_alvo > 0 and w.carrossel.indices()[0] == w.carrossel.n - 2   # não andou o carrossel
    _passos(w, 0.8)
    assert abs(w.arara.rolagem - w.arara.rolagem_alvo) < 0.5
    w.grab()


def test_setinha_do_alto_mostra_os_proximos_e_volta_ao_comeco(comp, monkeypatch):
    w = _com_arara(comp)
    _muitos(comp, monkeypatch, 5)
    _clicar_cabide(w)
    _passos(w, 1.0)
    maximo = w._col_rolagem_max()
    seta = w._col_seta().center().toPoint()
    alvos = []
    for _ in range(4):
        QTest.mouseClick(w, Qt.MouseButton.LeftButton, pos=w._col_seta().center().toPoint())
        alvos.append(w.arara.rolagem_alvo)
        _passos(w, 0.6)
    assert maximo in alvos and alvos[-1] < maximo and 0.0 in alvos      # chegou ao fim e deu a volta
    assert w.arara_aberta and seta


def test_setinha_do_alto_sem_mais_itens_recolhe(comp):
    w = _com_arara(comp)
    _clicar_cabide(w)
    _passos(w, 1.0)
    assert w._col_rolagem_max() == 0
    QTest.mouseClick(w, Qt.MouseButton.LeftButton, pos=w._col_seta().center().toPoint())
    assert not w.arara_aberta


def test_andar_o_carrossel_tirando_o_cabide_de_vista_recolhe_a_coluna(comp):
    w = _com_arara(comp)
    _clicar_cabide(w)
    _passos(w, 0.5)
    for _ in range(2):
        w._andar(+1)
    _passos(w, 1.0)
    assert w._col_x() is None
    assert not w.arara_aberta and w.caixa_coluna() is None


def test_soltar_chapeu_em_cima_da_coluna_guarda(comp):
    w = _com_arara(comp)
    _clicar_cabide(w)
    _passos(w, 1.2)
    c = w.caixa_coluna().center()
    assert w.contem(c.x(), c.y())


def test_inventario_nao_fecha_com_o_mouse_em_cima_da_coluna(comp):
    w = _com_arara(comp)
    _clicar_cabide(w)
    _passos(w, 0.8)
    topo = w.caixa_coluna().center()
    _passos(w, 7.0, cursor=topo)
    assert w.aberto and w.arara_aberta


# ------------------------------------------------------------------ textos miúdos (V11)
def test_textos_do_inventario_legiveis_e_cabem(comp):
    from PySide6.QtGui import QFontMetricsF

    from blip_desktop.arara import CATEGORIAS
    from blip_desktop.chapeus import CHAPEUS
    from blip_desktop.inventario import CELULA, COL_LARG, COL_TITULO
    from blip_desktop.textos import t
    w = JanelaInventario(comp)
    assert w._fonte.pointSizeF() >= 8 and w._fonte_titulo.pointSizeF() >= 8
    fm, ft = QFontMetricsF(w._fonte), QFontMetricsF(w._fonte_titulo)
    rotulos = [r for _, r in comp.itens_menu()] + [c.rotulo for c in CHAPEUS]
    for r in rotulos:
        assert fm.horizontalAdvance(r) <= CELULA.width() - 4, r
    for _, chave in CATEGORIAS:
        titulo = t(chave)
        assert ft.horizontalAdvance(titulo) <= CELULA.width() - 2, titulo     # o retângulo do título
    assert ft.height() <= COL_TITULO


def test_caixa_da_pista_sem_texto_escrito():
    """Texto desenhado não passa pela tabela de textos (regra 4) e a 3 px ninguém lê."""
    from PySide6.QtGui import QImage, QPainter

    from blip_desktop.desenho_aderecos import desenhar_adereco
    escritos = []

    class Espiao(QPainter):
        def drawText(self, *a):
            escritos.append(a[-1])
            return super().drawText(*a)
    img = QImage(200, 200, QImage.Format.Format_ARGB32)
    img.fill(0)
    p = Espiao(img)
    p.translate(100, 180)
    desenhar_adereco(p, "pista", 3.0, {"aberta": False})
    p.end()
    assert escritos == []


# ------------------------------------------------------------------ o recolher não apaga o que a pessoa fez
def _fez_algo(comp, nome, ident):
    """Escreve, desenha, põe dentro ou embrulha: o que a pessoa fez no item."""
    o = comp.solto(ident)
    if nome == "papel":
        comp.escrever_papel(ident, "Comprar pão")
    elif nome == "rabisco":
        from blip_desktop import rabisco
        comp.rabiscar(ident, rabisco.riscar(rabisco.VAZIO, (1, 1), (5, 5), 1))
    elif nome == "carta":
        o.conteudo = [{"tipo": "papel", "texto": "oi"}]
    elif nome == "caixa":
        assert o.embrulhar(1)
    return o


@pytest.mark.parametrize("nome", ["papel", "rabisco", "carta", "caixa"])
def test_recolher_nao_guarda_o_que_a_pessoa_fez(comp, nome):
    ident = _largar(comp, nome, comp.mundo.x + 300)
    rodar(comp, 3.0)
    o = _fez_algo(comp, nome, ident)
    feito = lambda: (getattr(o, "texto", None), getattr(o, "pontos", None),      # noqa: E731
                     list(getattr(o, "conteudo", [])), getattr(o, "embrulho", None))
    antes = feito()
    rodar(comp, 120.0)
    assert comp.solto(ident) is o and nome in comp.nomes_fora()
    assert feito() == antes and o.guarda_algo
    if nome == "papel":
        assert o.texto == "Comprar pão"


@pytest.mark.parametrize("nome", ["papel", "rabisco", "carta", "caixa"])
def test_recolher_guarda_o_item_vazio_como_antes(comp, nome):
    _largar(comp, nome, comp.mundo.x + 300)
    rodar(comp, 70.0)
    assert nome not in comp.nomes_fora()


def test_aviao_com_papel_dentro_nao_e_recolhido(comp):
    ident = _largar(comp, "aviao", comp.mundo.x + 300)
    comp.solto(ident).texto = "um recado"
    rodar(comp, 120.0)
    assert comp.solto(ident) is not None and comp.solto(ident).texto == "um recado"


# ------------------------------------------------------------------ nada que ele começa sozinho sai digitando
def rodar_ocioso(c, s, ocioso):
    """Roda com o Windows dizendo `ocioso` s sem tecla (12 s: pausa para o foco de 10 s, não para
    a regra dos 15 s; 20 s: pausa)."""
    vistos = set()
    for _ in range(round(s / DT)):
        c.definir_ocioso(ocioso)
        c.tick(DT, None)
        if c.diretora.ativa is not None:
            vistos.add(c.diretora.ativa)
    return vistos


def test_recolher_espera_a_pausa(comp):
    from blip_desktop.diretor import Evento as E
    _largar(comp, "bola", comp.mundo.x + 300)
    assert E.GUARDAR not in rodar_ocioso(comp, 60.0, 12.0)
    assert "bola" in comp.nomes_fora()
    assert E.GUARDAR in rodar_ocioso(comp, 20.0, 20.0)


# ------------------------------------------------------------------ o recolher paga orçamento; o perto espera a ausência
def _cenas(c, s):
    vistas = []
    for _ in range(round(s / DT)):
        c.tick(DT, None)
        a = c.diretora.ativa
        if a is not None and (not vistas or vistas[-1] != a):
            vistas.append(a)
    return vistas


def _esgotar_anda(c):
    o = c.diretor.orcamento
    for _ in range(o.restante("anda", c.agora, c.agitacao, c.economia)):
        o.gastar("anda", c.agora)


def test_perto_dele_espera_a_pessoa_sair(comp):
    from blip_desktop.diretor import Evento as E
    _largar(comp, "bola", comp.mundo.x + 2 * comp.lado)
    assert E.GUARDAR not in _cenas(comp, 55.0)                 # pausa (55 s), não ausência
    assert "bola" in comp.nomes_fora()
    assert E.GUARDAR in _cenas(comp, 20.0)                     # 75 s sem tocar em nada: arruma


def test_longe_dele_recolhe_na_pausa_e_gasta_um_anda(comp):
    from blip_desktop.diretor import Evento as E
    o = comp.diretor.orcamento
    antes = o.restante("anda", comp.agora, comp.agitacao)
    _largar(comp, "bola", comp.mundo.x + 6 * comp.lado)
    assert E.GUARDAR in _cenas(comp, 50.0)
    assert o.restante("anda", comp.agora, comp.agitacao) == antes - 1


def test_sem_orcamento_o_item_espera(comp):
    from blip_desktop.diretor import Evento as E
    _largar(comp, "bola", comp.mundo.x + 6 * comp.lado)
    _esgotar_anda(comp)
    assert E.GUARDAR not in _cenas(comp, 60.0)
    assert "bola" in comp.nomes_fora()
    comp.diretor.orcamento._gastos["anda"].clear()             # (passou a hora)
    assert E.GUARDAR in _cenas(comp, 5.0)


def test_skate_esquecido_sem_orcamento_nem_volta_nem_guarda(comp, monkeypatch):
    from blip_desktop.diretor import Evento as E
    _largar(comp, "skate", comp.mundo.x + 6 * comp.lado)
    monkeypatch.setattr(comp._rng, "random", lambda: 0.1)      # a volta sairia no sorteio
    _esgotar_anda(comp)
    vistas = _cenas(comp, 60.0)
    assert E.SKATE not in vistas and E.GUARDAR not in vistas and "skate" in comp.nomes_fora()


# ------------------------------------------------------------------ a entrega cancela o micro
def _espiar_falar_solto(comp):
    pedidos = []
    orig = comp._falar_solto
    comp._falar_solto = lambda g, chance=1.0: pedidos.append(g) or orig(g, chance)
    return pedidos


def test_entregar_durante_um_micro_interrompe_o_micro(comp):
    pedidos = _espiar_falar_solto(comp)
    assert comp.diretora.iniciar(Evento.PISCADELA, comp)
    _entregar(comp)
    assert comp.diretora.ativa == Evento.SKATE and "skate_depois" not in pedidos


def test_entregar_durante_uma_cena_de_item_continua_barrado(comp):
    pedidos = _espiar_falar_solto(comp)
    assert comp.diretora.iniciar(Evento.BOLA, comp)
    _entregar(comp)
    assert comp.diretora.ativa == Evento.BOLA and "skate_depois" in pedidos
