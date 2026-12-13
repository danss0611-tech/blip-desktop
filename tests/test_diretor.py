import random

from blip_desktop.diretor import _ENTRADA, Categoria, Contexto, Diretor, Evento, categoria
from blip_desktop.movimento import ORCAMENTO_HORA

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
    meia = [e for _, e in simular(d2, 3 * 3600, ctx(agitacao="agitado", mouse_parado_s=20.0))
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


def test_passeio_voando_e_ato_de_peso_pequeno():
    """O voo virou um ato comum de peso pequeno (antes era o maior do catálogo, ≥ 25%)."""
    from blip_desktop.diretor import CATALOGO, Categoria
    voo = next(e for e in CATALOGO if e.ev == Evento.PASSEIO_VOANDO)
    atos = [e for e in CATALOGO if e.cat == Categoria.ATO and not e.um_em_dia]
    assert voo.cat == Categoria.ATO and voo.peso / sum(e.peso for e in atos) <= 0.10


def test_voo_curto_e_micro_frequente_mas_dentro_do_orcamento():
    """O voo curto continua um micro comum, mas o orçamento de movimento segura quantos saem
    por hora (antes eram 12 ou mais)."""
    from blip_desktop.diretor import CATALOGO, Categoria
    from blip_desktop.movimento import ORCAMENTO_HORA
    curto = next(e for e in CATALOGO if e.ev == Evento.VOO_CURTO)
    micros = [e for e in CATALOGO if e.cat == Categoria.MICRO]
    assert curto.cat == Categoria.MICRO and curto.peso / sum(e.peso for e in micros) >= 0.10
    d = Diretor(random.Random(4))
    voos = sum(e in (Evento.VOO_CURTO, Evento.PASSEIO_VOANDO)
               for _, e in simular(d, 3600, ctx(mouse_parado_s=60.0)))
    assert 1 <= voos <= ORCAMENTO_HORA["anda"]["normal"] + ORCAMENTO_HORA["cruza"]["normal"]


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


# ------------------------------------------------------------ foco e orçamento de movimento
def mov(ev):
    return _ENTRADA[ev].mov


def test_classificacao_do_movimento():
    anda = {Evento.PASSEAR, Evento.VOO_CURTO, Evento.CACAR_CURSOR, Evento.BOLA, Evento.SKATE,
            Evento.ESCONDER_BARRA}
    cruza = {Evento.PASSEIO_VOANDO, Evento.OUTRA_TELA, Evento.SENTAR_JANELA, Evento.ESPIAR_BORDA,
             Evento.PISTA}
    for ev, e in _ENTRADA.items():
        esperado = "anda" if ev in anda else "cruza" if ev in cruza else "fica"
        assert e.mov == esperado, ev
    assert mov(Evento.AVIAO) == "fica"           # o avião voa, ele fica


def test_contexto_sem_ocioso_e_infinito():
    assert ctx().ocioso_s == float("inf")


def _so_micro_no_lugar(ev):
    assert ev, "ele congelou: nenhum micro"
    assert all(categoria(e) == Categoria.MICRO for _, e in ev), ev
    assert all(mov(e) == "fica" for _, e in ev), ev


def test_em_foco_teclado_so_micro_no_lugar():
    """Digitando (ocioso do Windows baixo) com o mouse parado: nada de ato, pensamento nem
    deslocamento, mas ele segue vivo."""
    for semente in (1, 2, 3):
        d = Diretor(random.Random(semente))
        _so_micro_no_lugar(simular(d, 3600, ctx(mouse_parado_s=60.0, ocioso_s=2.0)))


def test_em_foco_so_mouse_sem_leitura_do_windows():
    for semente in (1, 2, 3):
        d = Diretor(random.Random(semente))
        _so_micro_no_lugar(simular(d, 3600, ctx(mouse_parado_s=2.0)))


def test_na_pausa_saem_atos_dentro_do_orcamento():
    for agit in ("calmo", "normal", "agitado"):
        for semente in (1, 2, 3):
            d = Diretor(random.Random(semente))
            ev = [e for _, e in simular(d, 3600, ctx(agitacao=agit, mouse_parado_s=60.0, ocioso_s=60.0))]
            assert any(categoria(e) == Categoria.ATO for e in ev), (agit, semente)
            for m in ("anda", "cruza"):
                n = sum(mov(e) == m for e in ev)
                assert n <= ORCAMENTO_HORA[m][agit], (agit, semente, m, n)


def test_micro_segue_a_agitacao():
    n = {}
    for agit in ("calmo", "normal", "agitado"):
        d = Diretor(random.Random(5))
        n[agit] = sum(categoria(e) == Categoria.MICRO
                      for _, e in simular(d, 3600, ctx(agitacao=agit, ocioso_s=60.0)))
    assert n["calmo"] < n["normal"] < n["agitado"], n


def test_orcamento_esgotado_nao_trava_o_diretor():
    d = Diretor(random.Random(6))
    for m in ("anda", "cruza"):
        for _ in range(ORCAMENTO_HORA[m]["agitado"]):
            d.orcamento.gastar(m, 0.0)
    ev = [e for _, e in simular(d, 1800, ctx(ocioso_s=60.0), t0=1.0)]
    assert any(categoria(e) == Categoria.ATO for e in ev)
    assert all(mov(e) == "fica" for e in ev), ev


def test_ato_que_desloca_gasta_o_orcamento():
    d = Diretor(random.Random(7))
    ev = [e for _, e in simular(d, 3600, ctx(ocioso_s=60.0))]
    for m in ("anda", "cruza"):
        assert ORCAMENTO_HORA[m]["normal"] - d.orcamento.restante(m, 3599.0, "normal") == \
            sum(mov(e) == m for e in ev)


def test_em_foco_os_pesos_dos_micros_valem():
    """Em foco sobram 7 micros no lugar; com o histórico dos 6 últimos o sorteio virava rodízio
    e o tique (peso 4) saía tanto quanto olhar em volta (peso 30)."""
    from collections import Counter
    for semente in (1, 2, 3):
        d = Diretor(random.Random(semente))
        ev = [e for _, e in simular(d, 3600, ctx(mouse_parado_s=60.0, ocioso_s=2.0))]
        n = Counter(ev)
        assert n[Evento.OLHAR_EM_VOLTA] >= 3 * n[Evento.TIQUE], (semente, n)
        assert n[Evento.TIQUE] <= 0.10 * len(ev), (semente, n)
        assert all(a != b for a, b in zip(ev, ev[1:])), semente      # nunca o mesmo seguido


def test_pista_nunca_sai_no_sorteio():
    """A pista saiu do catálogo: só vem na segunda entrega do skate (comportamento)."""
    from blip_desktop.cenas import CENAS
    d = Diretor(random.Random(4))
    ev = simular(d, 10 * 3600, ctx(permitidos=frozenset(CENAS)), passo=2.0)
    assert ev and Evento.PISTA not in {e for _, e in ev}


def test_olhar_item_sem_item_perto_nao_muda_o_sorteio(monkeypatch):
    """Sem item perto, o OLHAR_ITEM fica fora dos permitidos: com a mesma semente, 2 h de diretor
    dão a mesma sequência com e sem a entrada nova no catálogo (em foco e na pausa)."""
    import blip_desktop.diretor as dm
    sem_item = TODOS - {Evento.OLHAR_ITEM}
    velho = tuple(e for e in dm.CATALOGO if e.ev != Evento.OLHAR_ITEM)
    assert len(velho) == len(dm.CATALOGO) - 1
    for semente in (1, 2, 3):
        for ocioso in (2.0, 60.0):
            c = ctx(permitidos=sem_item, ocioso_s=ocioso)
            com = simular(Diretor(random.Random(semente)), 7200, c)
            with monkeypatch.context() as mp:
                mp.setattr(dm, "CATALOGO", velho)
                sem = simular(Diretor(random.Random(semente)), 7200, c)
            assert com == sem, (semente, ocioso)


def test_olhar_item_e_micro_no_lugar_de_peso_baixo():
    e = _ENTRADA[Evento.OLHAR_ITEM]
    assert e.cat == Categoria.MICRO and e.mov == "fica" and e.grupo == "olhar"
    assert 4 <= e.peso <= 6


# ------------------------------------------------------------ viés (fase.py)
def test_sem_vies_o_contexto_vem_vazio():
    assert ctx().vies == {}


def test_vies_puxa_o_sorteio():
    from collections import Counter
    n0, n1 = Counter(), Counter()
    for semente in (1, 2, 3):
        n0.update(e for _, e in simular(Diretor(random.Random(semente)), 3600, ctx(ocioso_s=60.0)))
        n1.update(e for _, e in simular(Diretor(random.Random(semente)), 3600,
                                         ctx(ocioso_s=60.0, vies={"rosto": 4.0})))
    # o grupo nunca sai duas vezes seguidas (anti-repetição): o viés puxa, mas não domina
    rosto = {e.ev for e in _ENTRADA.values() if e.grupo == "rosto"}
    assert sum(n1[e] for e in rosto) > 1.3 * sum(n0[e] for e in rosto), (n0, n1)


def test_vies_do_evento_vence_o_do_grupo():
    from collections import Counter
    n = Counter()
    for semente in (1, 2, 3):
        n.update(e for _, e in simular(Diretor(random.Random(semente)), 3600,
                                        ctx(ocioso_s=60.0, vies={"rosto": 4.0, Evento.BOCEJO: 0.01})))
    assert n[Evento.BOCEJO] <= 1 and n[Evento.PENSAR] > 0, n


def test_vies_nao_contorna_o_que_esta_barrado():
    """Viés enorme no que não pode: fora dos permitidos, sem janela, orçamento de movimento
    esgotado. Continua barrado."""
    vies = {Evento.LIVRO: 1000.0, Evento.SENTAR_JANELA: 1000.0, "voo": 1000.0, "tela": 1000.0,
            Evento.BOLA: 1000.0, Evento.PASSEAR: 1000.0}
    d = Diretor(random.Random(6))
    for m in ("anda", "cruza"):
        for _ in range(ORCAMENTO_HORA[m]["agitado"]):
            d.orcamento.gastar(m, 0.0)
    ev = [e for _, e in simular(d, 1800, ctx(ocioso_s=60.0, tem_janela=False, vies=vies,
                                             permitidos=TODOS - {Evento.LIVRO}), t0=1.0)]
    assert any(categoria(e) == Categoria.ATO for e in ev)
    assert Evento.LIVRO not in ev and Evento.SENTAR_JANELA not in ev
    assert all(mov(e) == "fica" for e in ev), ev


def test_vies_nao_mexe_na_cota_nem_no_ritmo_dos_atos():
    """Mesma semente: os atos saem nos mesmos instantes com e sem viés (o viés só troca *qual*)."""
    for agit in ("calmo", "normal", "agitado"):
        sem = [t for t, e in simular(Diretor(random.Random(2)), 3600, ctx(agitacao=agit))
               if categoria(e) == Categoria.ATO]
        com = [t for t, e in simular(Diretor(random.Random(2)), 3600,
                                     ctx(agitacao=agit, vies={Evento.LIVRO: 50.0, "adereco": 20.0,
                                                              "gesto": 10.0, "olhar": 0.1}))
               if categoria(e) == Categoria.ATO]
        assert sem == com, agit


def test_vies_em_foco_nao_solta_o_que_desloca():
    _so_micro_no_lugar(simular(Diretor(random.Random(1)), 3600,
                               ctx(ocioso_s=2.0, vies={Evento.PASSEAR: 1000.0, "voo": 1000.0})))


def test_o_que_a_fase_puxa_forte_escapa_dos_6_ultimos():
    """Na pausa, um evento sozinho sai no máximo 1 a cada 7 (fora dos 6 últimos); puxado ×2 ou
    mais pela fase, ele escapa (como o bocejo da noite), mas nunca sai duas vezes seguidas."""
    def parte(vies):
        ev = [e for _, e in simular(Diretor(random.Random(8)), 3 * 3600, ctx(ocioso_s=60.0, vies=vies))
              if categoria(e) == Categoria.MICRO]
        assert all(a != b for a, b in zip(ev, ev[1:]))
        return ev.count(Evento.OLHAR_EM_VOLTA) / len(ev)

    assert parte({}) <= 1 / 7
    assert parte({Evento.OLHAR_EM_VOLTA: 1.9}) <= 1 / 7
    assert parte({Evento.OLHAR_EM_VOLTA: 3.0}) > 1.5 / 7
