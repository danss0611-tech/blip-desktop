"""Os objetos: pegar do chão e largar a mesma instância, o que está perto, o livro quieto."""
import os
import random

import pytest

from blip_desktop.aderecos import Bola, Livro, Papel
from blip_desktop.comportamento import Comportamento
from blip_desktop.diretor import Evento
from blip_desktop.falas import Banco, carregar_falas
from blip_desktop.objetos import Objetos

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
AREA = (0, 0, 1920, 1040)
DT = 1 / 60


@pytest.fixture
def comp():
    falas = carregar_falas(os.path.join(RAIZ, "falas_desktop.md"))
    c = Comportamento(AREA, 64, Banco(falas, random.Random(3)), random.Random(3))
    c.diretor.tick = lambda agora, ctx: None          # só o que o teste faz (sem cenas sorteadas)
    rodar(c, 5.0)
    return c


def rodar(c, s=1.0):
    for _ in range(round(s / DT)):
        c.tick(DT, None)


def _no_chao(c, nome, dx, assentar=True):
    """Larga o item do inventário a `dx` lados dele e espera parar."""
    x = c.mundo.x + dx * c.lado
    ident = c.pegar_do_menu(nome, x, 900)
    c.mover_solto(ident, x, 900)
    c.soltar_solto(ident, x, 900)
    if assentar:
        rodar(c, 4.0)
    return ident


# ------------------------------------------------------------------ pegar e largar
def test_pegar_e_largar_devolvem_o_mesmo_livro_aberto(comp):
    ident = _no_chao(comp, "livro", 2)
    livro = comp.solto(ident)
    livro.abrir_quieto(True)
    est = comp.pegar_do_chao(ident, "ambas")
    assert est is not None and est["aberto"] is True and "solto" not in est
    assert comp.solto(ident) is None                       # saiu da tela
    novo = comp.largar_no_chao()
    assert comp.solto(novo) is livro and livro.aberto
    assert comp._soltos[novo].do_menu


def test_pegar_e_largar_devolvem_o_mesmo_papel_escrito():
    o = Objetos()
    papel = Papel(100, 900, 4.0)
    papel.texto = "lista do mercado"
    ident = o.soltar(papel)
    o.soltos[ident].do_menu = True
    assert o.pegar_do_chao(ident) is not None
    novo = o.largar_no_chao(300, 800)
    assert o.solto(novo) is papel and papel.texto == "lista do mercado"
    assert (papel.x, papel.y) == (300, 800)


def test_com_o_item_na_mao_o_nome_esta_fora(comp):
    ident = _no_chao(comp, "bola", 2)
    comp.pegar_do_chao(ident)
    assert "bola" in comp.nomes_fora()
    assert comp.pegar_do_menu("bola", 500, 500) is None    # não nasce outra
    comp.largar_no_chao()
    assert "bola" in comp.nomes_fora() and "bola" not in comp._reservados


def test_pegar_esvazia_os_avisos_pendentes(comp):
    ident = _no_chao(comp, "bola", 2)
    bola = comp.solto(ident)
    bola.avisar("fala", "bola_quicou", 1.0)
    comp.pegar_do_chao(ident)
    assert bola.avisos() == []


def test_nao_pega_o_que_o_mouse_segura(comp):
    ident = comp.pegar_do_menu("bola", 500, 500)
    assert comp.pegar_do_chao(ident) is None
    assert comp.solto(ident) is not None


def test_largar_sem_item_real_na_mao_nao_faz_nada(comp):
    comp.segurar("cafe")
    assert comp.largar_no_chao() is None


# ------------------------------------------------------------------ perto
def test_perto_acha_o_item_parado_no_chao_dentro_do_alcance(comp):
    ident = _no_chao(comp, "bola", 3)
    assert comp.objetos.perto("bola", comp.mundo.x, 4 * comp.lado) == ident
    assert comp.objetos.perto("bola", comp.mundo.x, 2 * comp.lado) is None     # fora do alcance
    assert comp.objetos.perto("livro", comp.mundo.x, 4 * comp.lado) is None    # outro tipo


