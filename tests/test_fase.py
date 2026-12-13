"""Fases (fase.py): blocos de 10–20 min com um jeito que puxam o sorteio do diretor."""
import random
from collections import Counter

from blip_desktop.diretor import _ENTRADA, CATALOGO, Categoria, Contexto, Diretor, Evento, categoria
from blip_desktop.fase import AFETO_NEUTRO, DURACAO_S, FASES, Fase, peso

TODOS = frozenset(Evento)
GRUPOS = {e.grupo for e in CATALOGO}
NO_CATALOGO = {e.ev for e in CATALOGO}


def ctx(**kw):
    base = dict(agitacao="agitado", pode_falar=True, mouse_parado_s=60.0, permitidos=TODOS,
                tem_janela=True, cursor_cacavel=True, dia=1, hora=12, ocioso_s=60.0)
    base.update(kw)
    return Contexto(**base)


def eventos(d, segundos, c, passo=1.0):
    saida, t = [], 0.0
    while t < segundos:
        ev = d.tick(t, c)
        if ev is not None:
            saida.append(ev)
        t += passo
    return saida


def fase_em(nome, semente=1):
    f = Fase(random.Random(semente))
    f.forcar(nome, 0.0, duracao_s=1e9)
    return f


def test_a_tabela_so_usa_nomes_do_catalogo():
    for nome, (base, vies) in FASES.items():
        assert base > 0, nome
        for chave, mult in vies.items():
            assert chave in NO_CATALOGO or chave in GRUPOS, (nome, chave)
            assert mult > 0, (nome, chave)


def test_leitor_le_pelo_menos_3x_mais_que_o_brincalhao():
    livro = Counter()
    for semente in (1, 2, 3):
        for nome in ("leitor", "brincalhao"):
            d = Diretor(random.Random(semente))
            ev = eventos(d, 2 * 3600, ctx(vies=fase_em(nome).vies()))
            livro[nome] += ev.count(Evento.LIVRO)
    assert livro["leitor"] >= 3 * max(1, livro["brincalhao"]), livro


