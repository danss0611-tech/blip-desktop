from blip_desktop.memoria import Memoria
from blip_desktop.vinculo import (AFETO_INICIAL, MIGRACAO_TETO, PISO, TETO_DIA, Vinculo,
                                  faixa_de)

DIA = 740000


def _novo(dados=None) -> Vinculo:
    return Vinculo(Memoria(dados))


def test_comeca_no_inicial_quem_nunca_usou():
    v = _novo()
    assert v.afeto == AFETO_INICIAL
    assert v.faixa == "reservado"


def test_migracao_pelos_dias():
    assert _novo({"dias": 10}).afeto == 20
    assert _novo({"dias": 30}).afeto == 60
    assert _novo({"dias": 200}).afeto == MIGRACAO_TETO        # limitado a 70
    assert _novo({"dias": 2}).afeto == AFETO_INICIAL          # nunca abaixo do inicial


def test_migracao_so_uma_vez():
    m = Memoria({"dias": 30})
    v = Vinculo(m)
    v.abrir_dia(DIA)
    m.contar("dias", 50)                                       # os dias não migram de novo
    assert Vinculo(m).afeto == 62


def test_teto_diario():
    v = _novo({"dias": 20})                                    # 40
    v.abrir_dia(DIA)                                           # +2
    assert v.ganhar("carinho", DIA)
    assert v.ganhar("item", DIA)                               # +4: o teto
    assert not v.ganhar("carinho", DIA)
    assert v.afeto == 40 + TETO_DIA


def test_carinho_em_excesso_nao_passa_do_limite():
    v = _novo({"dias": 20})
    resultados = [v.ganhar("carinho", DIA) for _ in range(30)]
    assert resultados[:2] == [True, True] and not any(resultados[2:])
    assert v.afeto == 42


def test_item_uma_vez_por_dia_e_o_dia_seguinte_zera():
    v = _novo({"dias": 20})
    assert v.ganhar("item", DIA) and not v.ganhar("item", DIA)
    assert v.ganhar("item", DIA + 1)


def test_motivo_desconhecido_nao_ganha():
    v = _novo({"dias": 20})
    assert not v.ganhar("susto", DIA)
    assert v.afeto == 40


def test_abrir_o_mesmo_dia_duas_vezes_conta_uma():
    v = _novo()
    v.abrir_dia(DIA)
    v.abrir_dia(DIA)
    assert v.afeto == AFETO_INICIAL + 2


def test_trinta_dias_seguidos_chegam_a_apegado():
    v = _novo()
    for d in range(30):
        v.abrir_dia(DIA + d)
    assert v.faixa == "apegado"


def test_dez_dias_fora_tiram_tres():
    v = _novo({"dias": 25})                                    # 50
    v.abrir_dia(DIA)                                           # 52
    v.abrir_dia(DIA + 11)                                      # 10 dias sem uso: -3, e +2 de hoje
    assert v.afeto == 51


def test_o_piso_segura():
    v = _novo({"dias": 12})                                    # 24
    v.abrir_dia(DIA)                                           # 26
    v.abrir_dia(DIA + 400)                                     # muito tempo fora
    assert v.afeto == PISO + 2


def test_ausencia_nao_tira_quem_esta_abaixo_do_piso():
    m = Memoria({"afeto": 5, "dia_ultimo_uso": DIA})           # (só por config mexida)
    v = Vinculo(m)
    v.abrir_dia(DIA + 30)
    assert v.afeto == 7


def test_nunca_passa_de_cem():
    v = Vinculo(Memoria({"afeto": 99}))
    v.abrir_dia(DIA)
    assert v.afeto == 100


def test_salvar_e_carregar_preserva_tudo():
    m = Memoria({"dias": 20})
    v = Vinculo(m)
    v.abrir_dia(DIA)
    v.ganhar("carinho", DIA)
    m2 = Memoria(m.para_salvar())
    v2 = Vinculo(m2)
    assert v2.afeto == v.afeto == 43
    assert v2.ganhar("carinho", DIA)                           # o segundo carinho do dia
    assert not v2.ganhar("carinho", DIA)                       # lembrou o primeiro


def test_valor_corrompido_vira_o_padrao():
    v = _novo({"afeto": "muito", "afeto_hoje": -3, "dias": 20})
    assert v.afeto == 40                                       # migra de novo pelos dias
    v = _novo({"afeto": 500})
    assert v.afeto == 100                                      # fora da faixa: aparado


def test_faixas():
    assert faixa_de(0) == faixa_de(29) == "reservado"
    assert faixa_de(30) == faixa_de(64) == "conhecido"
    assert faixa_de(65) == faixa_de(100) == "apegado"
