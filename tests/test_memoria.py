from blip_desktop.memoria import Memoria, SONO_LONGO_S


def test_lixo_descartado():
    m = Memoria({"arremessos": 3, "x": 1, "cutucadas": True, "carinhos": -2, "dias": "4", "marco:dias": 7})
    assert m.para_salvar() == {"arremessos": 3, "marco:dias": 7}


def test_dias_conta_uma_vez_por_dia():
    m = Memoria()
    m.abrir_dia(740000); m.abrir_dia(740000); m.abrir_dia(740001)
    assert m.valor("dias") == 2


def test_sono_longo_em_dias_diferentes():
    m = Memoria()
    m.dormiu(SONO_LONGO_S, 1); m.dormiu(SONO_LONGO_S + 60, 1)    # mesmo dia conta um
    m.dormiu(SONO_LONGO_S - 1, 2)                               # curto não conta
    m.dormiu(2400, 3)
    assert m.valor("dias_sono_longo") == 2
    assert m.valor("sono_seguido_s") == 2400


def test_primeira_vez_hoje():
    m = Memoria()
    assert m.primeira_vez_hoje("dia_sorteio_coroa", 5)
    assert not m.primeira_vez_hoje("dia_sorteio_coroa", 5)
    assert m.primeira_vez_hoje("dia_sorteio_coroa", 6)


def test_marcos():
    m = Memoria()
    m.contar("arremessos", 9)
    assert m.marco_pendente() is None
    m.contar("arremessos", 42)
    assert m.marco_pendente() == ("arremessos", 50)       # pula o 10: comenta só o maior alcançado
    m.marco_comentado("arremessos", 50)
    assert m.marco_pendente() is None
    assert Memoria(m.para_salvar()).marco_pendente() is None   # lembrado depois de reabrir


def test_mudou():
    m = Memoria()
    assert not m.mudou
    m.contar("carinhos")
    assert m.mudou


def test_chaves_do_vinculo_salvam_e_lixo_cai():
    m = Memoria({"afeto": 40, "afeto_hoje": 2, "dia_ultimo_uso": 7, "afeto_carinho": "x"})
    assert m.possui("afeto") and not m.possui("afeto_carinho")
    m.definir("afeto_item", 1)
    m.definir("arremessos", 5)                  # contador não se define por aqui
    m.definir("afeto", -1)                      # inválido: ignorado
    assert m.para_salvar() == {"afeto": 40, "afeto_hoje": 2, "dia_ultimo_uso": 7, "afeto_item": 1}
