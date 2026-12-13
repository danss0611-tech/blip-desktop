import math

from blip_desktop import movimento
from blip_desktop.movimento import FOCO_S, HORA_S, ORCAMENTO_HORA, Orcamento, em_foco


def test_fica_sempre_pode():
    o = Orcamento()
    for i in range(100):
        assert o.pode("fica", float(i), "calmo", economia=True)
        o.gastar("fica", float(i))
    assert o.pode("fica", 100.0, "calmo", economia=True)


def test_cruza_no_normal_tres_por_hora():
    o = Orcamento()
    for t in (0.0, 100.0, 200.0):
        assert o.pode("cruza", t, "normal")
        o.gastar("cruza", t)
    assert not o.pode("cruza", 300.0, "normal")
    assert not o.pode("cruza", HORA_S - 1.0, "normal")
    assert o.pode("cruza", HORA_S, "normal")           # o 1º saiu da janela de 1 h
    assert o.restante("cruza", HORA_S, "normal") == 1


def test_teto_cresce_com_a_agitacao():
    for mov in ("anda", "cruza"):
        t = ORCAMENTO_HORA[mov]
        assert t["calmo"] < t["normal"] < t["agitado"]
        assert [Orcamento().restante(mov, 0.0, a) for a in ("calmo", "normal", "agitado")] == \
            [t["calmo"], t["normal"], t["agitado"]]


def test_economia_corta_pela_metade():
    o = Orcamento()
    assert o.teto("anda", "normal", economia=True) == ORCAMENTO_HORA["anda"]["normal"] // 2
    assert o.teto("cruza", "agitado", economia=True) == ORCAMENTO_HORA["cruza"]["agitado"] // 2
    assert o.teto("anda", "calmo", economia=True) >= 1         # anda: no mínimo 1
    assert o.teto("cruza", "calmo", economia=True) == 0        # cruza: pode zerar
    assert not o.pode("cruza", 0.0, "calmo", economia=True)
    n = 0
    while o.pode("anda", float(n), "normal", economia=True):
        o.gastar("anda", float(n))
        n += 1
    assert n == ORCAMENTO_HORA["anda"]["normal"] // 2


def test_em_foco():
    assert FOCO_S == 10.0
    assert em_foco(0.0)
    assert em_foco(9.9)
    assert not em_foco(10.0)
    assert not em_foco(math.inf)       # sem leitura do Windows: quem manda é o mouse


def test_logica_pura():
    import inspect
    assert "PySide6" not in inspect.getsource(movimento)
