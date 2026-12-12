import random

import pytest

from blip_desktop.animacao import Animador, Gesto
from blip_desktop.rosto import Forma, Humor, MAO_REPOUSO_DX, MAO_REPOUSO_Y, CENTRO_X

DT = 1 / 60


def rodar(a, segundos, **kw):
    return [a.passo(DT, **kw) for _ in range(round(segundos / DT))]


def novo(h=Humor.NORMAL, seed=1):
    a = Animador(random.Random(seed))
    a.definir_ja(h)
    return a


def test_troca_de_humor_esconde_na_piscada():
    a = novo()
    rodar(a, 0.2)
    a.definir(Humor.FELIZ)
    qs = rodar(a, 4 * DT)
    assert qs[-1].rosto.olhos[0].forma == Forma.PILULA
    assert qs[-1].abertura < 1
    q = rodar(a, 0.2)[-1]
    assert q.rosto.olhos[0].forma == Forma.ARCO
    assert q.abertura > 0.95


def test_medidas_andam_por_mola():
    a = novo()
    a.definir(Humor.PEGO)
    q = a.passo(DT)
    assert q.rosto.olhos[0].w < 3.6
    q = rodar(a, 1.5)[-1]
    assert q.rosto.olhos[0].w == pytest.approx(3.6, abs=0.02)


def test_pisca_sozinho():
    a = novo()
    qs = rodar(a, 10)
    assert any(q.abertura < 0.3 and q.rosto.olhos[0].forma == Forma.PILULA for q in qs)


@pytest.mark.parametrize("h", [Humor.PEGO])
def test_humores_que_nao_piscam(h):
    a = novo(h)
    assert min(q.abertura for q in rodar(a, 20)) > 0.9


def test_olhar_segue_alvo():
    a = novo()
    a.seguir((1.0, 0.0))
    q = rodar(a, 1.0)[-1]
    assert q.olhar[0] > 0.9


def test_olhar_passeia_sem_alvo():
    a = novo()
    amostras = {round(q.olhar[0], 1) for q in rodar(a, 30)[::60]}
    assert len(amostras) >= 3


def test_respira():
    a = novo()
    bobs = [q.bob for q in rodar(a, 10)]
    assert 0.8 <= max(bobs) - min(bobs) <= 1.2          # menor que antes (1,6), mas se vê
    p = novo(Humor.PEGO)
    assert all(q.bob == 0 for q in rodar(p, 2))


def _picos(bobs):
    """Índices do fim de cada inspiração (bob mais alto = mais negativo)."""
    lo = min(bobs)
    return [i for i in range(1, len(bobs) - 1)
            if bobs[i] < bobs[i - 1] and bobs[i] <= bobs[i + 1] and bobs[i] < 0.5 * lo]


def test_respiracao_nao_e_periodica():
    a = novo(seed=4)
    bobs = [q.bob for q in rodar(a, 60)]
    picos = _picos(bobs)
    assert len(picos) >= 12
    iv = [(b - a_) * DT for a_, b in zip(picos, picos[1:])]
    media = sum(iv) / len(iv)
    desvio = (sum((x - media) ** 2 for x in iv) / len(iv)) ** 0.5
    assert desvio >= 0.3


def test_respiracao_segura():
    a = novo(seed=4)
    bobs = [q.bob for q in rodar(a, 60)]
    corrida, maior = 0, 0
    for x, y in zip(bobs, bobs[1:]):
        corrida = corrida + 1 if abs(y - x) < 0.01 else 0
        maior = max(maior, corrida)
    assert maior * DT >= 0.4


def test_respiracao_sem_tranco_nas_antenas():
    """A respiração não pode dar trancos de velocidade: a aceleração vira queda das antenas."""
    a = novo(seed=4)
    bobs = [q.bob for q in rodar(a, 30)]
    v = [(y - x) / DT for x, y in zip(bobs, bobs[1:])]
    assert max(abs(y - x) for x, y in zip(v, v[1:])) / DT < 40     # u/s²


def test_dormindo_respira_no_ciclo_do_sono():
    from blip_desktop.animacao import ZZZ_CICLO_S
    a = novo(Humor.DORMINDO, seed=4)
    bobs = [q.bob for q in rodar(a, 30)]
    picos = _picos(bobs)
    iv = [(b - a_) * DT for a_, b in zip(picos, picos[1:])]
    assert iv and all(x == pytest.approx(ZZZ_CICLO_S, abs=0.05) for x in iv[1:])


def test_led_quieto_em_repouso():
    a = novo()
    a.olhar_para(0.0, 0.0, segurar=99)
    leds = [q.led for q in rodar(a, 20)]
    assert max(leds) - min(leds) <= 0.05


def test_led_acende_ao_falar_e_volta():
    a = novo()
    rodar(a, 1)
    base = a.passo(DT).led
    a.silaba()
    assert a.passo(DT).led > 0.8
    assert rodar(a, 0.5)[-1].led == pytest.approx(base, abs=0.01)


