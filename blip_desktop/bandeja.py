"""Ícone da bandeja: silenciar, frequência de fala e sair."""
from __future__ import annotations

from PySide6.QtGui import QAction, QActionGroup, QIcon, QImage, QPainter, QPixmap
from PySide6.QtWidgets import QApplication, QMenu, QSystemTrayIcon

from .config import FREQUENCIAS, Config, salvar_config
from .corpo import desenhar_blip
from .comportamento import Estado, Pose


def _icone() -> QIcon:
    img = QImage(32, 32, QImage.Format.Format_ARGB32)
    img.fill(0)
    p = QPainter(img)
    desenhar_blip(p, Pose(Estado.OCIOSO, 0, 0, (0.0, 0.0), "normal", 0, False, None), 32, 0.0)
    p.end()
    return QIcon(QPixmap.fromImage(img))


class Bandeja(QSystemTrayIcon):
    def __init__(self, comportamento, cfg: Config, caminho_cfg: str, parent=None):
        super().__init__(_icone(), parent)
        self._comp, self._cfg, self._caminho = comportamento, cfg, caminho_cfg
        self.setToolTip("Blip")
        menu = QMenu()
        self._silenciar = QAction("Silenciar", menu, checkable=True, checked=cfg.silenciado)
        self._silenciar.toggled.connect(self._ao_silenciar)
        menu.addAction(self._silenciar)
        sub = menu.addMenu("Fala")
        grupo = QActionGroup(sub)
        for nome in FREQUENCIAS:
            a = QAction(nome, sub, checkable=True, checked=(nome == cfg.frequencia))
            a.triggered.connect(lambda _=False, n=nome: self._ao_frequencia(n))
            grupo.addAction(a)
            sub.addAction(a)
        menu.addSeparator()
        sair = QAction("Sair", menu)
        sair.triggered.connect(QApplication.quit)
        menu.addAction(sair)
        self._menu = menu
        self.setContextMenu(menu)
        self._comp.silenciar(cfg.silenciado)
        self._comp.definir_frequencia(cfg.frequencia)

    def _ao_silenciar(self, sim: bool) -> None:
        self._cfg.silenciado = sim
        self._comp.silenciar(sim)
        salvar_config(self._caminho, self._cfg)

    def _ao_frequencia(self, nome: str) -> None:
        self._cfg.frequencia = nome
        self._comp.definir_frequencia(nome)
        salvar_config(self._caminho, self._cfg)
