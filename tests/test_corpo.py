import dataclasses
import random

import pytest
from PySide6.QtGui import QColor, QGuiApplication, QImage, QPainter

from blip_desktop.animacao import Animador
from blip_desktop.corpo import COR_OLHOS, COR_ROSA, COR_VISOR, desenhar_blip
from blip_desktop.rosto import Humor

_app = QGuiApplication.instance() or QGuiApplication([])
LADO = 64


def quadro(h=Humor.NORMAL, **kw):
    a = Animador(random.Random(3))
    a.definir_ja(h)
    q = a.passo(1 / 60)
    q = dataclasses.replace(q, bob=0.0, **kw)
    return q


def render(q, lado=LADO):
    img = QImage(lado, lado, QImage.Format.Format_ARGB32)
    img.fill(0)
    p = QPainter(img)
    desenhar_blip(p, q, lado)
    p.end()
    return img


def perto(c: QColor, ref, tol=14):
    return c.alpha() > 200 and all(abs(a - b) <= tol for a, b in zip((c.red(), c.green(), c.blue()), ref))


def conta(img, ref, x0=0, x1=LADO, y0=0, y1=LADO, tol=14):
    return sum(perto(img.pixelColor(x, y), ref, tol) for x in range(x0, x1) for y in range(y0, y1))


def test_visor_no_centro():
    assert perto(render(quadro()).pixelColor(32, 40), COR_VISOR)


def test_olho_normal_tem_cor_dos_olhos():
    img = render(quadro())
    assert conta(img, COR_OLHOS, 8, 30, 28, 50) > 20
    assert conta(img, COR_OLHOS, 34, 56, 28, 50) > 20


def test_coracao_rosa():
    assert conta(render(quadro(Humor.CORACAO)), COR_ROSA, 8, 56, 28, 50) > 20


def test_piscando_quase_sem_olho():
    aberto = conta(render(quadro()), COR_OLHOS, 8, 56, 26, 52)
    fechado = conta(render(quadro(abertura=0.05)), COR_OLHOS, 8, 56, 26, 52)
    assert fechado < 0.15 * aberto


def test_suavizado():
    img = render(quadro())
    alfas = {img.pixelColor(x, y).alpha() for x in range(LADO) for y in range(LADO)}
    assert any(30 < a < 220 for a in alfas)


@pytest.mark.parametrize("h", list(Humor))
def test_todos_os_humores_desenham_sem_erro(h):
    for helice in (0.0, 2.0):
        img = render(quadro(h, helice=helice))
        assert conta(img, COR_VISOR, 10, 54, 28, 50) > 50


def test_carregando_rodinha_gira():
    a = Animador(random.Random(3))
    a.definir_ja(Humor.CARREGANDO)
    q1 = dataclasses.replace(a.passo(1 / 60), bob=0.0)
    for _ in range(12):
        a.passo(1 / 60)
    q2 = dataclasses.replace(a.passo(1 / 60), bob=0.0)
    assert q1.rosto.olhos[0].giro != q2.rosto.olhos[0].giro      # o giro chega ao quadro
    i1, i2 = render(q1), render(q2)
    assert conta(i1, COR_OLHOS, 22, 42, 28, 50) > 10               # uma rodinha só, no meio do visor
    assert conta(i1, COR_OLHOS, 8, 20, 28, 50) == 0                # onde ficam os olhos, nada
    assert conta(i1, COR_OLHOS, 44, 56, 28, 50) == 0
    difere = sum(i1.pixel(x, y) != i2.pixel(x, y) for x in range(8, 56) for y in range(28, 50))
    assert difere > 5                                              # e gira


def test_chapeu_aparece_acima_da_cabeca():
    sem, com = render(quadro()), render(quadro(chapeu="cone_ano_novo", antenas=0.0))
    topo = lambda img: min((y for y in range(LADO) for x in range(LADO) if img.pixelColor(x, y).alpha() > 200), default=LADO)
    assert topo(com) <= topo(sem)
    # id desconhecido não desenha nada: igual ao quadro sem chapéu
    assert render(quadro(chapeu="cartola")) == sem