def test_antenas_so_por_inercia():
    a = novo(seed=4)
    a.olhar_para(0.0, 0.0, segurar=99)                 # nada se mexe: nem o olhar
    qs = rodar(a, 30)[round(3 / DT):]
    assert max(abs(b) for q in qs for b in q.balanco) <= 1.5


def test_acel_do_corpo_mexe_antena():
    a, b = novo(), novo()
    rodar(a, 0.5); rodar(b, 0.5)
    qa = rodar(a, 0.1, acel=(0.0, -400.0)) + rodar(a, 0.3)
    qb = rodar(b, 0.4)
    media = lambda qs: sum(q.rosto.queda_e for q in qs) / len(qs)
    assert media(qa) > media(qb) + 0.05


def test_gesto_vence():
    a = novo()
    a.gesto(Gesto.ACENAR, 1.4)
    q = rodar(a, 0.6)[-1]
    assert q.maos[1][0] > 20
    q = rodar(a, 2.5)[-1]
    assert q.maos[1][0] == pytest.approx(CENTRO_X + MAO_REPOUSO_DX, abs=0.3)
    assert q.maos[1][1] == pytest.approx(MAO_REPOUSO_Y, abs=0.3)


def test_repouso():
    a = novo()
    assert any(a.em_repouso for _ in rodar_e_volta(a, 6))
    b = novo()
    assert not any(b.em_repouso for _ in rodar_e_volta(b, 6, andando=0.5))


def rodar_e_volta(a, segundos, **kw):
    for _ in range(round(segundos / DT)):
        a.passo(DT, **kw)
        yield a


def test_helice_gira():
    a = novo()
    a.helice = True
    qs = rodar(a, 0.5)
    assert qs[-1].helice > qs[0].helice > 0
    a.helice = False
    assert rodar(a, 0.1)[-1].helice == 0


def test_silaba_aperta_olho_e_acende_led():
    a = novo(Humor.ENTEDIADO)      # LED fixo em 0,1
    rodar(a, 1)
    a.silaba()
    q = a.passo(DT)
    assert q.led > 0.8 and q.abertura < 0.95 and q.falando


def test_corar_e_cor_do_coracao():
    a = novo(Humor.CORACAO)
    assert a.passo(DT).cor_olhos == (255, 86, 150)
    a.corar = True
    assert a.passo(DT).corar


def test_indisposto_tem_olho_apagado_e_encantado_cora():
    from blip_desktop.animacao import COR_OLHOS, COR_OLHOS_INDISPOSTO
    assert novo(Humor.INDISPOSTO).passo(DT).cor_olhos == COR_OLHOS_INDISPOSTO != COR_OLHOS
    assert novo(Humor.ENCANTADO).passo(DT).corar and novo(Humor.BRILHO).passo(DT).corar
    assert not novo(Humor.NORMAL).passo(DT).corar


# ------------------------------------------------------------------ mãos e visor (V6)
def _na_frente_do_visor(x, y):
    """A mão (centro) cobre o visor e é desenhada por cima dele."""
    from blip_desktop.rosto import BORDA, CAB_BASE, CAB_L, CAB_Y, MAO_R
    x0 = CENTRO_X - CAB_L / 2 + BORDA - MAO_R + 0.3
    x1 = CENTRO_X + CAB_L / 2 - BORDA + MAO_R - 0.3
    return x0 < x < x1 and CAB_Y + BORDA < y < CAB_BASE - 1


def test_aceno_fora_do_visor_em_arco_largo():
    from blip_desktop.rosto import OLHO_Y
    a = novo()
    rodar(a, 0.5)
    a.gesto(Gesto.ACENAR, 1.4)
    qs = rodar(a, 1.4)
    assert not any(_na_frente_do_visor(*q.maos[1]) for q in qs)
    meio = [q.maos[1] for q in qs[round(0.5 / DT):round(1.3 / DT)]]
    assert all(x >= 25.5 and y < OLHO_Y for x, y in meio)
    xs = [x for x, _ in meio]
    assert max(xs) - min(xs) >= 3.0                      # amplitude ~1,8 u para cada lado


def test_aceno_antecipa_descendo():
    a = novo()
    rodar(a, 0.5)
    y0 = a.passo(DT).maos[1][1]
    a.gesto(Gesto.ACENAR, 1.4)
    ys = [q.maos[1][1] for q in rodar(a, 0.15)]
    assert max(ys) > y0 + 0.3                            # desce antes de subir


@pytest.mark.parametrize("g", [Gesto.ACENAR, Gesto.COMEMORAR, Gesto.DANCAR, Gesto.COCAR, Gesto.PENDURADO])
def test_gesto_nao_atravessa_o_visor(g):
    """Ida, gesto e volta: só ROSTO (tapar o rosto) e SEGREDO passam na frente de propósito."""
    a = novo()
    rodar(a, 0.5)
    a.gesto(g, 1.4)
    qs = rodar(a, 2.6)
    for q in qs:
        for x, y in q.maos:
            assert not _na_frente_do_visor(x, y), (g, round(q.t, 2), x, y)


def test_acenar_pede_cara_feliz():
    from blip_desktop.reacoes import reacao
    assert reacao("acenando").humor == Humor.FELIZ
