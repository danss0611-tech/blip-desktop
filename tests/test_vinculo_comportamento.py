"""O vínculo no Comportamento: o dia de uso, o carinho e o item entregue somam afeto; a faixa
mexe só em números que já existem (o raio de atenção, o peso da fase brincalhão, a piscada
lenta). Nada aparece para a pessoa."""
import os
import random
from datetime import datetime

import pytest

from blip_desktop.comportamento import RAIO_ATENTO, Comportamento
from blip_desktop.falas import Banco, carregar_falas
from blip_desktop.memoria import Memoria
from blip_desktop.piscada import PiscadaLenta

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
AREA = (0, 0, 1920, 1040)
DT = 1 / 60
HOJE = datetime(2026, 12, 14, 10, 0)


@pytest.fixture(scope="module")
def falas():
    return carregar_falas(os.path.join(RAIZ, "falas_desktop.md"))


def ator(falas, afeto=None, seed=1):
    c = Comportamento(AREA, 64, Banco(falas, random.Random(seed)), random.Random(seed))
    dados = {"dias": 25}
    if afeto is not None:
        dados["afeto"] = afeto
    c.memoria = Memoria(dados)
    c.definir_agora(HOJE)
    c.diretor.tick = lambda agora, ctx: None
    rodar(c, 12.0)
    c.locutor.calar()
    return c


def rodar(c, s=1.0, mouse=None):
    for _ in range(round(s / DT)):
        c.tick(DT, mouse)


def test_o_dia_de_uso_soma_afeto(falas):
    c = ator(falas)                                    # 25 dias: migra para 50
    assert c.vinculo.afeto == 52
    assert c.memoria.valor("dia_ultimo_uso") == HOJE.toordinal()


def test_carinho_soma_afeto_ate_o_limite(falas):
    c = ator(falas)
    for _ in range(3):
        x, y, w, h = c.cabeca()
        x, y = x + w / 2, y + h / 2
        c.apertar(x, y)
        rodar(c, 0.8, (x, y))
        c.soltar_botao(x, y)
        rodar(c, 6.0)
    assert c.memoria.valor("carinhos") == 3
    assert c.vinculo.afeto == 52 + 2                   # no máximo 2 carinhos por dia


def test_o_vinculo_segue_a_memoria_trocada(falas):
    """O app troca a `Memoria` pela da config depois de criar o Comportamento."""
    c = ator(falas)
    c.memoria = Memoria({"afeto": 90})
    assert c.vinculo.afeto == 90 and c.vinculo.faixa == "apegado"


def _atento_a(c, fator):
    ox, oy = c._olhos()
    m = (ox + RAIO_ATENTO * c.k * fator, oy)
    c._atento_ate = 0.0
    rodar(c, 0.1, m)
    return c._t < c._atento_ate


@pytest.mark.parametrize("afeto, perto, longe", [
    (10, 0.65, 0.8),          # reservado: × 0,7
    (50, 0.95, 1.05),         # conhecido: o de sempre
    (80, 1.2, 1.3),           # apegado: × 1,25
])
def test_raio_de_atencao_pela_faixa(falas, afeto, perto, longe):
    c = ator(falas, afeto=afeto)
    assert _atento_a(c, perto)
    assert not _atento_a(c, longe)


def test_a_fase_recebe_o_afeto(falas):
    c = ator(falas, afeto=80)
    vistos = []
    passo = c.fase.passo
    c.fase.passo = lambda agora, hora, afeto: (vistos.append(afeto), passo(agora, hora, afeto))[1]
    rodar(c, 0.5)
    assert vistos and set(vistos) == {c.vinculo.afeto}


def test_piscada_lenta_mais_vezes_no_apegado():
    def contar(vezes):
        p = PiscadaLenta(random.Random(3))
        n, t = 0, 0.0
        for _ in range(round(3600 / 0.1)):
            t += 0.1
            n += p.passo(0.1, t, True, True, vezes)
        return n
    assert contar(1.6) > contar(1.0) * 1.2