def test_chapeu_na_mao():
    q = quadro(chapeu="touca", chapeu_lugar="mao")
    sem, com = render(quadro()), render(q)
    mx, my = q.maos[1]
    k = LADO / 26.0
    cx, cy = int(mx * k), int(my * k)

    def opacos(img):
        return {(x, y) for x in range(max(0, cx - 8), min(LADO, cx + 8))
                for y in range(max(0, cy - 8), min(LADO, cy + 8)) if img.pixelColor(x, y).alpha() > 200}
    assert len(opacos(com) - opacos(sem)) > 10


def test_antenas_zero_some_com_as_antenas():
    assert render(quadro(antenas=0.0)) != render(quadro())


# ---------------------------------------------------------------- silhueta e contraste (V1)
def _lum(r, g, b):
    """Luminância relativa (WCAG) de uma cor sRGB 0-255."""
    def lin(c):
        c /= 255
        return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4
    return 0.2126 * lin(r) + 0.7152 * lin(g) + 0.0722 * lin(b)


def _contraste(l1, l2):
    a, b = max(l1, l2), min(l1, l2)
    return (a + 0.05) / (b + 0.05)


def _sobre(q, fundo, lado=LADO):
    img = QImage(lado, lado, QImage.Format.Format_ARGB32)
    img.fill(QColor(*fundo))
    p = QPainter(img)
    desenhar_blip(p, q, lado)
    p.end()
    return img


def _lum_media(img, pontos):
    ls = [_lum(*(lambda c: (c.red(), c.green(), c.blue()))(img.pixelColor(x, y))) for x, y in pontos]
    assert ls, "nenhum pixel medido"
    return sum(ls) / len(ls)


def _anel_fora_da_cabeca(q, lado=LADO):
    """Pixels a até 1 px por fora do retângulo da cabeça, nos trechos retos (sem os cantos)."""
    from blip_desktop.corpo import _geo_cabeca
    from blip_desktop.rosto import CAB_R
    u = lado / 26
    x, y, l, a, *_ = _geo_cabeca(q.rosto)
    x0, y0, x1, y1, r = x * u, (y + q.bob) * u, (x + l) * u, (y + a + q.bob) * u, CAB_R * u
    pts = []
    for py in range(lado):
        for px in range(lado):
            cx, cy = px + 0.5, py + 0.5
            if x0 + r <= cx <= x1 - r and (0 < y0 - cy <= 1 or 0 < cy - y1 <= 1):
                pts.append((px, py))
            elif y0 + r <= cy <= y1 - r and (0 < x0 - cx <= 1 or 0 < cx - x1 <= 1):
                pts.append((px, py))
    return pts


def _disco(cx, cy, raio):
    return [(px, py) for py in range(int(cy - raio) - 1, int(cy + raio) + 2)
            for px in range(int(cx - raio) - 1, int(cx + raio) + 2)
            if (px + 0.5 - cx) ** 2 + (py + 0.5 - cy) ** 2 <= raio ** 2]


BRANCO, ESCURO = (255, 255, 255), (32, 32, 32)


@pytest.mark.parametrize("lado", [48, 64])
def test_cabeca_tem_borda_no_branco(lado):
    q = quadro()
    img = _sobre(q, BRANCO, lado)
    l = _lum_media(img, _anel_fora_da_cabeca(q, lado))
    assert _contraste(l, _lum(*BRANCO)) >= 3


@pytest.mark.parametrize("led", [0.0, 0.1])
def test_pontas_das_antenas_aparecem_no_escuro(led):
    from blip_desktop.corpo import ponta_antena
    q = quadro(led=led)
    img = _sobre(q, ESCURO)
    u = LADO / 26
    for s in (-1, 1):
        t = ponta_antena(q, s)
        l = _lum_media(img, _disco(t.x() * u, t.y() * u, 1.0 * u))
        assert _contraste(l, _lum(*ESCURO)) >= 3, (s, led)