def test_perto_ignora_o_que_esta_no_ar_pego_ou_sumindo(comp):
    ident = _no_chao(comp, "bola", 2, assentar=False)
    assert comp.objetos.perto("bola", comp.mundo.x, 5 * comp.lado) is None     # ainda caindo
    rodar(comp, 4.0)
    comp.apertar_solto(ident, comp.solto(ident).x, comp.solto(ident).y)
    comp.mover_solto(ident, comp.solto(ident).x + 40, 500)
    assert comp.objetos.perto("bola", comp.mundo.x, 5 * comp.lado) is None     # pego
    comp.soltar_solto(ident, comp.solto(ident).x, 500)
    rodar(comp, 4.0)
    assert comp.objetos.perto("bola", comp.mundo.x, 5 * comp.lado) == ident
    comp.guardar_solto(ident)
    assert comp.objetos.perto("bola", comp.mundo.x, 5 * comp.lado) is None     # sumindo


# ------------------------------------------------------------------ fim de cena
def test_cena_cancelada_com_o_livro_da_pessoa_na_mao_larga_no_chao(comp):
    ident = _no_chao(comp, "livro", 1)
    livro = comp.solto(ident)
    assert comp.encenar(Evento.LIVRO)
    rodar(comp, 1.0)
    assert comp.pegar_do_chao(ident, "ambas") is not None
    rodar(comp, 0.5)
    comp.menu_aberto()                                     # cancela a cena
    rodar(comp, 3.0)
    assert comp.diretora.ativa is None
    soltos = [s for s in comp._soltos.values() if s.obj is livro]
    assert len(soltos) == 1 and soltos[0].do_menu and not soltos[0].sumindo
    assert "livro" not in comp._reservados and comp._mao is None


def test_fim_de_cena_larga_a_bola_real_e_some_com_a_do_bolso(comp):
    ident = _no_chao(comp, "bola", 1)
    bola = comp.solto(ident)
    comp.pegar_do_chao(ident)
    comp.fim_de_cena("fim")
    assert comp._mao is None and any(s.obj is bola for s in comp._soltos.values())
    comp.segurar("cafe")
    comp.fim_de_cena("fim")
    assert comp._mao is not None and comp._mao.sumindo       # o do bolso some encolhendo


def test_guardar_o_item_real_devolve_ao_inventario(comp):
    ident = _no_chao(comp, "bola", 1)
    comp.pegar_do_chao(ident)
    comp.guardar()
    rodar(comp, 0.5)
    assert comp._mao is None and "bola" not in comp.nomes_fora()


def test_segurar_outro_com_o_item_real_na_mao_larga_ele_antes(comp):
    ident = _no_chao(comp, "bola", 1)
    bola = comp.solto(ident)
    comp.pegar_do_chao(ident)
    comp.segurar("cafe")
    assert any(s.obj is bola for s in comp._soltos.values())
    assert "bola" not in comp._reservados


# ------------------------------------------------------------------ livro quieto
@pytest.mark.parametrize("aberto", [False, True])
def test_abrir_quieto_nao_avisa_nem_pula(aberto):
    livro = Livro(500, 900, 4.0, aberto=aberto)
    livro.vy = 12.0
    livro.abrir_quieto(not aberto)
    assert livro.aberto is (not aberto)
    assert livro.avisos() == [] and livro.vy == 12.0
    livro.abrir_quieto(not aberto)                          # já está assim: nada muda
    assert livro.aberto is (not aberto)


def test_bola_na_mao_desenha_a_bola_da_pessoa(comp):
    ident = _no_chao(comp, "bola", 1)
    bola = comp.solto(ident)
    est = comp.pegar_do_chao(ident)
    assert isinstance(bola, Bola) and est["angulo"] == bola.angulo
    s = comp.tick(DT, None)
    assert s.mao is not None and s.mao[0] == "bola"
