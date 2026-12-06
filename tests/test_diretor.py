import random

from blip_desktop.diretor import Categoria, Contexto, Diretor, Evento, categoria

TODOS = frozenset(Evento)


def ctx(**kw):
    base = dict(agitacao="normal", pode_falar=True, mouse_parado_s=60.0, permitidos=TODOS,
                tem_janela=True, cursor_cacavel=True, dia=1, hora=12)
    base.update(kw)
    return Contexto(**base)


def simular(d, segundos, c, passo=1.0, t0=0.0):
    saida, t = [], t0
    while t < t0 + segundos:
        ev = d.tick(t, c)
        if ev is not None:
            saida.append((t, ev))
        t += passo
    return saida


def test_so_micro_com_mouse_mexendo():
    d = Diretor(random.Random(1))
    ev = simular(d, 3600, ctx(mouse_parado_s=1.0))
    assert ev and all(categoria(e) == Categoria.MICRO for _, e in ev)


def test_cota_por_hora():
    contagem = {}
    for agit, cota in (("calmo", 6), ("normal", 12), ("agitado", 20)):
        d = Diretor(random.Random(2))
        atos = [e for _, e in simular(d, 3600, ctx(agitacao=agit)) if categoria(e) == Categoria.ATO]
        assert 0 < len(atos) <= cota, (agit, len(atos))
        contagem[agit] = len(atos)
    assert contagem["calmo"] < contagem["normal"] < contagem["agitado"]


def test_meia_atencao_dobra_intervalo_dos_atos():
    d1, d2 = Diretor(random.Random(3)), Diretor(random.Random(3))
    olhando = [e for _, e in simular(d1, 3 * 3600, ctx(agitacao="agitado")) if categoria(e) == Categoria.ATO]
    meia = [e for _, e in simular(d2, 3 * 3600, ctx(agitacao="agitado", mouse_parado_s=10.0))
            if categoria(e) == Categoria.ATO]
    assert 0 < len(meia) < len(olhando)


def test_nao_repete_seguidos():
    d = Diretor(random.Random(3))
    ev = [e for _, e in simular(d, 20000, ctx())][:200]
    assert len(ev) == 200
    assert all(a != b for a, b in zip(ev, ev[1:]))


def test_permitidos():
    d = Diretor(random.Random(4))
    ev = simular(d, 3600, ctx(permitidos=frozenset({Evento.PISCADELA})))
    assert ev and all(e == Evento.PISCADELA for _, e in ev)


def test_sem_fala_sem_pensamento_e_tela_so_com_alvo():
    d = Diretor(random.Random(5))
    ev = {e for _, e in simular(d, 6 * 3600, ctx(pode_falar=False, tem_janela=False,
                                                    cursor_cacavel=False, agitacao="agitado"))}
    assert Evento.PENSAMENTO not in ev
    assert Evento.SENTAR_JANELA not in ev and Evento.CACAR_CURSOR not in ev
    assert len(ev) > 10


def test_clique_segura_ato_10s():
    c = ctx()
    t_ato = next(t for t, e in simular(Diretor(random.Random(6)), 900, c) if categoria(e) == Categoria.ATO)
    d = Diretor(random.Random(6))
    simular(d, t_ato - 1, c)
    d.clique(t_ato - 1)
    depois = simular(d, 120, c, t0=t_ato - 1)
    t2 = next(t for t, e in depois if categoria(e) == Categoria.ATO)
    assert t2 >= t_ato - 1 + 10


class Sortudo(random.Random):
    """Ganha todo bilhete diário (randrange sempre 0)."""

    def randrange(self, *a, **k):
        return 0


def test_raros_bilhete_diario(monkeypatch):
    """O mecanismo ficou (sem evento raro no catálogo hoje): um ato com bilhete de 1 em 200."""
    import blip_desktop.diretor as D
    raro = D.Entrada(Evento.ACENAR, D.Categoria.ATO, "gesto", 60, 200)
    monkeypatch.setattr(D, "CATALOGO", tuple(e for e in D.CATALOGO if e.ev != Evento.ACENAR) + (raro,))
    monkeypatch.setattr(D, "_ENTRADA", {**D._ENTRADA, Evento.ACENAR: raro})
    raros = frozenset({Evento.ACENAR})
    d = Diretor(Sortudo(7))
    total = 0
    for dia in range(1, 4):
        evs = [e for _, e in simular(d, 86400, ctx(permitidos=raros, dia=dia), passo=30.0,
                                     t0=(dia - 1) * 86400)]
        assert all(evs.count(r) <= 1 for r in raros), (dia, evs)
        total += len(evs)
    assert total >= 1                         # o histórico (6 últimos) segura a repetição
    d2 = Diretor(random.Random(8))           # sem bilhete: quase nunca
    assert not simular(d2, 86400, ctx(permitidos=raros), passo=30.0)


def test_noite_mais_bocejo():
    def bocejos(hora):
        d = Diretor(random.Random(9))
        return sum(e == Evento.BOCEJO for _, e in simular(d, 10 * 3600, ctx(hora=hora, mouse_parado_s=1.0)))
    assert bocejos(23) > bocejos(12) * 1.5


def test_passeio_voando_e_ato_comum():
    from blip_desktop.diretor import CATALOGO, Categoria
    voo = next(e for e in CATALOGO if e.ev == Evento.PASSEIO_VOANDO)
    atos = [e for e in CATALOGO if e.cat == Categoria.ATO and not e.um_em_dia]
    assert voo.cat == Categoria.ATO and voo.peso / sum(e.peso for e in atos) >= 0.25


def test_voo_curto_e_micro_frequente():
    from blip_desktop.diretor import CATALOGO, Categoria
    curto = next(e for e in CATALOGO if e.ev == Evento.VOO_CURTO)
    micros = [e for e in CATALOGO if e.cat == Categoria.MICRO]
    assert curto.cat == Categoria.MICRO and curto.peso / sum(e.peso for e in micros) >= 0.10
    d = Diretor(random.Random(4))
    voos = sum(e in (Evento.VOO_CURTO, Evento.PASSEIO_VOANDO)
               for _, e in simular(d, 3600, ctx(mouse_parado_s=60.0)))
    assert voos >= 12                                   # bem mais que um ou dois por hora


def test_na_bateria_metade_dos_atos_por_hora():
    from blip_desktop.diretor import COTA_HORA, ECONOMIA_COTA
    for agit in ("calmo", "normal", "agitado"):
        d1, d2 = Diretor(random.Random(4)), Diretor(random.Random(4))
        tomada = [e for _, e in simular(d1, 3 * 3600, ctx(agitacao=agit)) if categoria(e) == Categoria.ATO]
        bateria = [e for _, e in simular(d2, 3 * 3600, ctx(agitacao=agit, economia=True))
                   if categoria(e) == Categoria.ATO]
        teto = 3 * max(1, round(COTA_HORA[agit] * ECONOMIA_COTA))
        assert 0 < len(bateria) <= teto, (agit, len(bateria))
        assert len(bateria) < len(tomada), (agit, len(bateria), len(tomada))


def test_economia_desligada_por_padrao():
    assert ctx().economia is False
