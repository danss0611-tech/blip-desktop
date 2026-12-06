"""O que o PyInstaller leva do Qt e o Blip não usa (Qt Quick/QML, PDF, teclado virtual,
OpenGL por software, plataformas extras). `podar` apaga isso da pasta pronta: uns 40 MB a
menos. O Blip só usa QtCore, QtGui e QtWidgets com a plataforma `qwindows`.

Se algum dia o Blip passar a usar uma dessas partes, tire a linha daqui.
"""
from __future__ import annotations

import glob
import os

SOBRAS = (
    "opengl32sw.dll",                          # OpenGL por software (20 MB); ele desenha com QPainter
    "Qt6Quick*.dll", "Qt6Qml*.dll",            # Qt Quick / QML
    "Qt6Pdf.dll", "Qt6VirtualKeyboard.dll",
    "Qt6Network.dll", "QtNetwork.pyd",         # a rede do Blip é socket do Python
    "plugins/platforminputcontexts",           # teclado virtual (puxa o Quick)
    "plugins/imageformats/qpdf.dll",
    "plugins/networkinformation", "plugins/tls",
    "plugins/platforms/qdirect2d.dll", "plugins/platforms/qminimal.dll",
    "plugins/platforms/qoffscreen.dll",
    "translations/qtdeclarative_*.qm", "translations/qtwebengine_*.qm",
    "translations/qtmultimedia_*.qm", "translations/qtconnectivity_*.qm",
    "translations/qtlocation_*.qm", "translations/qtserialport_*.qm",
    "translations/qtwebsockets_*.qm", "translations/qtquick*.qm",
    "translations/assistant_*.qm", "translations/designer_*.qm",
    "translations/linguist_*.qm", "translations/qt_help_*.qm",
)


def _apagar(caminho: str) -> int:
    if os.path.isdir(caminho):
        total = 0
        for raiz, _, nomes in os.walk(caminho, topdown=False):
            for n in nomes:
                p = os.path.join(raiz, n)
                total += os.path.getsize(p)
                os.remove(p)
            os.rmdir(raiz)
        return total
    total = os.path.getsize(caminho)
    os.remove(caminho)
    return total


def podar(pasta_pyside: str) -> int:
    """Apaga as sobras dentro de `_internal/PySide6`. Devolve quantos bytes saíram."""
    total = 0
    for padrao in SOBRAS:
        for p in glob.glob(os.path.join(pasta_pyside, *padrao.split("/"))):
            total += _apagar(p)
    return total
