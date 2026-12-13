"""O sorteio da entrada de cada abertura (entradas.py): variedade sem repetir, a normal de
base, especial que não volta cedo e cabe no dia. Tudo com semente.

As propriedades valem para a tabela de verdade e para uma tabela fictícia com todas as
especiais do plano (a de verdade cresce a cada cena pronta)."""
import random
from collections import Counter

import pytest

from blip_desktop import entradas as en
from blip_desktop.entradas import Contexto, Entrada, Entradas, periodo

TODAS = frozenset(("calmo", "normal", "agitado"))
MEXE = frozenset(("normal", "agitado"))
MANHA, TARDE = frozenset({"manha"}), frozenset({"tarde"})

# as especiais do plano (Partes 3 e 4), com os valores sugeridos
ESPECIAIS_PLANO = (
    Entrada("fininho", "especial", peso=1.2, intervalo_dias=3),
    Entrada("tropecao", "especial", agitacoes=MEXE, peso=1.0, intervalo_dias=4),
    Entrada("aquecimento", "especial", periodos=MANHA, peso=1.0, intervalo_dias=4),
    Entrada("varrendo", "especial", peso=1.2, intervalo_dias=3),
    Entrada("pericia", "especial", periodos=TARDE, peso=1.0, intervalo_dias=4),
    Entrada("lendo", "especial", peso=1.0, intervalo_dias=4, precisa=frozenset({"item:livro"})),
    Entrada("cobertor", "especial", periodos=MANHA, peso=1.4, intervalo_dias=3),
    Entrada("noite", "especial", periodos=frozenset({"noite", "madrugada"}), intervalo_dias=4),
    Entrada("ponto", "especial", periodos=MANHA, peso=1.2, intervalo_dias=3),
    Entrada("skate", "especial", periodos=MANHA, agitacoes=MEXE, intervalo_dias=5,
            precisa=frozenset({"item:skate"})),
    Entrada("pipa", "especial", periodos=frozenset({"manha", "tarde"}), agitacoes=MEXE, peso=0.8,
            intervalo_dias=5, precisa=frozenset({"item:pipa"})),
    Entrada("balao", "especial", peso=0.8, intervalo_dias=5, precisa=frozenset({"item:balao"})),
    Entrada("aviao", "especial", agitacoes=MEXE, intervalo_dias=6),
)
FICTICIA = tuple(e for e in en.TABELA if e.tipo != "especial") + ESPECIAIS_PLANO
TABELAS = {"de_verdade": en.TABELA, "ficticia": FICTICIA}
ITENS = frozenset({"livro", "skate", "pipa", "balao", "bola", "aviao"})
DIA0 = 739_000                       # um dia qualquer (ordinal)
T0 = 2_000_000_000.0                 # um instante qualquer (s)


def ctx(agora=T0, hora=9, dia=DIA0, agitacao="normal", quieto=False, monitores=1, liberados=ITENS,
        **kw):
    return Contexto(agora=agora, hora=hora, dia=dia, agitacao=agitacao, quieto=quieto,
                    monitores=monitores, liberados=liberados, **kw)


def tipo(tabela, ident):
    return {e.id: e.tipo for e in tabela}.get(ident, en.TIPOS_FORA.get(ident))


def aberturas(e, rng, n, agitacao=None, por_dia=None, liberados=ITENS):
    """n aberturas com horas, agitações e intervalos variados (reabre em minutos às vezes).
    `por_dia`: horas fixas de abertura por dia (sem reabrir)."""
    saida = []
    dia, i = DIA0, 0
    while len(saida) < n:
        horas = por_dia or sorted(rng.sample(range(0, 24), rng.choice((1, 2, 2, 3, 4))))
        for h in horas:
            ag = agitacao or rng.choice(("calmo", "normal", "agitado"))
            agora = T0 + (dia - DIA0) * 86400 + h * 3600 + rng.uniform(0, 1800)
            saida.append((dia, h, e.escolher(ctx(agora, h, dia, ag, liberados=liberados))))
            if por_dia is None and rng.random() < 0.15:          # travou e reabriu
                agora += rng.uniform(60, 1500)
                saida.append((dia, h, e.escolher(ctx(agora, h, dia, ag, liberados=liberados))))
            if len(saida) >= n:
                break
        dia += rng.choice((1, 1, 1, 2, 3)) if por_dia is None else 1
        i += 1
    return saida[:n]


