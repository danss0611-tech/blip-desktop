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
    a.definir(Humor.SURPRESO)
    q = a.passo(DT)
    assert q.rosto.olhos[0].w < 3.6
    q = rodar(a, 1.5)[-1]
    assert q.rosto.olhos[0].w == pytest.approx(3.6, abs=0.02)


def test_pisca_sozinho():
    a = novo()
    qs = rodar(a, 10)
    assert any(q.abertura < 0.3 and q.rosto.olhos[0].forma == Forma.PILULA for q in qs)


@pytest.mark.parametrize("h", [Humor.PEGO, Humor.HAL])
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
    bobs = [q.bob for q in rodar(a, 4)]
    assert max(bobs) - min(bobs) == pytest.approx(1.6, abs=0.2)
    p = novo(Humor.PEGO)
    assert all(q.bob == 0 for q in rodar(p, 2))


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
