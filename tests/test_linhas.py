from blip_desktop.linhas import Linha, curva, perto


def test_linha_perto_acha_o_traco_e_ignora_longe():
    l = Linha(1, 100, 500, 300, 200, 1.0, "blip")
    cx, cy = curva(l)
    meio = (0.25 * 100 + 0.5 * cx + 0.25 * 300, 0.25 * 500 + 0.5 * cy + 0.25 * 200)
    assert perto(l, *meio, 6) and not perto(l, 400, 500, 6)


def test_linha_pende_para_baixo():
    l = Linha(1, 100, 500, 300, 200, 1.0, "cursor")
    cx, cy = curva(l)
    assert cy > (500 + 200) / 2


def test_linha_de_pontas_iguais_nao_quebra():
    l = Linha(1, 100, 100, 100, 100, 1.0, "fade")
    assert perto(l, 100, 100, 1) and curva(l) == (100.0, 100.0)


# ------------------------------------------------------------------ LinhasPipa (o sistema)
from types import SimpleNamespace  # noqa: E402

from blip_desktop.linhas import LINHA_FADE_S, LinhasPipa  # noqa: E402


class PipaFalsa:
    def __init__(self, x=500.0, y=200.0, segura=(400.0, 900.0), ponta_solta=None):
        self.x, self.y, self.segura, self.ponta_solta = x, y, segura, ponta_solta
        self.soltou = 0

    def soltar_linha(self):
        self.soltou += 1
        self.segura = None


def solto(obj, sumindo=False):
    return SimpleNamespace(obj=obj, sumindo=sumindo)


def e_pipa(o):
    return isinstance(o, PipaFalsa)


def test_linha_nasce_para_pipa_segura_e_diz_quem_segura():
    lp = LinhasPipa()
    soltos = {1: solto(PipaFalsa()), 2: solto(object())}
    lp.passo(1 / 60, soltos, None, e_pipa)
    [l] = lp.copias()
    assert (l.x0, l.y0, l.x1, l.y1, l.dono) == (400.0, 900.0, 500.0, 200.0, "cursor")
    assert lp.tem(1) and not lp.tem(2) and lp.da_linha(l.id) == 1
    lp.passo(1 / 60, soltos, 1, e_pipa)
    assert lp.copias()[0].dono == "blip" and lp.copias()[0].id == l.id     # a mesma linha


def test_ponta_solta_e_linha_solta():
    lp = LinhasPipa()
    lp.passo(1 / 60, {1: solto(PipaFalsa(segura=None, ponta_solta=(10.0, 20.0)))}, None, e_pipa)
    assert lp.copias()[0].dono == "solta" and (lp.copias()[0].x0, lp.copias()[0].y0) == (10.0, 20.0)


def test_largada_vira_fade_e_some():
    lp = LinhasPipa()
    p = PipaFalsa()
    soltos = {1: solto(p)}
    lp.passo(1 / 60, soltos, None, e_pipa)
    p.segura = None
    lp.passo(1 / 60, soltos, None, e_pipa)
    assert not lp.tem(1) and [l.dono for l in lp.copias()] == ["fade"] and not lp.vazio
    lp.passo(LINHA_FADE_S + 0.01, soltos, None, e_pipa)
    assert lp.vazio and lp.copias() == []


def test_guardada_voando_solta_a_linha():
    lp = LinhasPipa()
    p = PipaFalsa()
    lp.passo(1 / 60, {1: solto(p)}, None, e_pipa)
    lp.passo(1 / 60, {1: solto(p, sumindo=True)}, None, e_pipa)
    assert p.soltou == 1 and not lp.tem(1)


def test_pipa_que_sumiu_leva_a_linha_para_o_fade():
    lp = LinhasPipa()
    lp.passo(1 / 60, {1: solto(PipaFalsa())}, None, e_pipa)
    lp.passo(1 / 60, {}, None, e_pipa)
    assert not lp.tem(1) and lp.copias()[0].dono == "fade"


def test_cortar_deixa_pedaco_no_fade_e_ponta_solta_no_corte():
    lp = LinhasPipa()
    lp.passo(1 / 60, {1: solto(PipaFalsa(x=400.0, y=100.0, segura=(400.0, 900.0)))}, 1, e_pipa)
    viva = lp.copias()[0]
    cx, cy = lp.cortar(1, 400.0, 500.0)
    assert abs(cx - 400.0) < 1.0 and 100.0 < cy < 900.0
    vivas = [l for l in lp.copias() if l.dono != "fade"]
    fade = [l for l in lp.copias() if l.dono == "fade"]
    assert vivas[0].id == viva.id and (vivas[0].x0, vivas[0].y0, vivas[0].dono) == (cx, cy, "solta")
    assert (fade[0].x0, fade[0].y0, fade[0].x1, fade[0].y1) == (400.0, 900.0, cx, cy)
    assert fade[0].id != viva.id


def test_agarrar_passa_a_linha_para_o_cursor():
    lp = LinhasPipa()
    lp.passo(1 / 60, {1: solto(PipaFalsa(segura=None, ponta_solta=(10.0, 20.0)))}, None, e_pipa)
    lp.agarrar(1, 30.0, 40.0)
    l = lp.copias()[0]
    assert (l.x0, l.y0, l.dono) == (30.0, 40.0, "cursor") and lp.dono(1) == "cursor"


def test_copias_nao_mexem_no_sistema():
    lp = LinhasPipa()
    lp.passo(1 / 60, {1: solto(PipaFalsa())}, None, e_pipa)
    lp.copias()[0].x0 = -1
    assert lp.copias()[0].x0 == 400.0
