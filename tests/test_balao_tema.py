"""Balão legível: vidro leve no tema escuro do Windows, opaco e liso no claro (V4)."""
import math

import pytest
from PySide6.QtCore import QRect, QSize

from blip_desktop import balao as B
from blip_desktop import opcoes, sinais_win as S


def _lum(rgb):
    def lin(c):
        c /= 255
        return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4
    r, g, b = rgb
    return 0.2126 * lin(r) + 0.7152 * lin(g) + 0.0722 * lin(b)


def _contraste(a, b):
    la, lb = _lum(a), _lum(b)
    return (max(la, lb) + 0.05) / (min(la, lb) + 0.05)


def _sobre(frente, alfa, atras):
    return tuple(alfa * f + (1 - alfa) * t for f, t in zip(frente, atras))


# o pior fundo atrás de cada tema: branco atrás do vidro escuro, preto atrás do claro
PIOR = {"escuro": (255, 255, 255), "claro": (0, 0, 0)}


@pytest.mark.parametrize("tema", ["escuro", "claro"])
def test_texto_tem_contraste_no_pior_fundo(tema):
    pal = B.PALETAS[tema]
    fundo = _sobre(pal.fundo, pal.alfa, PIOR[tema])
    assert _contraste(pal.texto, fundo) >= 7
    assert _contraste(pal.pensa, fundo) >= 4.5


def test_material_por_tema():
    assert 0.85 <= B.PALETAS["escuro"].alfa <= 0.92          # vidro leve
    assert B.PALETAS["claro"].alfa >= 0.96                   # opaco
    assert B.PALETAS["escuro"].aro and not B.PALETAS["claro"].aro


def test_escolha_do_tema():
    assert opcoes.tema_balao("auto", True) == "claro"
    assert opcoes.tema_balao("auto", False) == "escuro"
    assert opcoes.tema_balao("auto", None) == "escuro"
    assert opcoes.tema_balao("claro", False) == "claro"
    assert opcoes.tema_balao("escuro", True) == "escuro"
    assert opcoes.tema_balao("roxo", True) == "claro"         # valor estranho: automático


def test_definir_tema_troca_a_paleta():
    try:
        B.definir_tema("claro")
        assert B.paleta() is B.PALETAS["claro"]
        B.definir_tema("xyz")                                 # desconhecido: fica o escuro
        assert B.paleta() is B.PALETAS["escuro"]
    finally:
        B.definir_tema("escuro")


def test_opcao_do_tema_esta_nas_opcoes():
    o = next(o for o in opcoes.OPCOES if o.campo == "tema_balao")
    assert o.escolhas == ("auto", "escuro", "claro")
    from blip_desktop import textos
    for chave in (o.texto, *(f"{o.texto}.{v}" for v in o.escolhas)):
        assert textos.t(chave) != chave, chave


@pytest.mark.parametrize("lado", [48, 64, 88])
def test_bico_nao_encosta_nas_antenas(lado):
    """Balão em cima: entre a ponta do bico e o topo do LED mais alto, 3 a 4,5 px."""
    from blip_desktop.corpo import CONTORNO_U, LED_R
    from blip_desktop.rosto import ANT_LEN, BASE_U, CAB_Y
    u = lado / 26
    cab = QRect(500, 500, round(22 * u), round((BASE_U - CAB_Y) * u))
    tam = QSize(160, 50)
    p = B.posicao_balao(cab, tam, QRect(0, 0, 1920, 1080), acima=B.acima_da_cabeca(cab))
    ponta = p.y() + tam.height() + B.BICO_COMPR
    led_topo = cab.top() - (ANT_LEN * math.cos(math.radians(18)) + LED_R + CONTORNO_U - 0.4) * u
    assert 3.0 <= led_topo - ponta <= 4.5


def test_acima_so_vale_em_cima():
    cab = QRect(500, 4, 56, 42)                                # sem lugar em cima: vai para baixo
    p = B.posicao_balao(cab, QSize(160, 50), QRect(0, 0, 1920, 1080), acima=20)
    assert p.y() == cab.bottom() + B.GAP + 1


# ------------------------------------------------------------ tema do Windows (só leitura)
class _Reg:
    HKEY_CURRENT_USER = "HKCU"

    def __init__(self, valores):
        self.valores, self.lidos = valores, []

    def OpenKey(self, raiz, caminho):
        if caminho not in self.valores:
            raise OSError(caminho)
        reg = self

        class Chave:
            def __enter__(self):
                return caminho

            def __exit__(self, *a):
                return False
        return Chave()

    def QueryValueEx(self, chave, nome):
        self.lidos.append((chave, nome))
        if nome not in self.valores[chave]:
            raise OSError(nome)
        return self.valores[chave][nome], 4


def test_tema_do_windows_le_so_um_valor():
    reg = _Reg({S.PERSONALIZE: {"AppsUseLightTheme": 1, "Outro": 7}})
    assert S.ler_tema_claro(reg) is True
    assert reg.lidos == [(S.PERSONALIZE, "AppsUseLightTheme")]
    assert S.ler_tema_claro(_Reg({S.PERSONALIZE: {"AppsUseLightTheme": 0}})) is False


def test_tema_do_windows_falhou_vira_none():
    assert S.ler_tema_claro(_Reg({})) is None
    assert S.ler_tema_claro(_Reg({S.PERSONALIZE: {}})) is None
    assert S.ler_tema_claro(_Reg({S.PERSONALIZE: {"AppsUseLightTheme": "x"}})) is None
