import dataclasses

from PySide6.QtGui import QColor, QGuiApplication, QImage, QPainter

from blip_desktop.comportamento import Estado, Pose
from blip_desktop.corpo import COR_CABECA, COR_OLHOS, COR_ROSA, COR_VISOR, desenhar_blip

_app = QGuiApplication.instance() or QGuiApplication([])
LADO = 104
U = LADO / 26


def pose(**kw):
    base = Pose(Estado.OCIOSO, 0, 0, (0.0, 0.0), "normal", 0, False, None)
    return dataclasses.replace(base, **kw)


def render(p, t=0.0):
    img = QImage(LADO, LADO, QImage.Format.Format_ARGB32)
    img.fill(0)
    qp = QPainter(img)
    desenhar_blip(qp, p, LADO, t)
    qp.end()
    return img


def perto(c, ref, tol=12):
    return all(abs(a - b) <= tol for a, b in zip((c.red(), c.green(), c.blue()), ref))


def pixels(img, pred):
    return [(x, y) for y in range(img.height()) for x in range(img.width())
            if pred(QColor(img.pixelColor(x, y)), x, y)]


def olhos(img):
    # só dentro do visor (evita os LEDs das antenas)
    return pixels(img, lambda c, x, y: c.alpha() == 255 and perto(c, COR_OLHOS, 6)
                  and 9 * U < y < 22 * U)


def test_fundo_transparente():
    assert QColor(render(pose()).pixelColor(0, 0)).alpha() == 0


def test_visor_e_cabeca_pintados():
    img = render(pose())
    assert perto(QColor(img.pixelColor(int(13 * U), int(15.5 * U))), COR_VISOR)
    assert perto(QColor(img.pixelColor(int(2.4 * U), int(15 * U))), COR_CABECA)


def test_olhar_desloca_os_olhos():
    d = olhos(render(pose(olhar=(1.0, 0.0))))
    e = olhos(render(pose(olhar=(-1.0, 0.0))))
    assert d and e
    assert sum(x for x, _ in d) / len(d) > sum(x for x, _ in e) / len(e)


def test_piscando_apaga_os_olhos():
    aberto = len(olhos(render(pose())))
    fechado = len(olhos(render(pose(piscando=True))))
    assert fechado < aberto * 0.5


def test_dormindo_desenha_olhos_curvos_e_zzz():
    normal, dorme = render(pose()), render(pose(humor="sonolento"))
    assert normal != dorme
    canto = lambda c, x, y: c.alpha() > 0 and x >= 22 * U and y <= 6 * U
    assert not pixels(normal, canto)
    assert pixels(dorme, canto)


def test_coracao_tem_rosa():
    assert pixels(render(pose(humor="coracao")), lambda c, x, y: c.alpha() == 255 and perto(c, COR_ROSA, 6))


def test_humores_todos_desenham_sem_erro():
    for h in ("normal", "feliz", "sonolento", "surpreso", "coracao"):
        assert olhos(render(pose(humor=h), t=1.3)) or h in ("coracao", "sonolento", "feliz")