def test_maos_em_repouso_aparecem_no_escuro():
    from blip_desktop.rosto import BASE_U, CAB_BASE
    q = quadro()
    img = _sobre(q, ESCURO)
    u = LADO / 26
    for mx, my in q.maos:
        assert my >= CAB_BASE - 1                       # em repouso: só a ponta espia
        pts = [(px, py) for px in range(int((mx - 0.8) * u), int((mx + 0.8) * u) + 1)
               for py in range(int((CAB_BASE + 0.7) * u), int((BASE_U - 0.4) * u))]
        l = _lum_media(img, pts)
        assert _contraste(l, _lum(*ESCURO)) >= 3


def test_rubor_e_bochecha_nao_boca():
    """As bochechas ficam por fora dos olhos e são mais altas que uma barra (V11)."""
    from blip_desktop.corpo import COR_VISOR, _misturar
    rubor = _misturar(COR_ROSA, COR_VISOR, 150 / 255)
    img = render(quadro(Humor.CORACAO))
    faixa = range(int(0.72 * LADO), int(0.92 * LADO))          # abaixo dos olhos (corações e LED fora)
    pts = [(x, y) for x in range(LADO) for y in faixa if perto(img.pixelColor(x, y), rubor, 18)]
    assert pts
    for lado in (lambda x: x < LADO / 2, lambda x: x >= LADO / 2):
        ys = [y for x, y in pts if lado(x)]
        assert ys and max(ys) - min(ys) >= 3                  # elipse, não barra fina
    assert all(abs(x + 0.5 - LADO / 2) > 12 for x, _ in pts)   # por fora, longe do meio


def _sombra_px(q, lado=LADO):
    """Pixels que mudam quando ele está no chão (a sombra), contra o mesmo quadro no ar."""
    a, b = render(dataclasses.replace(q, no_chao=True), lado), render(dataclasses.replace(q, no_chao=False), lado)
    px = [(x, y) for x in range(lado) for y in range(lado) if a.pixelColor(x, y) != b.pixelColor(x, y)]
    so = [(x, y) for x, y in px if b.pixelColor(x, y).alpha() == 0]      # só sombra, sem mão por cima
    return px, [a.pixelColor(x, y).alpha() for x, y in so]


def test_sombra_de_contato_no_chao():
    from blip_desktop.rosto import BASE_U
    px, alfas = _sombra_px(quadro())
    assert len(px) >= 30
    u = LADO / 26
    assert all(y + 1 >= (BASE_U - 1.2) * u for _, y in px)      # nos pés, logo acima do chão
    assert max(y for _, y in px) < LADO                        # cabe no quadro de 26 u
    assert alfas and max(alfas) <= 50                          # sutil: ~0,16 de preto


def test_sombra_encolhe_no_pulo_e_some_voando():
    """Medida na sombra sozinha: as mãos em repouso cobrem parte dela no chão."""
    from blip_desktop.animacao import PULO_U
    from blip_desktop.corpo import _sombra_contato

    def area(bob):
        img = QImage(LADO, LADO, QImage.Format.Format_ARGB32)
        img.fill(0)
        p = QPainter(img)
        p.scale(LADO / 26, LADO / 26)
        _sombra_contato(p, bob, 1.0)
        p.end()
        return sum(img.pixelColor(x, y).alpha() for x in range(LADO) for y in range(LADO))
    assert 0 < area(-PULO_U) < 0.8 * area(0.0)
    assert _sombra_px(quadro(helice=1.0))[0] == []


def test_respirar_nao_mexe_na_sombra():
    from blip_desktop.animacao import RESPIRA_U
    from blip_desktop.corpo import _sombra_contato

    def so_sombra(bob):
        img = QImage(LADO, LADO, QImage.Format.Format_ARGB32)
        img.fill(0)
        p = QPainter(img)
        p.scale(LADO / 26, LADO / 26)
        _sombra_contato(p, bob, 1.0)
        p.end()
        return img
    assert so_sombra(-RESPIRA_U) == so_sombra(RESPIRA_U) == so_sombra(0.0)   # nada pulsando


