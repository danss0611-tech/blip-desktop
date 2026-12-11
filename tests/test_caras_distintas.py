"""Caras que se distinguem a 48 px (V2): cada par que se confundia difere pelo menos 60% do
que NORMAL difere de FELIZ, contando só o visor e as antenas (a cabeça inteira, de cima até a
base, sem as mãos). O olhar fica parado na altura de base do humor: com o sorteio, dois
humores iguais "diferiam" só porque olhavam para lados diferentes."""
import dataclasses
import random

import pytest
from PySide6.QtGui import QColor, QImage, QPainter

from blip_desktop.animacao import Animador
from blip_desktop.corpo import desenhar_blip
from blip_desktop.rosto import CAB_BASE, Humor, ritmo_olhar

LADO = 48
FUNDO = (34, 38, 46)
H = Humor

PARES = [
    (H.ENTEDIADO, H.SONOLENTO), (H.ENTEDIADO, H.INDISPOSTO), (H.SONOLENTO, H.INDISPOSTO),
    (H.SURPRESO, H.PEGO), (H.SURPRESO, H.ANIMADO), (H.PEGO, H.ANIMADO), (H.ANIMADO, H.ENCANTADO),
    (H.SURPRESO, H.ENCANTADO), (H.ORGULHOSO, H.RECUSANDO), (H.NORMAL, H.ATENTO), (H.TRISTE, H.BRAVO),
]
FUNDIDOS = [(H.BRILHO, H.ENCANTADO)]      # mesmo sentido: mesmo desenho, de propósito
INTERNOS = {H.PISCANDO, H.CARREGANDO}     # piscada e atualização: fora da régua


def _render(h):
    a = Animador(random.Random(2))
    a.definir_ja(h)
    a.olhar_para(0.0, ritmo_olhar(h).base_y, segurar=99)   # sem o sorteio do olhar: mede a cara
    for _ in range(40):
        q = a.passo(1 / 60)
    q = dataclasses.replace(q, bob=0.0)
    img = QImage(LADO, LADO, QImage.Format.Format_ARGB32)
    img.fill(QColor(*FUNDO))
    p = QPainter(img)
    desenhar_blip(p, q, LADO)
    p.end()
    return img


_cache = {}


def _lums(h):
    if h not in _cache:
        img = _render(h)
        fim = int((CAB_BASE + 0.3) * LADO / 26)
        _cache[h] = [(0.2126 * c.red() + 0.7152 * c.green() + 0.0722 * c.blue()) / 255
                     for y in range(fim) for x in range(LADO) for c in (img.pixelColor(x, y),)]
    return _cache[h]


def diferenca(a, b):
    la, lb = _lums(a), _lums(b)
    return sum(abs(x - y) > 0.15 for x, y in zip(la, lb)) / len(la)


def test_regua_e_visivel():
    assert diferenca(H.NORMAL, H.FELIZ) > 0.03


@pytest.mark.parametrize("a,b", PARES, ids=[f"{a.name}-{b.name}" for a, b in PARES])
def test_par_se_distingue(a, b):
    regua = diferenca(H.NORMAL, H.FELIZ)
    assert diferenca(a, b) >= 0.6 * regua, f"{diferenca(a, b) / regua:.2f} da régua"


@pytest.mark.parametrize("a,b", FUNDIDOS)
def test_fundidos_desenham_igual(a, b):
    assert diferenca(a, b) < 0.01


def test_lista_nao_usa_internos():
    assert not {h for par in PARES + FUNDIDOS for h in par} & INTERNOS
