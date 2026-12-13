"""Leitura dos adereços (V10 da análise): eles têm que ler sobre fundo claro e escuro.

Régua, não juiz: a folha `ferramentas/folha.py pecas` é quem decide.
"""
import math

import pytest
from PySide6.QtGui import QColor, QImage, QPainter
from PySide6.QtWidgets import QApplication

from blip_desktop.aderecos import BALAO_R, BOLA_R, CAUDA_SEG, PIPA_ALTO
from blip_desktop.desenho_aderecos import desenhar_adereco

U = 64 / 26


@pytest.fixture(scope="module", autouse=True)
def qapp():
    return QApplication.instance() or QApplication([])


def _pinta(nome, estado, u, w, h, ox, oy, fundo=(255, 255, 255)):
    img = QImage(w, h, QImage.Format.Format_ARGB32)
    img.fill(QColor(*fundo))
    p = QPainter(img)
    p.translate(ox, oy)
    desenhar_adereco(p, nome, u, estado)
    p.end()
    return img


def _lum(c: QColor) -> float:
    return 0.299 * c.red() + 0.587 * c.green() + 0.114 * c.blue()


def _mais_escuro(img, x0, x1, y0, y1) -> float:
    return min(_lum(img.pixelColor(x, y)) for x in range(int(x0), int(x1) + 1)
               for y in range(int(y0), int(y1) + 1))


def test_fio_do_balao_le_no_branco():
    """O barbante claro sumia no branco: precisa de uma borda escura."""
    img = _pinta("balao", {"t": 0.0}, U, 120, 160, 60, 40)
    ry = BALAO_R * 1.15
    y0, y1 = 40 + (ry + 2.0) * U, 40 + (ry + 5.0) * U        # abaixo do nó, só o barbante
    assert _mais_escuro(img, 50, 70, y0, y1) < 160


def test_fio_da_pipa_le_no_branco():
    u = 5.0
    img = _pinta("pipa", {"t": 0.0}, u, 120, 160, 60, 40)
    # entre o laço do 1º ponto da cauda e o do 3º: só a linha
    ya = PIPA_ALTO + CAUDA_SEG * 1 * 0.6 + 0.8
    yb = PIPA_ALTO + CAUDA_SEG * 3 * 0.6 - 0.9
    assert _mais_escuro(img, 60 - 1.0 * u, 60 + 1.6 * u, 40 + ya * u, 40 + yb * u) < 160


@pytest.mark.parametrize("angulo", [0.0, math.pi / 2, 0.7])
def test_bola_sem_faixa_reta(angulo):
    """A faixa branca reta de lado a lado lia como placa de "proibido"."""
    u = 10.0
    img = _pinta("bola", {"angulo": angulo}, u, 100, 100, 50, 50, fundo=(40, 40, 40))
    pontos = [(50 + math.cos(angulo) * s * u, 50 + math.sin(angulo) * s * u)
              for s in [BOLA_R * (k / 20 - 1) * 0.8 for k in range(41)]]
    brancos = sum(1 for x, y in pontos
                  if min(img.pixelColor(int(x), int(y)).getRgb()[:3]) > 215)
    assert brancos / len(pontos) < 0.25


@pytest.mark.parametrize("fundo, claro", [((32, 32, 32), True), ((255, 255, 255), False)])
def test_aro_da_lupa_le_no_claro_e_no_escuro(fundo, claro):
    """O aro escuro sumia no escuro: aro claro com contorno escuro lê nos dois."""
    from blip_desktop.desenho_aderecos import TAMANHO
    dx, dy = -5.6 / 1.1, -5.8 / 1.1                    # a lente, como no estado padrão
    img = _pinta("lupa", {}, 6.0, 140, 140, 100, 100, fundo=fundo)
    u = 6.0 * TAMANHO["lupa"]                          # o desenho da lupa vem ampliado
    r = 5.2
    for ang in (0.3, 1.9, 3.5, 5.0):                   # longe do cabo
        lums = [_lum(img.pixelColor(int(100 + (dx + math.cos(ang) * rr) * u),
                                    int(100 + (dy + math.sin(ang) * rr) * u)))
                for rr in [r - 1.2 + 0.1 * k for k in range(25)]]
        if claro:
            assert max(lums) > 150, (ang, lums)        # o aro claro aparece no escuro
        else:
            assert min(lums) < 90, (ang, lums)         # o contorno escuro aparece no branco