def test_cada_fase_dura_de_10_a_20_min_e_nunca_repete_seguida():
    for semente in (1, 2, 3):
        f = Fase(random.Random(semente))
        assert f.nome == "" and f.vies() == {}               # antes do primeiro passo
        trocas = []
        for s in range(20 * 3600):
            if f.passo(float(s), (9 + s // 3600) % 24, AFETO_NEUTRO) == "mudou":
                trocas.append((s, f.nome))
        assert trocas[0][0] == 0
        assert len(trocas) >= 60, semente                    # 20 h / no máximo 20 min
        for (t0, a), (t1, b) in zip(trocas, trocas[1:]):
            assert DURACAO_S[0] <= t1 - t0 <= DURACAO_S[1] + 1, (semente, t0, t1)
            assert a != b, (semente, t0, a)
        assert {n for _, n in trocas} == set(FASES), semente


def test_hora_ajusta_o_peso():
    assert peso("preguicoso", 14, AFETO_NEUTRO) == 2 * peso("preguicoso", 11, AFETO_NEUTRO)
    assert peso("preguicoso", 22, AFETO_NEUTRO) == 2 * peso("preguicoso", 11, AFETO_NEUTRO)
    assert peso("preguicoso", 16, AFETO_NEUTRO) == peso("preguicoso", 11, AFETO_NEUTRO)
    assert peso("curioso", 9, AFETO_NEUTRO) == 1.5 * peso("curioso", 16, AFETO_NEUTRO)

    def contar(hora):
        n = Counter()
        f = Fase(random.Random(5))
        for i in range(3000):
            f.passo(i * 2000.0, hora, AFETO_NEUTRO)          # cada passo passa do fim: troca
            n[f.nome] += 1
        return n

    assert contar(14)["preguicoso"] > 1.3 * contar(11)["preguicoso"]


def test_afeto_alto_puxa_o_brincalhao():
    """O ganho do vínculo (Task 2) já está pronto; com o afeto neutro de hoje não muda nada."""
    assert peso("brincalhao", 12, 80) == 1.5 * peso("brincalhao", 12, AFETO_NEUTRO)
    assert peso("leitor", 12, 80) == peso("leitor", 12, AFETO_NEUTRO)


def test_a_fase_nao_gasta_o_rng_compartilhado():
    rng = random.Random(9)
    antes = rng.getstate()
    f = Fase(rng)
    for s in range(0, 6 * 3600, 5):
        f.passo(float(s), 10, AFETO_NEUTRO)
    f.forcar("leitor", 0.0)
    assert rng.getstate() == antes


def test_mesma_semente_mesmas_fases():
    def seq(semente):
        f, n = Fase(random.Random(semente)), []
        for s in range(0, 4 * 3600, 10):
            if f.passo(float(s), 10, AFETO_NEUTRO):
                n.append(f.nome)
        return n

    assert seq(4) == seq(4)
    assert seq(4) != seq(5)


def test_passo_so_avisa_a_troca():
    f = Fase(random.Random(2))
    saidas = {f.passo(float(s), 10, AFETO_NEUTRO) for s in range(0, 3 * 3600)}
    assert saidas == {None, "mudou"}


def test_forcar_segura_a_fase():
    f = Fase(random.Random(3))
    f.passo(0.0, 10, AFETO_NEUTRO)
    f.forcar("arrumado", 100.0, duracao_s=3600.0)
    assert f.nome == "arrumado"
    assert all(f.passo(100.0 + s, 10, AFETO_NEUTRO) is None for s in range(3599))
    assert f.passo(3700.0, 10, AFETO_NEUTRO) == "mudou" and f.nome != "arrumado"


def test_vies_da_fase_e_so_leitura():
    v = fase_em("leitor").vies()
    try:
        v[Evento.LIVRO] = 0
    except TypeError:
        pass
    assert FASES["leitor"][1][Evento.LIVRO] == 5


def test_em_foco_so_micro_no_lugar_com_qualquer_fase():
    for nome in FASES:
        d = Diretor(random.Random(1))
        ev = eventos(d, 3600, ctx(agitacao="normal", ocioso_s=2.0, vies=fase_em(nome).vies()))
        assert ev and all(categoria(e) == Categoria.MICRO and _ENTRADA[e].mov == "fica"
                          for e in ev), nome


# ------------------------------------------------------------ no Comportamento
def _comportamento(semente=1):
    import os

    from blip_desktop.comportamento import Comportamento
    from blip_desktop.falas import Banco, carregar_falas
    raiz = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    falas = carregar_falas(os.path.join(raiz, "falas_desktop.md"))
    return Comportamento((0, 0, 1920, 1040), 64, Banco(falas, random.Random(semente)),
                         random.Random(semente))


def test_o_comportamento_passa_o_vies_da_fase_ao_diretor():
    c = _comportamento()
    vistos = []
    tick = c.diretor.tick
    c.diretor.tick = lambda agora, cx: (vistos.append(cx.vies), tick(agora, cx))[1]
    for _ in range(round(60 / (1 / 30))):
        c.tick(1 / 30, None, hora=10)
    assert c.fase.nome in FASES
    assert vistos and all(v == c.fase.vies() for v in vistos)


def test_o_comportamento_nao_cria_fala_da_fase():
    """A fase não aparece: trocar de fase não faz ele falar nem mudar de cara."""
    c = _comportamento()
    c.diretor.tick = lambda agora, cx: None
    for _ in range(round(30 / (1 / 30))):
        c.tick(1 / 30, None, hora=10)
    fala, humor = c.ultima_fala, c.animador.humor_alvo
    for nome in FASES:
        c.fase.forcar(nome, c._t)
        c.tick(1 / 30, None, hora=10)
        assert c.ultima_fala is fala and c.animador.humor_alvo == humor, nome


def test_preguicoso_nao_antecipa_o_sono():
    from blip_desktop.comportamento import SONOLENTO_S
    for nome in ("preguicoso", "curioso"):
        c = _comportamento()
        c.fase.forcar(nome, 0.0, duracao_s=1e9)
        mouse, dt, t = (130.0, 100.0), 1 / 30, 0.0
        c.tick(dt, (300.0, 100.0), hora=14)
        while c._sono == "acordado" and t < 400:
            c.tick(dt, mouse, hora=14)
            t += dt
        assert c._sono == "sonolento", nome
        assert t >= SONOLENTO_S - dt, (nome, t)
