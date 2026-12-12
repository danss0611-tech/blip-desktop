"""Usar o item da pessoa: a bola entregue, a achada perto e a do bolso."""
import os
import random

import pytest

from blip_desktop.aderecos import Bola
from blip_desktop.comportamento import Comportamento
from blip_desktop.diretor import Evento
from blip_desktop.falas import Banco, carregar_falas
from blip_desktop.usos import ENTREGA, Usos

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
AREA = (0, 0, 1920, 1040)
DT = 1 / 60


@pytest.fixture(scope="module")
def falas():
    return carregar_falas(os.path.join(RAIZ, "falas_desktop.md"))


def ator(falas, seed=1):
    c = Comportamento(AREA, 64, Banco(falas, random.Random(seed)), random.Random(seed))
    c.diretor.tick = lambda agora, ctx: None          # só o que o teste faz
    rodar(c, 12.0)
    c.locutor.calar()
    return c


def rodar(c, s=1.0):
    for _ in range(round(s / DT)):
        c.tick(DT, None)


def _largar(c, nome, dx):
    """Larga o item do inventário a `dx` lados dele, longe das mãos (cai e assenta)."""
    x = c.mundo.x + dx * c.lado
    ident = c.pegar_do_menu(nome, x, 900)
    c.mover_solto(ident, x, 900)
    c.soltar_solto(ident, x, 900)
    rodar(c, 4.0)
    c.locutor.calar()
    return ident


def _entregar(c, ident):
    """Pega o item do chão com o mouse e solta devagar encostado nele."""
    o = c.solto(ident)
    c.apertar_solto(ident, o.x, o.y)
    chao = c.area[1] + c.area[3]
    alvo = (c.mundo.x + 0.3 * c.lado, chao - c.lado)
    passos = 40
    for i in range(1, passos + 1):
        f = i / passos
        c.mover_solto(ident, o.x + (alvo[0] - o.x) * f if i < passos else alvo[0],
                      o.y + (alvo[1] - o.y) * f if i < passos else alvo[1])
        c.tick(DT, None)
    for _ in range(20):                                # para a mão: velocidade de entrega
        c.mover_solto(ident, *alvo)
        c.tick(DT, None)
    c.soltar_solto(ident, *alvo)


def _ate_acabar(c, limite=30.0):
    """Roda até a cena acabar; devolve (duração, bolas vistas na tela)."""
    t0, bolas = c.agora, []
    while c.diretora.ativa is not None and c.agora - t0 < limite:
        c.tick(DT, None)
        for s in c._soltos.values():
            if isinstance(s.obj, Bola) and all(s.obj is not b for b in bolas):
                bolas.append(s.obj)
        if c._mao is not None and c._mao.obj is not None and all(c._mao.obj is not b for b in bolas):
            bolas.append(c._mao.obj)
    return c.agora - t0, bolas


def _onde_esta(c, obj):
    return [s for s in c._soltos.values() if s.obj is obj]


# ------------------------------------------------------------------ o pedido
def test_o_pedido_e_lido_uma_vez():
    u = Usos()
    u.entregar(7)
    assert u.consumir() == 7 and u.consumir() is None
    u.entregar(3)
    u.esquecer()
    assert u.consumir() is None
    assert ENTREGA["bola"] == Evento.BOLA


# ------------------------------------------------------------------ entregue
def test_bola_entregue_brinca_com_a_mesma_e_larga_no_chao(falas):
    c = ator(falas)
    ident = _largar(c, "bola", 5)
    bola = c.solto(ident)
    _entregar(c, ident)
    assert c.diretora.ativa == Evento.BOLA
    dur, bolas = _ate_acabar(c)
    assert bolas == [bola]                              # nenhuma bola do bolso
    soltos = _onde_esta(c, bola)
    assert len(soltos) == 1 and soltos[0].do_menu and not soltos[0].sumindo
    assert c._mao is None and "bola" not in c._reservados
    assert "bola" in c.nomes_fora()                     # na tela, não no inventário
    assert 4.0 <= dur <= 15.0, dur