def test_vapor_do_cafe_aparece_no_branco():
    from blip_desktop.desenho_aderecos import TAMANHO
    u = 6.0 * TAMANHO["cafe"]                          # o desenho do café vem ampliado
    menor = 255.0
    for t in (0.2, 0.5, 0.9):
        img = _pinta("cafe", {"vapor": 1.0, "t": t}, 6.0, 160, 160, 110, 120)
        # acima da caneca (topo em y = -2,4, mais o contorno): só o vapor
        menor = min(menor, _mais_escuro(img, 110 - 5.4 * u, 110 - 1.4 * u, 120 - 7.0 * u, 120 - 2.9 * u))
    assert menor < 205


def test_formas_fixas_dos_aderecos_montadas_uma_vez():
    from blip_desktop import desenho_aderecos as da
    nomes = ("bola", "cafe", "lanche", "balao", "skate", "pipa", "pista")
    for nome in nomes:
        _pinta(nome, {"t": 0.3}, U, 80, 80, 40, 40)
    ids = {k: id(v) for k, v in da._FIXAS.items()}
    assert {"bola", "caneca", "lanche", "balao", "skate", "laco", "pista_caixa"} <= set(ids)
    for nome in nomes:
        _pinta(nome, {"t": 0.6}, U, 80, 80, 40, 40)
    assert {k: id(v) for k, v in da._FIXAS.items()} == ids


def test_anel_do_estouro_aparece_no_branco():
    """O "pá" do balão (anel que abre) era branco puro: no fundo claro não existia."""
    u = 8.0
    img = _pinta("balao", {"estouro": 0.02}, u, 80, 80, 40, 40)
    escuros = 0
    for k in range(72):                      # o anel (raio 2,2 u), fora do miolo de confete
        a = 2 * math.pi * k / 72
        for d in (2.3, 2.45):
            c = img.pixelColor(int(40 + math.cos(a) * d * u), int(40 + math.sin(a) * d * u))
            escuros += _lum(c) < 215
    assert escuros > 72


def _eh_papel(c: QColor) -> bool:
    from blip_desktop.desenho_aderecos import COR_PAPEL
    return all(abs(getattr(c, k)() - v) < 12 for k, v in zip(("red", "green", "blue"), COR_PAPEL))


def _livro_na_mao(estado):
    from blip_desktop.desenho_aderecos import desenhar_na_mao
    u = 6.0
    img = QImage(220, 160, QImage.Format.Format_ARGB32)
    img.fill(QColor(255, 255, 255))
    p = QPainter(img)
    p.translate(110, 100)
    p.scale(u, u)
    desenhar_na_mao(p, "livro", estado, (0.0, 0.0))
    p.end()
    return img, u


def test_livro_aberto_na_mao_mostra_a_capa():
    """Ele lê o livro: as páginas ficam viradas para ele e quem olha a tela vê a capa (as duas
    metades da capa e a lombada), não as folhas com as linhas."""
    img, u = _livro_na_mao({"aberto": True, "pagina": 0.0})
    tam = 1.1                                            # TAMANHO["livro"]
    papel = 0
    for dx in (-4.0, -2.5, 2.5, 4.0):                    # o meio de cada metade, fora da lombada
        for dy in (-0.6, 0.6):
            x = 110 + dx * tam * u
            y = 100 + dy * tam * u                       # a pega fica na altura do meio do livro
            papel += _eh_papel(img.pixelColor(round(x), round(y)))
    assert papel == 0


def test_livro_aberto_na_mao_vira_a_pagina_por_cima():
    """Virando a página, ela aparece por cima da borda da capa (do lado de quem lê não dá para
    ver): o desenho muda em algum ponto acima do livro."""
    parado, _ = _livro_na_mao({"aberto": True, "pagina": 0.0})
    virando, _ = _livro_na_mao({"aberto": True, "pagina": 0.5})
    mudou = sum(parado.pixelColor(x, y) != virando.pixelColor(x, y)
                for x in range(0, 220, 2) for y in range(0, 100, 2))
    assert mudou > 0
