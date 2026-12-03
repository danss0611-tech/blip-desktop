from __future__ import annotations

import os
import sys

from PySide6.QtWidgets import QApplication

from .bandeja import Bandeja
from .comportamento import Comportamento
from .config import caminho_padrao, carregar_config
from .falas import carregar_falas
from .janela import JanelaBlip
from .ponte import PonteNula

LADO = 104
RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))   # pasta do blip-desktop


def main() -> int:
    app = QApplication(sys.argv)
    app.setQuitOnLastWindowClosed(False)
    cfg_path = caminho_padrao()
    cfg = carregar_config(cfg_path)
    falas = carregar_falas(os.path.join(RAIZ, "blip_banco_de_falas.md"))
    tela = app.primaryScreen().availableGeometry()
    comp = Comportamento((tela.x(), tela.y(), tela.width(), tela.height()), LADO, falas)
    janela = JanelaBlip(comp, LADO)
    bandeja = Bandeja(comp, cfg, cfg_path)
    bandeja.show()
    janela.show()
    ponte = PonteNula()   # futuro: canal com o Blip dispositivo
    app.ponte = ponte
    return app.exec()
