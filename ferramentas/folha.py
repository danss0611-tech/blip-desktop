"""Folha de conferência do Blip (fora dos testes).

  python ferramentas/folha.py caras SAIDA.png       todas as caras, em 64 e 128 px
  python ferramentas/folha.py gif SAIDA.gif [ROTEIRO]   animação de um roteiro
Roteiros: troca (passa por vários humores), efeitos, sono.
"""
from __future__ import annotations

import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if sys.platform != "win32":
    os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from PySide6.QtCore import QRectF, Qt  # noqa: E402
from PySide6.QtGui import QColor, QFont, QGuiApplication, QImage, QPainter  # noqa: E402

from blip_desktop.animacao import Animador, Gesto  # noqa: E402
from blip_desktop.corpo import desenhar_blip  # noqa: E402
from blip_desktop.rosto import Efeito, Humor  # noqa: E402

FUNDO = QColor(34, 38, 46)


def caras(saida: str) -> None:
    humores = list(Humor)
    col, cel = 9, 150
    lin = (len(humores) + col - 1) // col
    img = QImage(col * cel, lin * cel, QImage.Format.Format_ARGB32)
    img.fill(FUNDO)
    p = QPainter(img)
    p.setRenderHint(QPainter.RenderHint.Antialiasing)
    for i, h in enumerate(humores):
        a = Animador(random.Random(2))
        a.definir_ja(h)
        for _ in range(40):
            q = a.passo(1 / 60)
        x, y = (i % col) * cel, (i // col) * cel
        p.save(); p.translate(x + 11, y + 22); desenhar_blip(p, q, 128); p.restore()
        p.save(); p.translate(x + 4, y + 4); desenhar_blip(p, q, 36); p.restore()
        p.setPen(QColor(200, 205, 215)); p.setFont(QFont("Segoe UI", 8))
        p.drawText(QRectF(x, y + cel - 16, cel, 14), Qt.AlignmentFlag.AlignCenter, h.name.lower())
    p.end()
    img.save(saida)


def _roteiro(nome: str):
    """Lista de (segundo, ação) aplicada num Animador."""
    if nome == "efeitos":
        return [(0.5, lambda a: a.efeito(Efeito.SUSTO)), (1.6, lambda a: a.efeito(Efeito.MENEIO)),
                (3.2, lambda a: a.efeito(Efeito.REVIRAR)), (5.0, lambda a: a.gesto(Gesto.ACENAR, 1.4)),
                (6.6, lambda a: a.pular())], 8.0
    if nome == "sono":
        return [(0.3, lambda a: a.definir(Humor.SONOLENTO)), (3.0, lambda a: a.definir(Humor.DORMINDO)),
                (8.0, lambda a: a.definir(Humor.NORMAL))], 10.0
    seq = [Humor.ATENTO, Humor.FELIZ, Humor.SURPRESO, Humor.BRAVO, Humor.CONFUSO,
           Humor.RECUSANDO, Humor.ORGULHOSO, Humor.CORACAO, Humor.NORMAL]
    return [(0.4 + i * 0.9, (lambda h: lambda a: a.definir(h))(h)) for i, h in enumerate(seq)], 9.0


def _quadros(nome: str, lado: int, fps: int):
    """Gera (t, QImage) do roteiro."""
    acoes, dur = _roteiro(nome)
    a = Animador(random.Random(5))
    n = int(dur * fps)
    passo = 1 / 60
    t = 0.0
    for i in range(n):
        for _ in range(60 // fps):
            t += passo
            for seg, f in [x for x in acoes if t - passo < x[0] <= t]:
                f(a)
            q = a.passo(passo)
        img = QImage(int(lado * 1.4), int(lado * 1.5), QImage.Format.Format_ARGB32)
        img.fill(FUNDO)
        p = QPainter(img)
        p.translate(lado * 0.2, lado * 0.4)
        desenhar_blip(p, q, lado)
        p.end()
        yield t, img


def _pil(img):
    from PIL import Image
    b = img.constBits().tobytes()
    return Image.frombuffer("RGBA", (img.width(), img.height()), b, "raw", "BGRA", 0, 1).convert("RGB")


def gif(saida: str, nome: str = "troca", lado: int = 128, fps: int = 30) -> None:
    quadros = [_pil(img) for _, img in _quadros(nome, lado, fps)]
    quadros[0].save(saida, save_all=True, append_images=quadros[1:], duration=int(1000 / fps), loop=0)


def tira(saida: str, nome: str, de: float, ate: float, lado: int = 96) -> None:
    """Quadros entre 'de' e 'ate' (s), lado a lado: para conferir a fluidez."""
    from PIL import Image
    imgs = [_pil(img) for t, img in _quadros(nome, lado, 60) if de <= t <= ate]
    col = 10
    w, h = imgs[0].size
    folha = Image.new("RGB", (w * col, h * ((len(imgs) + col - 1) // col)))
    for i, im in enumerate(imgs):
        folha.paste(im, ((i % col) * w, (i // col) * h))
    folha.save(saida)


if __name__ == "__main__":
    _app = QGuiApplication(sys.argv)
    if sys.argv[1] == "caras":
        caras(sys.argv[2])
    elif sys.argv[1] == "tira":
        tira(sys.argv[2], sys.argv[3], float(sys.argv[4]), float(sys.argv[5]))
    else:
        gif(sys.argv[2], sys.argv[3] if len(sys.argv) > 3 else "troca")
