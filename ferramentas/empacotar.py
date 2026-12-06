"""Gera o executável do Blip Desktop com o PyInstaller.

  python ferramentas/empacotar.py

Sai em `dist/Blip/`: `Blip.exe`, a pasta `_internal/` (Python e Qt) e o
`falas_desktop.md` ao lado do .exe, que o dono pode editar como antes. Pasta
(e não um .exe único) porque abre na hora: o .exe único desempacota o Qt numa
pasta temporária toda vez que abre.
"""
from __future__ import annotations

import os
import random
import shutil
import sys

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, RAIZ)

from PIL import Image  # noqa: E402
from PySide6.QtCore import Qt  # noqa: E402
from PySide6.QtGui import QGuiApplication, QImage, QPainter  # noqa: E402

from blip_desktop.animacao import Animador  # noqa: E402
from blip_desktop.app import ARQUIVO_FALAS  # noqa: E402
from blip_desktop.corpo import desenhar_blip  # noqa: E402
from sobras import podar  # noqa: E402

NOME = "Blip"
TRABALHO = os.path.join(RAIZ, "build")
SAIDA = os.path.join(RAIZ, "dist")
TAMANHOS_ICONE = [(16, 16), (24, 24), (32, 32), (48, 48), (64, 64), (128, 128), (256, 256)]


def gerar_icone(destino: str) -> str:
    """O rosto do Blip (o mesmo da bandeja) em 256 px, gravado como .ico com vários tamanhos."""
    _app = QGuiApplication.instance() or QGuiApplication([])
    quadro = Animador(random.Random(0)).passo(1 / 60)
    img = QImage(256, 256, QImage.Format.Format_ARGB32_Premultiplied)
    img.fill(Qt.GlobalColor.transparent)
    p = QPainter(img)
    p.setRenderHint(QPainter.RenderHint.Antialiasing)
    p.translate(0, -8)
    desenhar_blip(p, quadro, 256)
    p.end()
    png = os.path.join(os.path.dirname(destino), "blip.png")
    img.save(png)
    Image.open(png).save(destino, sizes=TAMANHOS_ICONE)
    return destino


def main() -> None:
    import PyInstaller.__main__

    os.makedirs(TRABALHO, exist_ok=True)
    icone = gerar_icone(os.path.join(TRABALHO, "blip.ico"))
    falas = os.path.join(RAIZ, ARQUIVO_FALAS)
    PyInstaller.__main__.run([
        os.path.join(RAIZ, "ferramentas", "blip_exe.py"),
        "--name", NOME,
        "--windowed",                      # sem janela de console
        "--onedir",
        "--noconfirm", "--clean",
        "--icon", icone,
        "--add-data", f"{falas}{os.pathsep}.",   # cópia embutida, se a do lado sumir
        "--add-data", f"{os.path.join(RAIZ, 'blip_desktop', 'textos')}{os.pathsep}blip_desktop/textos",
        "--paths", RAIZ,
        "--distpath", SAIDA,
        "--workpath", TRABALHO,
        "--specpath", TRABALHO,
    ])
    pasta = os.path.join(SAIDA, NOME)
    shutil.copy2(falas, os.path.join(pasta, ARQUIVO_FALAS))
    tirou = podar(os.path.join(pasta, "_internal", "PySide6"))
    print(f"Sobras do Qt fora: {tirou / 2**20:.0f} MB")
    print(f"\nPronto: {os.path.join(pasta, NOME + '.exe')}")


if __name__ == "__main__":
    main()
