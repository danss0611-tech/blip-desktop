"""Falso erro, glitch e HAL saíram (diagnóstico Steam): no PC do trabalho um Blip fingindo
pane vira chamado para a TI, e o HAL é personagem de terceiros."""
import os

from blip_desktop.cenas import CENAS
from blip_desktop.diretor import CATALOGO, Evento
from blip_desktop.falas import carregar_falas
from blip_desktop.reacoes import _TABELA as REACOES
from blip_desktop.rosto import Humor

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FORA = ("GLITCH", "FALSO_ERRO", "HAL")


def test_eventos_fora_do_diretor_e_das_cenas():
    nomes = {e.name for e in Evento}
    assert not nomes & set(FORA)
    assert not {e.ev.name for e in CATALOGO} & set(FORA)
    assert not {e.name for e in CENAS} & set(FORA)


def test_cara_do_hal_fora():
    assert "HAL" not in {h.name for h in Humor}
    assert "hal" not in REACOES


def test_falas_sem_os_tres():
    falas = carregar_falas(os.path.join(RAIZ, "falas_desktop.md"))
    gatilhos = {f.gatilho for f in falas}
    assert not gatilhos & {"hal", "falso_erro", "glitch"}
    assert not any("[hal" in f.texto.lower() for f in falas)


# --- nada de alarme nem arco-íris (V8): vermelho piscando lê "falha", não "tonto" ---
import random  # noqa: E402

from PySide6.QtGui import QColor, QImage, QPainter  # noqa: E402

from blip_desktop.animacao import COR_OLHOS, Animador, Gesto  # noqa: E402
from blip_desktop.corpo import desenhar_blip  # noqa: E402

DT = 1 / 60


def _alarme(c: QColor) -> bool:
    return c.red() > 200 and c.green() < 110 and c.blue() < 110


def _render(q, lado=64) -> QImage:
    img = QImage(lado, lado * 2, QImage.Format.Format_ARGB32)
    img.fill(QColor(0, 0, 0, 0))
    p = QPainter(img)
    p.setRenderHint(QPainter.RenderHint.Antialiasing)
    p.translate(0, lado)
    desenhar_blip(p, q, lado)
    p.end()
    return img


def _vermelhos(img: QImage) -> int:
    return sum(_alarme(img.pixelColor(x, y)) for x in range(img.width()) for y in range(img.height()))


def _quadros(h: Humor, segundos: float, gesto: Gesto | None = None):
    a = Animador(random.Random(3))
    a.definir_ja(h)
    if gesto is not None:
        a.gesto(gesto, segundos + 1)
    return [a.passo(DT) for _ in range(int(segundos / DT))]


def test_nenhum_humor_desenha_vermelho_alarme():
    for h in Humor:
        qs = _quadros(h, 1.0)
        for q in (qs[20], qs[-1]):              # LED aceso e apagado (o erro piscava a 4 Hz)
            assert _vermelhos(_render(q)) == 0, h


def test_led_nao_pisca_rapido_em_humor_nenhum():
    janela = int(0.3 / DT)
    for h in Humor:
        leds = [q.led for q in _quadros(h, 5.0)]
        for i in range(len(leds)):
            trecho = leds[i:i + janela]
            assert max(trecho) - min(trecho) <= 0.5, h


def test_danca_nao_muda_o_matiz():
    qs = _quadros(Humor.FELIZ, 3.0, Gesto.DANCAR)
    assert {q.cor_olhos for q in qs} == {COR_OLHOS}
    assert max(q.led for q in qs) > 0.95          # sobe no tempo da batida


def test_bone_sem_x_vermelho():
    from dataclasses import replace
    q = replace(_quadros(Humor.NORMAL, 0.5)[-1], chapeu="bone_cutuque", antenas=0.0)
    img = _render(q, 88)

    def vermelho(c):
        return c.red() > 180 and c.green() < 130 and c.blue() < 130 and c.alpha() > 128
    assert sum(vermelho(img.pixelColor(x, y)) for x in range(88) for y in range(176)) == 0
