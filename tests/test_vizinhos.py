import random

from blip_desktop import vizinhos as V


class Sempre(random.Random):
    """Toda chance acontece (random() = 0) e a escolha é a primeira."""

    def random(self):
        return 0.0

    def choice(self, seq):
        return seq[0]


def test_quem_chegou_um_e_varios_com_folga():
    v = V.Vizinhos(Sempre())
    assert v.ver(0.0, [("a" * 8, "Ana")], 1, set()) == [("fala", "rede_chegou", {"nome": "Ana"})]
    assert v.ver(1.0, [("a" * 8, "Ana")], 1, set()) == []                 # já viu
    av = v.ver(2.0, [("a" * 8, "Ana"), ("b" * 8, "Bia"), ("c" * 8, "")], 1, set())
    assert av == []                                                        # dentro da folga
    v2 = V.Vizinhos(Sempre())
    av = v2.ver(0.0, [("b" * 8, "Bia"), ("c" * 8, "")], 1, set())
    assert av == [("fala", "rede_chegaram", {"quantos": 2, "nomes": "Bia, Blip"})]


def test_outro_dancando_rende_fala_e_danca_junto():
    v = V.Vizinhos(Sempre())
    v.ver(0.0, [("a" * 8, "Ana", "")], 1, set())
    av = v.ver(10.0, [("a" * 8, "Ana", "dancando")], 1, set())
    assert av == [("fala", "rede_dancando", {"nome": "Ana"}), ("dancar",)]


def test_chapeu_igual_pista_uma_vez_por_dia():
    v = V.Vizinhos(Sempre())
    v.ver(0.0, [("a" * 8, "Ana", "", "")], 1, set())
    assert v.ver(10.0, [("a" * 8, "Ana", "", "touca")], 1, {"touca"}) == \
        [("fala", "rede_chapeu_igual", {"nome": "Ana"})]
    v = V.Vizinhos(Sempre())
    v.ver(0.0, [("a" * 8, "Ana", "", "")], 1, set())
    assert v.ver(10.0, [("a" * 8, "Ana", "", "coroa")], 1, set()) == [("fala", "pista_coroa", {"nome": "Ana"})]
    v.ver(500.0, [("a" * 8, "Ana", "", "")], 1, set())
    assert v.ver(1000.0, [("a" * 8, "Ana", "", "coroa")], 1, set()) == []  # pista desse chapéu já saiu hoje
