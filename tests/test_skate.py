from blip_desktop.skate import SkateDoBlip, lugar_ao_descer, susto

AREA = (0, 0, 1920, 1040)


def test_entregar_guarda_o_skate_ate_montar():
    s = SkateDoBlip()
    s.entregar(7)
    assert s.entregue == 7 and not s.ja_em_cima and not s.para_guardar
    s.montou()
    assert s.entregue is None


def test_pousou_pula_a_caminhada_uma_vez():
    s = SkateDoBlip()
    s.pousou(3)
    assert s.entregue == 3
    assert s.pegar_ja_em_cima() is True and s.pegar_ja_em_cima() is False


def test_nao_comecou_apaga_o_pedido():
    s = SkateDoBlip()
    s.pousou(3)
    s.nao_comecou()
    assert (s.entregue, s.ja_em_cima, s.para_guardar) == (None, False, False)
    s.volta_antes_de_guardar(4)
    s.nao_comecou()
    assert (s.entregue, s.ja_em_cima, s.para_guardar) == (None, False, False)


def test_volta_antes_de_guardar_so_guarda_se_terminou():
    s = SkateDoBlip()
    s.volta_antes_de_guardar(5)
    assert s.desceu(terminou=False) is False and not s.para_guardar
    s.volta_antes_de_guardar(5)
    assert s.desceu(terminou=True) is True
    assert s.desceu(terminou=True) is False                # sem pedido, não guarda


def test_fim_de_cena_zera_as_marcas_mas_nao_o_entregue():
    s = SkateDoBlip()
    s.pousou(2)
    s.para_guardar = True
    s.fim_de_cena()
    assert s.entregue == 2 and not s.ja_em_cima and not s.para_guardar


def test_lugar_ao_descer_ao_lado_e_dentro_da_tela():
    assert lugar_ao_descer(500, 64, AREA, 40) == 500 + 0.8 * 64
    assert lugar_ao_descer(1900, 64, AREA, 40) == 1900 - 0.8 * 64      # não cabe à direita
    assert lugar_ao_descer(-30, 64, AREA, 40) == 40                    # preso na borda


def test_susto_uma_vez_por_passagem():
    chao = 1040
    assert susto(False, 10, 64, False, 900, 1.0, chao - 10, chao) == (True, True)
    assert susto(True, 10, 64, False, 900, 1.0, chao - 10, chao) == (True, False)
    assert susto(True, 100, 64, False, 900, 1.0, chao - 10, chao) == (False, False)  # longe: zera
    assert susto(False, 10, 64, False, 100, 1.0, chao - 10, chao) == (False, False)  # devagar
    assert susto(False, 10, 64, True, 900, 1.0, chao - 10, chao) == (False, False)   # na mão
    assert susto(False, 10, 64, False, 900, 1.0, chao - 200, chao) == (False, False) # alto
    assert susto(False, 40, 64, False, 900, 1.0, chao - 10, chao) == (False, False)  # de lado
