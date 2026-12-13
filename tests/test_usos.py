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


# ------------------------------------------------------------------ atingido
from blip_desktop.rosto import Humor  # noqa: E402
from blip_desktop.usos import atingiu  # noqa: E402


def _jogar(c, nome, dx=4.0, vel=900.0, ident=None):
    """A pessoa joga o item na cabeça dele, de `dx` lados (sentido do item para ele), a `vel`
    px/s (× k); solta a 2 lados dele. Devolve o id."""
    x, y, w, h = c.cabeca()
    alvo_y = y + h / 2
    x0 = c.mundo.x + dx * c.lado
    sentido = -1.0 if dx > 0 else 1.0
    if ident is None:
        ident = c.pegar_do_menu(nome, x0, alvo_y)
    else:
        o = c.solto(ident)
        c.apertar_solto(ident, o.x, o.y)
        c.mover_solto(ident, o.x, o.y - 40)
        c.mover_solto(ident, x0, alvo_y)
        for _ in range(10):
            c.mover_solto(ident, x0, alvo_y)
            c.tick(DT, None)
    px = x0
    while abs(px - c.mundo.x) > 2 * c.lado:
        px += sentido * vel * c.k * DT
        c.mover_solto(ident, px, alvo_y)
        c.tick(DT, None)
    c.soltar_solto(ident, px, alvo_y)
    return ident


def _reacoes(c, s, humor):
    """Roda `s` s; devolve quantas vezes a reação `humor` começou."""
    n, antes = 0, c._reacao_humor
    for _ in range(round(s / DT)):
        c.tick(DT, None)
        if c._reacao_humor == humor and antes != humor:
            n += 1
        antes = c._reacao_humor
    return n


def test_atingiu_so_rapido_e_dentro_da_cabeca():
    caixa, lado, k = (100.0, 900.0, 54.0, 50.0), 64.0, 1.0
    assert atingiu("bola", 127, 925, -900, 0, False, caixa, lado, k)
    assert not atingiu("bola", 127, 925, -200, 0, False, caixa, lado, k)       # devagar
    assert not atingiu("bola", 300, 925, -900, 0, False, caixa, lado, k)       # longe
    assert not atingiu("balao", 127, 925, -900, 0, False, caixa, lado, k)      # não reage a esse
    assert atingiu("aviao", 200, 925, -260, 0, True, caixa, lado, k)           # vindo: abaixa antes
    assert not atingiu("aviao", 200, 925, 260, 0, True, caixa, lado, k)        # indo embora
    assert not atingiu("aviao", 200, 925, -260, 0, False, caixa, lado, k)      # pousado


def test_bola_jogada_nele_uma_reacao_e_volta(falas):
    c = ator(falas)
    ident = _jogar(c, "bola")
    assert _reacoes(c, 0.6, Humor.ERRO) == 1
    b = c.solto(ident)
    assert b.vx > 0                                   # voltou para o lado de onde veio
    rodar(c, 2.0)
    b.x, b.y = c.mundo.x + 2 * c.lado, c.cabeca()[1] + c.cabeca()[3] / 2   # voltando da parede
    b.chutar(-900 * c.k, 0.0)
    assert _reacoes(c, 1.0, Humor.ERRO) == 0
    rodar(c, 3.0)
    _jogar(c, "bola", ident=ident)                    # a pessoa joga de novo
    assert _reacoes(c, 0.6, Humor.ERRO) == 1


def test_bola_devagar_nao_e_bolada(falas):
    c = ator(falas)
    _jogar(c, "bola", vel=250.0)
    assert _reacoes(c, 2.0, Humor.ERRO) == 0


def test_dormindo_nao_reage_a_bolada(falas):
    c = ator(falas)
    c._sono = "dormindo"
    ident = _jogar(c, "bola")
    assert _reacoes(c, 1.0, Humor.ERRO) == 0
    assert c.solto(ident).vx > 0                      # a bola não atravessa: volta igual


def test_livro_jogado_nele_uma_fala_no_maximo(falas):
    for semente in range(1, 7):
        c = ator(falas, seed=semente)
        ditos = []
        dizer = c.dizer
        c.dizer = lambda g, **v: ditos.append(g) or dizer(g, **v)
        ident = _jogar(c, "livro")
        n = _reacoes(c, 3.0, Humor.SURPRESO)
        assert n == 1, semente
        ditos = [g for g in ditos if g != "inv_livro"]          # a de tirar do inventário
        assert "livro_bateu" not in ditos and len(ditos) <= 1, (semente, ditos)
        assert ditos in ([], ["atingido_livro"]), ditos
        assert c.solto(ident).vx >= 0 or c.solto(ident).em_repouso


def test_aviao_vindo_ele_abaixa_sem_falar(falas):
    c = ator(falas)
    ditos = []
    dizer = c.dizer
    _jogar(c, "aviao", vel=300.0)
    c.dizer = lambda g, **v: ditos.append(g) or dizer(g, **v)
    abaixou = False
    for _ in range(round(2.0 / DT)):
        c.tick(DT, None)
        abaixou |= c.animador.abaixado
    assert abaixou and not [g for g in ditos if g.startswith("atingido")]


def test_livro_bateu_do_mesmo_impacto_nao_fala_e_o_seguinte_fala(falas):
    c = ator(falas)
    ident = _jogar(c, "livro")
    assert _reacoes(c, 0.6, Humor.SURPRESO) == 1
    ditos = []
    dizer = c.dizer
    c.dizer = lambda g, **v: ditos.append(g) or dizer(g, **v)
    livro = c.solto(ident)
    c.locutor.calar()
    c._fala_solto_em = -1e9
    livro.avisar("fala", "livro_bateu", 1.0)             # caiu no chão logo depois de bater nele
    rodar(c, 0.2)
    assert "livro_bateu" not in ditos
    rodar(c, 3.0)
    c.locutor.calar()
    c._fala_solto_em = -1e9
    livro.avisar("fala", "livro_bateu", 1.0)             # outra queda, bem depois
    rodar(c, 0.2)
    assert "livro_bateu" in ditos