def test_bola_entregue_faz_embaixadinhas(falas):
    c = ator(falas, seed=2)
    ident = _largar(c, "bola", 5)
    _entregar(c, ident)
    toques, sobe = 0, False
    while c.diretora.ativa is not None:
        c.tick(DT, None)
        q = c.animador._toque
        if q is not None and not sobe:
            toques += 1
        sobe = q is not None
    assert 3 <= toques <= 8, toques


def test_entrega_rapida_e_arremesso_nao_e_entrega(falas):
    c = ator(falas)
    x = c.mundo.x + 4 * c.lado
    ident = c.pegar_do_menu("bola", x, 500)
    for i in range(6):
        c.mover_solto(ident, x - i * 40, 500 + i * 80)
        c.tick(DT, None)
    c.soltar_solto(ident, c.mundo.x, c.area[3] - c.lado)
    assert c.diretora.ativa != Evento.BOLA


def test_clique_no_meio_a_bola_da_pessoa_fica_na_tela(falas):
    c = ator(falas)
    ident = _largar(c, "bola", 5)
    bola = c.solto(ident)
    _entregar(c, ident)
    for marco in (0.3, 2.0):                            # na mão e nas embaixadinhas
        d = ator(falas)
        i = _largar(d, "bola", 5)
        b = d.solto(i)
        _entregar(d, i)
        rodar(d, marco)
        x, y, w, h = d.cabeca()
        d.apertar(x + w / 2, y + h / 2)
        d.tick(DT, None)
        d.soltar_botao(x + w / 2, y + h / 2)
        rodar(d, 3.0)
        assert d.diretora.ativa != Evento.BOLA
        soltos = _onde_esta(d, b)
        assert len(soltos) == 1 and soltos[0].do_menu and not soltos[0].sumindo, marco
        assert "bola" not in d._reservados
    _ate_acabar(c)
    assert _onde_esta(c, bola)


# ------------------------------------------------------------------ achada perto
def test_bola_do_sorteio_vai_ate_a_bola_perto(falas):
    c = ator(falas)
    ident = _largar(c, "bola", 4)
    bola = c.solto(ident)
    assert c.encenar(Evento.BOLA)
    dur, bolas = _ate_acabar(c)
    assert bolas == [bola]
    soltos = _onde_esta(c, bola)
    assert len(soltos) == 1 and soltos[0].do_menu and not soltos[0].sumindo
    assert 4.0 <= dur <= 15.0, dur


def test_bola_longe_e_a_do_bolso(falas):
    c = ator(falas)
    ident = _largar(c, "bola", 10)
    bola = c.solto(ident)
    onde = (bola.x, bola.y)
    assert c.encenar(Evento.BOLA)
    dur, bolas = _ate_acabar(c)
    assert len(bolas) == 2 and bolas[0] is bola        # a da pessoa e uma do bolso
    assert c.solto(ident) is bola and (bola.x, bola.y) == onde
    assert 4.0 <= dur <= 15.0, dur


def test_sem_bola_na_tela_e_a_do_bolso_como_antes(falas):
    c = ator(falas)
    assert c.encenar(Evento.BOLA)
    dur, bolas = _ate_acabar(c)
    assert len(bolas) == 1 and not _onde_esta(c, bolas[0])     # guardou a dele
    assert 4.0 <= dur <= 15.0, dur


def test_bola_largada_perto_espera_a_digitacao_e_ele_usa_ela_na_pausa(falas):
    """Ponta a ponta: a bola perto fica no chão enquanto a pessoa digita (a Task 3 não guarda o
    que está perto) e, na pausa, a BOLA do sorteio usa a bola dela."""
    c = ator(falas, seed=5)
    ident = _largar(c, "bola", 2)
    bola = c.solto(ident)
    for _ in range(round(60 / DT)):
        c.definir_ocioso(2.0)
        c.tick(DT, None)
    assert c.solto(ident) is bola and c.diretora.ativa is None
    pedido = [Evento.BOLA]
    c.diretor.tick = lambda agora, ctx: pedido.pop() if pedido and Evento.BOLA in ctx.permitidos else None
    for _ in range(round(2 / DT)):
        c.definir_ocioso(20.0)
        c.tick(DT, None)
        if c.diretora.ativa is not None:
            break
    assert c.diretora.ativa == Evento.BOLA
    _, bolas = _ate_acabar(c)
    assert bolas == [bola] and _onde_esta(c, bola)