# ------------------------------------------------------------------ mãos (V6)
def test_mao_grande_e_pe_na_linha_da_base():
    """Mão de ~2 u (lê como patinha, não como rodinha) e a ponta dela é a linha dos pés."""
    from blip_desktop.rosto import BASE_U, CAB_BASE, MAO_R, MAO_REPOUSO_Y
    assert MAO_R >= 2.0
    assert MAO_REPOUSO_Y + MAO_R == pytest.approx(BASE_U)
    assert 0.4 <= (BASE_U - CAB_BASE) / (2 * MAO_R) <= 0.6       # metade atrás da base da cabeça


def test_mao_clara_com_contorno():
    """A mão é mais clara que as hastes das antenas (perto do aro) e tem o contorno do estilo."""
    from blip_desktop.corpo import COR_CABECA, COR_MAO, COR_MEMBROS
    from blip_desktop.estilo import COR_CONTORNO
    from blip_desktop.rosto import BASE_U, CAB_BASE
    assert _lum(*COR_MEMBROS) < _lum(*COR_MAO) <= _lum(*COR_CABECA)
    lado = 128
    q = quadro()
    img = _sobre(q, (255, 255, 255), lado)
    u = lado / 26
    mx, _ = q.maos[1]
    meio = img.pixelColor(int(mx * u), int((CAB_BASE + BASE_U) / 2 * u))
    assert all(abs(a - b) <= 10 for a, b in zip((meio.red(), meio.green(), meio.blue()), COR_MAO))
    borda = min(_lum(*img.pixelColor(int(mx * u), y).getRgb()[:3]) for y in range(int((BASE_U - 0.5) * u),
                                                                                 int((BASE_U + 0.6) * u)))
    assert borda < _lum(*COR_CONTORNO) + 0.1


# ---------------------------------------------------------------- girado no próprio eixo
def _render_grande(q, lado=LADO):
    """O quadro com folga em volta (girado, ele sai do quadro de 26 u)."""
    img = QImage(lado * 2, lado * 2, QImage.Format.Format_ARGB32)
    img.fill(0)
    p = QPainter(img)
    p.translate(lado / 2, lado / 2)
    desenhar_blip(p, q, lado)
    p.end()
    return img


def _cor_led_em(img, lado, ux, uy):
    from blip_desktop.corpo import COR_LED_APAGADO
    x, y = round(lado / 2 + ux * lado / 26), round(lado / 2 + uy * lado / 26)
    return any(perto(img.pixelColor(x + dx, y + dy), COR_LED_APAGADO, 30) or
               perto(img.pixelColor(x + dx, y + dy), COR_OLHOS, 30)
               for dx in (-1, 0, 1) for dy in (-1, 0, 1))


def test_de_ponta_cabeca_as_antenas_ficam_embaixo():
    import math
    from blip_desktop.giro import do_quadro
    from blip_desktop.rosto import ponta_antena_u
    q = quadro(led=0.0)
    em_pe = _render_grande(q)
    virado = _render_grande(dataclasses.replace(q, angulo=math.pi))
    ux, uy = ponta_antena_u(q.rosto, q.balanco[0], -1)
    assert _cor_led_em(em_pe, LADO, ux, uy)
    vx, vy = do_quadro(ux, uy, math.pi)
    assert vy > 25 and _cor_led_em(virado, LADO, vx, vy)        # a antena embaixo do quadro


def test_antena_segurada_vai_ate_a_mao():
    q = quadro(led=0.0)
    alvo = (2.0, -4.0)                                            # longe da ponta de sempre
    img = _render_grande(dataclasses.replace(q, presa=("antena", -1, *alvo)))
    assert _cor_led_em(img, LADO, *alvo)
    assert not _cor_led_em(_render_grande(q), LADO, *alvo)


def test_sombra_deitado_fica_no_chao():
    import math
    from blip_desktop.giro import CENTRO, fundo
    q = quadro(no_chao=True)
    chao = CENTRO[1] + fundo(math.pi / 2, 1.0)                    # deitado de lado, encostado
    sem = _render_grande(dataclasses.replace(q, angulo=math.pi / 2, no_chao=False))
    com = _render_grande(dataclasses.replace(q, angulo=math.pi / 2, chao_u=chao))
    y = round(LADO / 2 + (chao - 0.6) * LADO / 26)
    assert any(com.pixelColor(x, y) != sem.pixelColor(x, y) for x in range(0, LADO * 2))
