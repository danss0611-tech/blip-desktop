from blip_desktop import rabisco as r


def test_conferir():
    assert r.conferir(r.VAZIO) == r.VAZIO
    bom = "5" + r.VAZIO[1:]
    assert r.conferir(bom) == bom
    for ruim in (None, 3, "0" * 1535, "0" * 1537, "6" + r.VAZIO[1:], "a" + r.VAZIO[1:], ["0"] * 1536):
        assert r.conferir(ruim) == r.VAZIO


def test_riscar_liga_pontos_distantes():
    p = r.riscar(r.VAZIO, (0, 0), (47, 0), 2)
    assert all(r.valor(p, x, 0) == 2 for x in range(48))
    d = r.riscar(r.VAZIO, (0, 0), (10, 31), 1)            # diagonal íngreme: uma por linha, sem buraco
    assert all(any(r.valor(d, x, y) == 1 for x in range(48)) for y in range(32))


def test_riscar_fora_da_grade_nao_quebra():
    p = r.riscar(r.VAZIO, (-10, -5), (60, 40), 3)
    assert len(p) == 1536 and set(p) <= set("012345")
    assert r.valor(p, -1, 0) == 0 and r.valor(p, 48, 0) == 0
    assert not r.vazio(p)


def test_borracha_e_cor_invalida():
    p = r.riscar(r.VAZIO, (5, 5), (5, 5), 4)
    assert r.riscar(p, (5, 5), (5, 5), 0) == r.VAZIO
    assert r.riscar(p, (1, 1), (2, 2), 9) == p
    assert r.vazio(r.VAZIO) and not r.vazio(p)