# ------------------------------------------------------------------ invariantes
@pytest.mark.parametrize("nome", TABELAS)
@pytest.mark.parametrize("semente", (1, 2, 3))
def test_nunca_a_mesma_entrada_duas_aberturas_seguidas(nome, semente):
    rng = random.Random(semente)
    e = Entradas(random.Random(semente), {}, TABELAS[nome])
    seq = [ident for _, _, ident in aberturas(e, rng, 2000)]
    repetidas = [(a, b) for a, b in zip(seq, seq[1:]) if a == b]
    assert not repetidas, repetidas[:5]


@pytest.mark.parametrize("nome", TABELAS)
def test_quieto_so_aparece_e_nao_mexe_no_historico(nome):
    e = Entradas(random.Random(1), {}, TABELAS[nome])
    e.escolher(ctx())
    antes = e.dados()
    assert e.escolher(ctx(T0 + 5000, quieto=True)) == "aparecer"
    assert e.escolher(ctx(T0 + 9000, quieto=True)) == "aparecer"
    assert e.dados() == antes


def test_especial_nao_volta_dentro_das_3_ultimas_nem_do_intervalo():
    rng = random.Random(4)
    e = Entradas(random.Random(4), {}, FICTICIA)
    intervalo = {x.id: x.intervalo_dias for x in FICTICIA}
    ultimas: list[str] = []
    ultimo_dia: dict[str, int] = {}
    for dia, _, ident in aberturas(e, rng, 2000):
        if tipo(FICTICIA, ident) != "especial":
            continue
        assert ident not in ultimas[-3:], (ident, ultimas[-3:])
        if ident in ultimo_dia:
            assert dia - ultimo_dia[ident] >= intervalo[ident], (ident, dia, ultimo_dia[ident])
        ultimas.append(ident)
        ultimo_dia[ident] = dia


@pytest.mark.parametrize("semente", (1, 2, 3))
def test_nunca_mais_de_2_especiais_no_mesmo_dia(semente):
    rng = random.Random(semente)
    e = Entradas(random.Random(semente), {}, FICTICIA)
    por_dia = Counter(d for d, _, i in aberturas(e, rng, 2000, agitacao="agitado")
                      if tipo(FICTICIA, i) == "especial")
    assert max(por_dia.values()) <= 2


def _sequencias_normais(seq, tabela):
    runs, n = [], 0
    for ident in seq:
        if tipo(tabela, ident) == "normal":
            n += 1
        else:
            if n:
                runs.append(n)
            n = 0
    if n:
        runs.append(n)
    return runs


@pytest.mark.parametrize("semente", (1, 2, 3))
def test_seis_normais_seguidas_sao_raras(semente):
    """Sem reabrir: a chance de especial sobe a cada normal seguida."""
    rng = random.Random(semente)
    e = Entradas(random.Random(semente), {}, FICTICIA)
    seq = [i for _, _, i in aberturas(e, rng, 2000, agitacao="normal", por_dia=(9, 15))]
    runs = _sequencias_normais(seq, FICTICIA)
    assert sum(r >= 6 for r in runs) < 0.02 * len(runs), Counter(runs)


@pytest.mark.parametrize("agitacao, lo, hi", (("calmo", 0.55, 0.85), ("normal", 0.55, 0.78),
                                              ("agitado", 0.45, 0.72)))
