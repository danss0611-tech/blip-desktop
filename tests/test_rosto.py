import pytest

from blip_desktop.rosto import (
    OLHO_DX, TROCA_S, Efeito, Forma, Humor, TrocaHumor, efeito_aplicar, olho_virado,
    palp_cobre, ritmo_olhar, rosto_do_humor, sortear_olhar,
)

aprox = pytest.approx


def test_todos_os_humores_tem_rosto():
    assert len(Humor) == 27
    for h in Humor:
        r = rosto_do_humor(h)
        assert len(r.olhos) == 2


def test_rosto_numeros_do_aparelho():
    r = rosto_do_humor(Humor.FELIZ)
    assert r.olhos[0].forma == Forma.ARCO and r.olhos[1].forma == Forma.ARCO
    assert (r.sx, r.sy, r.queda_e, r.queda_d) == aprox((1.03, 0.97, -0.5, -0.5))

    r = rosto_do_humor(Humor.DORMINDO)
    o = r.olhos[0]
    assert o.forma == Forma.CURVA and (o.h, o.dy) == aprox((2.4, 0.6))
    assert (r.virar, r.queda_e, r.queda_d) == aprox((0.15, 1, 1))

    r = rosto_do_humor(Humor.CONFUSO)
    o = r.olhos[0]
    assert (o.w, o.h, o.dy) == aprox((2.0, 2.4, 0.6))
    assert (r.virar, r.queda_e, r.queda_d) == aprox((-0.2, -0.3, 0.6))

    r = rosto_do_humor(Humor.ORGULHOSO)              # redesenhado (V2): olhos fechados, contente
    o = r.olhos[1]
    assert o.forma == Forma.CONTENTE and o.dy == aprox(-0.9)
    assert (r.virar, r.sy) == aprox((0.2, 1.05))


def test_brilho_desenha_igual_ao_encantado():
    assert rosto_do_humor(Humor.BRILHO) == rosto_do_humor(Humor.ENCANTADO)
    assert rosto_do_humor(Humor.ENCANTADO).olhos[0].brilho == 2


def test_surpreso_tem_olhos_redondos():
    o = rosto_do_humor(Humor.SURPRESO).olhos[0]
    assert o.forma == Forma.REDONDO and o.w == o.h


def test_rosto_do_humor_devolve_copia():
    r = rosto_do_humor(Humor.NORMAL)
    r.olhos[0].w = 99
    r.virar = 5
    r2 = rosto_do_humor(Humor.NORMAL)
    assert r2.olhos[0].w == 3 and r2.virar == 0


def test_palp_cobre():
    assert palp_cobre(0.3, 1, True) == aprox(0.6)
    assert palp_cobre(0.3, 1, False) == aprox(0.0)
    assert palp_cobre(1.0, 1, True) == 1.0


def test_olho_virado():
    assert olho_virado(1, 1)[1] == aprox(0.7)
    assert olho_virado(-1, 1)[1] == aprox(1.15)
    assert olho_virado(1, 0) == aprox((OLHO_DX, 1))
    assert olho_virado(-1, 0) == aprox((-OLHO_DX, 1))


def test_efeito_susto_antecipa_e_salta():
    r = rosto_do_humor(Humor.NORMAL)
    efeito_aplicar(Efeito.SUSTO, 0.1, 0.75, r)
    assert r.sy < 1
    r = rosto_do_humor(Humor.NORMAL)
    efeito_aplicar(Efeito.SUSTO, 0.4, 0.75, r)
    assert r.pop == 1 and r.queda_e == -1 and r.queda_d == -1


def test_efeito_bocejo_manda_olhar_pra_cima():
    r = rosto_do_humor(Humor.NORMAL)
    olhar = efeito_aplicar(Efeito.BOCEJO, 0.8, 1.6, r)
    assert olhar is not None and olhar[0] == 0 and olhar[1] < 0
    assert efeito_aplicar(Efeito.MENEIO, 0.3, 1.4, rosto_do_humor(Humor.NORMAL)) is None


def test_troca_so_troca_no_meio():
    t = TrocaHumor(Humor.NORMAL)
    t.pedir(Humor.FELIZ, 0.0)
    f = t.tick(0.05)
    assert t.atual == Humor.NORMAL and f < 1
    t.tick(0.08)
    assert t.atual == Humor.FELIZ
    assert t.tick(0.2) == 1 and not t.trocando
    assert TROCA_S == aprox(0.14)


def test_troca_pedir_de_volta_durante_abertura_nao_pisca_de_novo():
    t = TrocaHumor(Humor.NORMAL)
    t.pedir(Humor.FELIZ, 0.0)
    t.tick(0.1)                      # já abrindo com FELIZ
    t.pedir(Humor.NORMAL, 0.1)       # pede outro: pisca de novo
    assert t.trocando
    t2 = TrocaHumor(Humor.NORMAL)
    t2.pedir(Humor.FELIZ, 0.0)
    t2.pedir(Humor.NORMAL, 0.1)      # voltou para o que ainda está na tela: sem piscar
    assert not t2.trocando and t2.atual == Humor.NORMAL
    t3 = TrocaHumor(Humor.NORMAL)
    t3.pedir(Humor.FELIZ, 0.0)
    t3.pedir(Humor.SURPRESO, 0.03)   # ainda fechando: só troca o pedido
    assert t3.trocando and t3.alvo() == Humor.SURPRESO


def test_sortear_olhar_centro():
    r = ritmo_olhar(Humor.NORMAL)
    assert sortear_olhar(r, 0.5, 0.5, 0.0) == (0, r.base_y)
    x, y = sortear_olhar(r, 1.0, 1.0, 0.99)
    assert -1 <= x <= 1 and -1 <= y <= 1


def test_carregando_rodinha():
    import math
    from blip_desktop.rosto import PODE_PISCAR, humor_vivo
    r = rosto_do_humor(Humor.CARREGANDO)
    assert [o.forma for o in r.olhos] == [Forma.CARREGANDO, Forma.NENHUM]   # uma rodinha só
    humor_vivo(Humor.CARREGANDO, 0.25, r)
    assert r.olhos[0].giro == aprox(0.25 * 2 * math.pi * 1.2)
    assert Humor.CARREGANDO not in PODE_PISCAR


def test_cara_carregando():
    from blip_desktop.reacoes import reacao
    assert reacao("carregando").humor == Humor.CARREGANDO
