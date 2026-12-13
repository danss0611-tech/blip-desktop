import random
from datetime import datetime

from blip_desktop.aderecos import FABRICAS
from blip_desktop.memoria import Memoria
from blip_desktop.progressao import ORDEM, Progressao
from blip_desktop.segredos import COROA_CHANCE, checar

DIA = 740000


def _novo_usuario():
    """Quem instala agora: a progressão decide antes do primeiro `abrir_dia` da memória."""
    m = Memoria()
    p = Progressao(m)
    p.abrir(DIA)
    m.abrir_dia(DIA)
    return m, p


def _passar_dia(m, p, d):
    p.abrir(DIA + d)
    m.abrir_dia(DIA + d)


def test_sem_calendario_tudo_liberado():
    p = Progressao(Memoria())
    assert p.liberados() == set(FABRICAS)
    assert p.pendente() is None


def test_ordem_cobre_todos_os_itens():
    nomes = [n for _, grupo in ORDEM for n in grupo]
    assert sorted(nomes) == sorted(FABRICAS) and len(nomes) == len(set(nomes))


def test_dia_um_so_com_os_tres_primeiros():
    m, p = _novo_usuario()
    assert m.valor("dias") == 1
    assert p.liberados() == {"bola", "livro", "aviao"}
    assert p.pendente() is None


def test_dia_dois_o_balao_fica_pendente_ate_entregar():
    m, p = _novo_usuario()
    _passar_dia(m, p, 1)
    assert p.pendente() == ("balao",)
    assert "balao" not in p.liberados()
    p.entregar(("balao",))
    assert "balao" in p.liberados() and p.pendente() is None


def test_o_dia_quatro_libera_o_skate():
    m, p = _novo_usuario()
    for d in range(1, 4):
        _passar_dia(m, p, d)
        g = p.pendente()
        if g:
            p.entregar(g)
    assert m.valor("dias") == 4
    assert "skate" in p.liberados() and "pipa" not in p.liberados()


def test_dias_de_uso_e_nao_de_calendario():
    m, p = _novo_usuario()
    _passar_dia(m, p, 30)                                     # um mês depois: 2 dias de uso
    assert p.pendente() == ("balao",)


def test_um_grupo_por_vez_mesmo_atrasado():
    m, p = _novo_usuario()
    for d in range(1, 6):
        _passar_dia(m, p, d)                                  # 6 dias sem abrir caixa nenhuma
    assert p.pendente() == ("balao",)
    p.entregar(("balao",))
    assert p.pendente() == ("skate",)


def test_o_correio_chega_junto_no_dia_dez():
    m, p = _novo_usuario()
    for d in range(1, 10):
        _passar_dia(m, p, d)
        while (g := p.pendente()) is not None and g != tuple(ORDEM[-1][1]):
            p.entregar(g)
    assert p.pendente() == ("papel", "carta", "caixa", "rabisco", "embrulho")


def test_migracao_libera_tudo_e_nao_roda_de_novo():
    m = Memoria({"dias": 3, "ultimo_dia": DIA - 1})
    p = Progressao(m)
    p.abrir(DIA)
    assert p.liberados() == set(FABRICAS)
    m2 = Memoria(m.para_salvar())
    assert m2.valor("progressao_migrada") == 1
    Progressao(m2).abrir(DIA + 1)
    assert Progressao(m2).liberados() == set(FABRICAS)


def test_quem_instala_agora_nao_conta_como_quem_ja_usava():
    m = Memoria()
    m.abrir_dia(DIA)                                          # (ordem errada não pode liberar tudo)
    m2 = Memoria()
    p = Progressao(m2)
    p.abrir(DIA)
    assert p.liberados() == {"bola", "livro", "aviao"}


def test_salvar_e_carregar_lembra_o_que_chegou():
    m, p = _novo_usuario()
    _passar_dia(m, p, 1)
    p.entregar(("balao",))
    p2 = Progressao(Memoria(m.para_salvar()))
    assert p2.liberados() == {"bola", "livro", "aviao", "balao"}


def test_coroa_a_um_em_sessenta():
    assert COROA_CHANCE == 1 / 60
    rng = random.Random(5)
    ganhou = 0
    for d in range(6000):
        m = Memoria()
        ganhou += bool(checar(m, datetime.fromordinal(DIA + d), None,
                              {"gorro_natal", "cone_ano_novo", "bone_cutuque", "touca"},
                              rng.random))
    assert 60 < ganhou < 150


def test_quem_atualiza_no_meio_do_dia_ainda_ganha_tudo():
    m = Memoria({"dias": 12, "ultimo_dia": DIA})              # já tinha aberto hoje
    p = Progressao(m)
    p.abrir(DIA)
    assert p.liberados() == set(FABRICAS)