def test_a_normal_e_a_base(agitacao, lo, hi):
    """A maioria das aberturas é normal (uns 60–70% com "normal"): a especial é notícia."""
    rng = random.Random(7)
    e = Entradas(random.Random(7), {}, FICTICIA)
    seq = [i for _, _, i in aberturas(e, rng, 1200, agitacao=agitacao, por_dia=(9, 15))]
    normais = sum(tipo(FICTICIA, i) == "normal" for i in seq) / len(seq)
    assert lo <= normais <= hi, normais


def test_sem_padrao_de_alternar():
    """Nada de normal, especial, normal, especial: a sequência não é previsível."""
    rng = random.Random(9)
    e = Entradas(random.Random(9), {}, FICTICIA)
    seq = ["E" if tipo(FICTICIA, i) == "especial" else "N"
           for _, _, i in aberturas(e, rng, 600, agitacao="normal", por_dia=(9, 15))]
    s = "".join(seq)
    assert "NN" in s and "EE" in s
    alterna = sum(s[i:i + 4] in ("NENE", "ENEN") for i in range(len(s) - 3)) / (len(s) - 3)
    assert alterna < 0.25, alterna
    runs = Counter(len(r) for r in s.replace("E", " ").split())
    assert len(runs) >= 3, runs                        # sequências de normais de tamanhos variados


def test_a_nao_vista_sai_antes():
    """60 dias com 2 aberturas por dia (manhã e tarde) e uma noite por semana: todas as
    especiais possíveis saem pelo menos uma vez."""
    for semente in (1, 2, 3):
        rng = random.Random(semente)
        e = Entradas(random.Random(semente), {}, FICTICIA)
        vistas = set()
        for d in range(60):
            dia = DIA0 + d
            for h in ((9, 15, 21) if d % 7 == 3 else (9, 15)):
                agora = T0 + d * 86400 + h * 3600 + rng.uniform(0, 1800)
                vistas.add(e.escolher(ctx(agora, h, dia, "normal")))
        possiveis = {x.id for x in FICTICIA if x.tipo == "especial"}
        assert possiveis <= vistas, (semente, possiveis - vistas)


def test_periodo_e_agitacao_respeitados():
    rng = random.Random(5)
    e = Entradas(random.Random(5), {}, FICTICIA)
    por_id = {x.id: x for x in FICTICIA}
    for _ in range(3000):
        dia = DIA0 + rng.randrange(400)
        h = rng.randrange(24)
        ag = rng.choice(("calmo", "normal", "agitado"))
        ident = e.escolher(ctx(T0 + rng.uniform(0, 1e8), h, dia, ag))
        x = por_id.get(ident)
        if x is None:
            continue
        assert not x.periodos or periodo(h) in x.periodos, (ident, h)
        assert ag in x.agitacoes, (ident, ag)
        if ident == "cobertor":
            assert 5 <= h < 12


def test_item_nao_liberado_nunca_sai():
    rng = random.Random(6)
    e = Entradas(random.Random(6), {}, FICTICIA)
    seq = {i for _, _, i in aberturas(e, rng, 2000, liberados=frozenset({"bola"}))}
    assert not seq & {"lendo", "skate", "pipa", "balao"}


def test_dois_monitores_so_com_dois():
    tab = tuple(x for x in FICTICIA if x.tipo != "especial") + (
        Entrada("longe", "especial", intervalo_dias=0, precisa=frozenset({"2_monitores"})),)
    rng = random.Random(2)
    e = Entradas(random.Random(2), {}, tab)
    assert "longe" not in {i for _, _, i in aberturas(e, rng, 400)}


def test_reabrir_em_10_min_e_rapida():
    e = Entradas(random.Random(1), {}, FICTICIA)
    primeira = e.escolher(ctx(T0, 9))
    assert primeira != "rapida"
    assert e.escolher(ctx(T0 + 600, 9)) == "rapida"
    # duas rápidas seguidas não: a segunda vira outra normal
    seg = e.escolher(ctx(T0 + 900, 9))
    assert seg != "rapida" and tipo(FICTICIA, seg) == "normal"
    # depois de 30 min, volta ao sorteio de sempre
    assert e.escolher(ctx(T0 + 900 + 1801, 9)) != "rapida"