def test_a_fala_das_embaixadinhas_diz_quantos_toques_ele_deu(falas):
    c = ator(falas, seed=2)
    ditos = []
    dizer = c.dizer
    c.dizer = lambda g, **v: ditos.append((g, v)) or dizer(g, **v)
    ident = _largar(c, "bola", 5)
    _entregar(c, ident)
    toques, sobe = 0, False
    while c.diretora.ativa is not None:
        c.tick(DT, None)
        q = c.animador._toque
        toques += q is not None and not sobe
        sobe = q is not None
    falou = [v for g, v in ditos if g == "bola_embaixadinha"]
    assert falou == [{"quantos": toques}]
    assert not any(g in ("bola", "bola_chao") for g, _ in ditos)       # uma fala só


# ------------------------------------------------------------------ livro
def _ate_acabar_livro(c, livro, limite=40.0):
    """Roda até a cena acabar; devolve (duração, se o livro da pessoa esteve na mão, falas)."""
    ditos = []
    dizer = c.dizer
    c.dizer = lambda g, **v: ditos.append(g) or dizer(g, **v)
    t0, na_mao = c.agora, False
    while c.diretora.ativa is not None and c.agora - t0 < limite:
        c.tick(DT, None)
        na_mao |= c._mao is not None and c._mao.obj is livro
    rodar(c, 3.0)                                    # assenta no chão
    return c.agora - t0, na_mao, ditos


@pytest.mark.parametrize("aberto", [False, True])
def test_livro_entregue_le_o_mesmo_e_devolve_como_achou(falas, aberto):
    c = ator(falas)
    ident = _largar(c, "livro", 5)
    livro = c.solto(ident)
    livro.abrir_quieto(aberto)
    rodar(c, 2.0)
    _entregar(c, ident)
    assert c.diretora.ativa == Evento.LIVRO
    _, na_mao, ditos = _ate_acabar_livro(c, livro)
    assert na_mao and livro.aberto is aberto
    soltos = _onde_esta(c, livro)
    assert len(soltos) == 1 and soltos[0].do_menu and not soltos[0].sumindo
    assert "livro" not in c._reservados
    assert not {"livro_abriu", "livro_fechou", "livro_bateu"} & set(ditos), ditos


def test_livro_ao_alcance_ele_le_esse(falas):
    c = ator(falas)
    ident = _largar(c, "livro", 0.8)
    livro = c.solto(ident)
    onde = c.mundo.x
    assert c.encenar(Evento.LIVRO)
    _, na_mao, ditos = _ate_acabar_livro(c, livro)
    assert na_mao and not livro.aberto and _onde_esta(c, livro)
    assert c.mundo.x == onde                         # não andou
    assert "livro_entregue" not in ditos


def test_livro_a_tres_lados_e_o_do_bolso(falas):
    c = ator(falas)
    ident = _largar(c, "livro", 3)
    livro = c.solto(ident)
    pos = (livro.x, livro.y)
    assert c.encenar(Evento.LIVRO)
    _, na_mao, _ = _ate_acabar_livro(c, livro)
    assert not na_mao and c.solto(ident) is livro and (livro.x, livro.y) == pos


def test_livro_cancelado_fica_no_chao_como_estava(falas):
    c = ator(falas)
    ident = _largar(c, "livro", 5)
    livro = c.solto(ident)
    assert not livro.aberto
    _entregar(c, ident)
    rodar(c, 2.0)
    assert c._mao is not None and c._mao.obj is livro
    c.menu_aberto()                                  # cancela
    rodar(c, 3.0)
    assert c.diretora.ativa is None
    soltos = _onde_esta(c, livro)
    assert len(soltos) == 1 and soltos[0].do_menu and not soltos[0].sumindo
    assert "livro" not in c._reservados and not livro.aberto
