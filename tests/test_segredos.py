from datetime import datetime
from blip_desktop.memoria import Memoria
from blip_desktop.segredos import checar

NUNCA = lambda: 0.999
SEMPRE = lambda: 0.0


def chapeus(lista):
    return [s.premio[1] for s in lista]


def test_natal_da_gorro():
    assert chapeus(checar(Memoria(), datetime(2026, 12, 25, 9), None, set(), NUNCA)) == ["gorro_natal"]
    assert checar(Memoria(), datetime(2026, 12, 25, 9), None, {"gorro_natal"}, NUNCA) == []


def test_cutucada_7():
    assert chapeus(checar(Memoria(), datetime(2026, 7, 1), "cutucada_7", set(), NUNCA)) == ["bone_cutuque"]
    assert checar(Memoria(), datetime(2026, 7, 1), None, set(), NUNCA) == []


def test_touca_em_5_dias():
    m = Memoria()
    for dia in range(1, 5):
        m.dormiu(1800, dia)
    assert checar(m, datetime(2026, 7, 1), None, set(), NUNCA) == []
    m.dormiu(1800, 5)
    assert chapeus(checar(m, datetime(2026, 7, 1), None, set(), NUNCA)) == ["touca"]


def test_coroa_um_sorteio_por_dia():
    m = Memoria()
    assert checar(m, datetime(2026, 7, 1, 9), None, set(), NUNCA) == []
    assert checar(m, datetime(2026, 7, 1, 10), None, set(), SEMPRE) == []    # já sorteou hoje
    assert chapeus(checar(m, datetime(2026, 7, 2, 9), None, set(), SEMPRE)) == ["coroa"]


def test_coroa_ganha_nao_sorteia_mais():
    m = Memoria()
    chamadas = []
    checar(m, datetime(2026, 7, 1), None, {"coroa"}, lambda: chamadas.append(1) or 0.0)
    assert chamadas == []