def test_relogio_que_volta_nao_vira_rapida():
    e = Entradas(random.Random(1), {}, FICTICIA)
    e.escolher(ctx(T0, 9))
    assert e.escolher(ctx(T0 - 100, 9)) != "rapida"


def test_acordar_nao_vem_logo_depois_da_primeira_vez():
    for semente in range(40):
        e = Entradas(random.Random(semente), {}, en.TABELA)
        e.registrar("primeira_vez", ctx(T0, 9))
        assert e.escolher(ctx(T0 + 86400, 9, DIA0 + 1)) != "acordar"


# ------------------------------------------------------------------ histórico salvo
def test_salvar_e_carregar_preserva_o_historico():
    rng = random.Random(3)
    e = Entradas(random.Random(3), {}, FICTICIA)
    aberturas(e, rng, 50)
    d = e.dados()
    assert en.normalizar(d) == d
    e2 = Entradas(random.Random(99), d, FICTICIA)
    assert e2.dados() == d
    assert len(d["hist"]) <= en.HIST_MAX


@pytest.mark.parametrize("lixo", (None, 3, "x", [], {"hist": "x"}, {"hist": [[1, 2], ["a"]]},
                                  {"ultima": "ontem", "vistas": [1], "hoje": {"a": 1}},
                                  {"hist": [["subir", True]], "vistas": {"x": "y"}, "hoje": [1]},
                                  {"ultima": float("nan")}))
def test_dado_corrompido_vira_o_padrao(lixo):
    d = en.normalizar(lixo)
    padrao = en.normalizar({})
    assert set(d) == set(padrao) and all(type(d[k]) is type(padrao[k]) for k in d)
    assert d["ultima"] == d["ultima"]                  # nunca NaN
    e =Entradas(random.Random(1), lixo, FICTICIA)
    assert e.escolher(ctx()) in {x.id for x in FICTICIA} | set(en.TIPOS_FORA)


def test_dado_parcial_aproveita_o_que_presta():
    d = en.normalizar({"hist": [["subir", DIA0], ["x", "y"], ["espiar", DIA0]], "ultima": 5.0,
                       "vistas": {"fininho": DIA0, "z": "w"}, "hoje": [DIA0, 1]})
    assert d["hist"] == [["subir", DIA0], ["espiar", DIA0]]
    assert d["ultima"] == 5.0 and d["vistas"] == {"fininho": DIA0} and d["hoje"] == [DIA0, 1]


