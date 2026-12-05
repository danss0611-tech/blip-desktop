from datetime import date
from blip_desktop.datas import chapeu_do_dia, datas_de


def test_natal_tres_dias():
    for dia in (24, 25, 26):
        assert chapeu_do_dia(date(2026, 12, dia)) == "gorro_natal"
    assert chapeu_do_dia(date(2026, 12, 23)) is None
    assert chapeu_do_dia(date(2026, 12, 27)) is None


def test_ano_novo_cruza_o_ano():
    assert chapeu_do_dia(date(2026, 12, 31)) == "cone_ano_novo"
    assert chapeu_do_dia(date(2027, 1, 1)) == "cone_ano_novo"
    assert chapeu_do_dia(date(2027, 1, 2)) is None


def test_dia_comum_sem_data():
    assert datas_de(date(2026, 7, 14)) == []
