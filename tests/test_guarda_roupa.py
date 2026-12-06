import random

from blip_desktop import chapeus as _chapeus
from blip_desktop.colecao import Colecao
from blip_desktop.guarda_roupa import GuardaRoupa

IDS = [c.id for c in _chapeus.CHAPEUS]
A, B, C = IDS[0], IDS[1], IDS[2]


def gr(semente=1):
    return GuardaRoupa(random.Random(semente))


def nunca(_id):
    return False


def test_revelados_tira_os_pendentes():
    col = Colecao([A, B], pendentes=[B])
    assert GuardaRoupa.revelados(col) == {A}


def test_pode_trocar_precisa_de_chapeu_na_cabeca_e_dois_revelados():
    col = Colecao([A, B])
    assert GuardaRoupa.pode_trocar("cabeca", col)
    assert not GuardaRoupa.pode_trocar("fora", col)
    assert not GuardaRoupa.pode_trocar("cabeca", Colecao([A, B], pendentes=[B]))


def test_escolher_novo_pula_desconhecido_e_limpa_a_fila():
    col = Colecao([A, B, C], pendentes=["zz_desconhecido", A, B, C])
    g = gr()
    dia = 700
    # A já está na cabeça: conta como feito; B saiu do inventário: sai da fila sem cena
    alvo = g.escolher_novo(col, na_cabeca=lambda i: i == A, fora_da_cabeca=lambda i: i == B, dia=dia)
    assert alvo == C and g.novo == C
    assert col.pendentes == ["zz_desconhecido", C]
    assert col.cabeca == A and col.cabeca_dia == dia and col.mudou
    assert g.pegar_novo() == C and g.pegar_novo() is None


def test_escolher_novo_sem_candidato():
    g = gr()
    assert g.escolher_novo(Colecao([A]), nunca, nunca, 1) is None and g.novo is None


def test_troca_do_dia_fala_de_data_ou_troca_comum():
    g = gr()
    col = Colecao([A, B], dono=A, cabeca=B, cabeca_dia=1)
    assert g.troca_do_dia(col, 2, None, nunca) == (A, "chapeu_troca", False)
    assert g.troca_do_dia(col, 2, B, nunca) is None              # o da data já está na cabeça
    col = Colecao([A, B], dono="", cabeca=A, cabeca_dia=1)
    assert g.troca_do_dia(col, 2, B, nunca) == (B, f"chapeu_data_{B}", False)
    assert g.troca_do_dia(col, 2, B, lambda i: i == B) is None   # o da data está fora


def test_troca_do_dia_para_ficar_sem():
    col = Colecao([A], dono="", cabeca=A, cabeca_dia=1)
    assert gr().troca_do_dia(col, 2, None, nunca) == ("", "", False)


def test_pegar_troca_entrega_a_do_dia_uma_vez():
    g = gr()
    g.troca = (A, "chapeu_troca", False)
    assert g.pegar_troca("cabeca", B, {A, B}, set()) == (A, "chapeu_troca", False)
    assert g.troca is None


def test_pegar_troca_sorteia_outro_ganho_fora_o_da_cabeca_e_os_da_tela():
    g = gr()
    fora = {_chapeus.menu_de(C)}
    for _ in range(10):
        assert g.pegar_troca("cabeca", A, {A, B, C}, fora) == (B, "chapeu_troca", True)
    assert g.pegar_troca("fora", A, {A, B, C}, set()) is None
    assert g.pegar_troca("cabeca", A, {A}, set()) is None


def test_sorteio_igual_ao_rng_do_comportamento():
    a, b = gr(5), random.Random(5)
    cands = [i for i in IDS if i != A]
    assert a.pegar_troca("cabeca", A, set(IDS), set())[0] == b.choice(cands)