# ------------------------------------------------------------------ rng compartilhado
def test_criar_e_escolher_nao_mexe_no_rng_compartilhado():
    rng = random.Random(11)
    antes = rng.getstate()
    e = Entradas(rng, {}, FICTICIA)
    for k in range(30):
        e.escolher(ctx(T0 + k * 40000, (8 + k) % 24, DIA0 + k // 2))
    assert rng.getstate() == antes


def test_mesma_semente_mesma_sequencia():
    a = [i for _, _, i in aberturas(Entradas(random.Random(5), {}, FICTICIA), random.Random(1), 200)]
    b = [i for _, _, i in aberturas(Entradas(random.Random(5), {}, FICTICIA), random.Random(1), 200)]
    assert a == b


def test_periodos():
    assert [periodo(h) for h in (4, 5, 11, 12, 17, 18, 22, 23, 0)] == [
        "madrugada", "manha", "manha", "tarde", "tarde", "noite", "noite", "madrugada", "madrugada"]


def test_tabela_de_verdade_tem_as_4_normais():
    normais = {x.id for x in en.TABELA if x.tipo == "normal"}
    assert normais == {"subir", "acordar", "espiar", "descer"}


def test_simulador_das_entradas():
    """`simular.py --entradas`: roda e confere o que a Task 14 anota (repetidas = 0)."""
    import importlib.util
    import os
    raiz = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    spec = importlib.util.spec_from_file_location("simular", os.path.join(raiz, "ferramentas", "simular.py"))
    sim = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(sim)
    r = sim.simular_entradas(30, "normal", 1)
    ids = [i for _, _, i in r["seq"]]
    assert ids and all(a != b for a, b in zip(ids, ids[1:]))
    assert "repetidas seguidas 0" in sim.resumo_entradas(r)


def test_liberados_por_enquanto_sao_todos_os_itens():
    """Gancho com a progressão (continuidade, Task 4): até ela existir, tudo do inventário."""
    from blip_desktop.aderecos import FABRICAS
    assert en.liberados() == frozenset(FABRICAS)


# ------------------------------------------------------------------ a caixa só em ocasião (Task 13)
def _nova(semente=1, dados=None):
    return Entradas(random.Random(semente), dados or {}, en.TABELA)


def test_versao_nova_chega_na_caixa():
    e = _nova()
    e.escolher(ctx(agora=T0 - 86400, dia=DIA0 - 1))
    assert e.escolher(ctx(versao_nova=True)) == "caixa_versao"


def test_quinze_dias_fora_chega_pelo_correio():
    e = _nova()
    e.escolher(ctx(agora=T0 - 15 * 86400, dia=DIA0 - 15))
    assert e.escolher(ctx(dias_fora=15)) == "caixa_correio"


def test_cinco_dias_fora_nao_e_caixa():
    for s in range(20):
        e = _nova(s)
        e.escolher(ctx(agora=T0 - 5 * 86400, dia=DIA0 - 5))
        assert not e.escolher(ctx(dias_fora=5)).startswith("caixa")


def test_aniversario_chega_na_caixa_uma_vez_no_dia():
    e = _nova()
    e.escolher(ctx(agora=T0 - 86400, dia=DIA0 - 1))
    assert e.escolher(ctx(aniversario=True)) == "caixa_aniversario"
    segunda = e.escolher(ctx(agora=T0 + 3 * 3600, hora=12, aniversario=True))
    terceira = e.escolher(ctx(agora=T0 + 6 * 3600, hora=15, aniversario=True))
    assert "caixa_aniversario" not in (segunda, terceira)


def test_ocasiao_depois_de_caixa_espera():
    e = _nova()
    e.escolher(ctx(agora=T0 - 86400, dia=DIA0 - 1, versao_nova=True))      # caixa_versao
    assert not e.escolher(ctx(dias_fora=20)).startswith("caixa")


@pytest.mark.parametrize("semente", (1, 2, 3))
def test_a_caixa_nunca_sai_num_dia_comum(semente):
    rng = random.Random(semente)
    e = _nova(semente)
    for _dia, _h, ident in aberturas(e, rng, 300):
        assert not ident.startswith("caixa")


def test_aniversario_do_dia_instalado():
    from datetime import date
    d0 = date(2025, 3, 10).toordinal()
    assert not en.e_aniversario(0, date(2026, 3, 10).toordinal())             # sem a data
    assert not en.e_aniversario(d0, d0)                                         # o próprio dia
    assert en.e_aniversario(d0, date(2026, 3, 10).toordinal())
    assert en.e_aniversario(d0, date(2028, 3, 10).toordinal())
    assert not en.e_aniversario(d0, date(2026, 3, 11).toordinal())
    bissexto = date(2024, 2, 29).toordinal()
    assert en.e_aniversario(bissexto, date(2025, 2, 28).toordinal())          # ano sem 29
    assert en.e_aniversario(bissexto, date(2028, 2, 29).toordinal())
    assert not en.e_aniversario(bissexto, date(2028, 2, 28).toordinal())


def test_dias_fora_e_instalado_aproximado():
    assert en.dias_fora(0, DIA0) == 0                     # nunca abriu
    assert en.dias_fora(DIA0 - 15, DIA0) == 15
    assert en.dias_fora(DIA0, DIA0) == 0
    assert en.dia_instalado_aproximado(DIA0, 0) == 0      # sem histórico: sem data
    assert en.dia_instalado_aproximado(DIA0, 30) == DIA0 - 29
