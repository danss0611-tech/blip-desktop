"""Ícone da bandeja: Silenciar · Fala · Agitação · Tamanho · Chamar o Blip · Sair."""
from __future__ import annotations

import random

from PySide6.QtCore import Qt
from PySide6.QtGui import QAction, QActionGroup, QIcon, QImage, QPainter, QPixmap
from PySide6.QtWidgets import QApplication, QMenu, QSystemTrayIcon

from .animacao import Animador
from .config import TAMANHOS, Config, salvar_config
from .corpo import desenhar_blip

OPCOES_FALA = (("pouco", "Pouco"), ("normal", "Normal"), ("muito", "Muito"))
OPCOES_AGITACAO = (("calmo", "Calmo"), ("normal", "Normal"), ("agitado", "Agitado"))
OPCOES_TAMANHO = (("pequeno", "Pequeno"), ("medio", "Médio"), ("grande", "Grande"))


def icone() -> QIcon:
    quadro = Animador(random.Random(0)).passo(1 / 60)
    img = QImage(64, 64, QImage.Format.Format_ARGB32_Premultiplied)
    img.fill(Qt.GlobalColor.transparent)
    p = QPainter(img)
    p.translate(0, -2)
    desenhar_blip(p, quadro, 64)
    p.end()
    return QIcon(QPixmap.fromImage(img))


class Bandeja(QSystemTrayIcon):
    def __init__(self, comportamento, cfg: Config, caminho_cfg: str, parent=None):
        super().__init__(icone(), parent)
        self._comp, self._cfg, self._caminho = comportamento, cfg, caminho_cfg
        self.setToolTip("Blip")
        menu = QMenu()
        silenciar = QAction("Silenciar", menu, checkable=True, checked=cfg.silenciado)
        silenciar.toggled.connect(self._ao_silenciar)
        menu.addAction(silenciar)
        self._submenu(menu, "Fala", OPCOES_FALA, cfg.frequencia, self._ao_frequencia)
        self._submenu(menu, "Agitação", OPCOES_AGITACAO, cfg.agitacao, self._ao_agitacao)
        self._submenu(menu, "Tamanho", OPCOES_TAMANHO, cfg.tamanho, self._ao_tamanho)
        menu.addSeparator()
        chamar = QAction("Chamar o Blip", menu)
        chamar.triggered.connect(self._comp.chamar)
        menu.addAction(chamar)
        sair = QAction("Sair", menu)
        sair.triggered.connect(QApplication.quit)
        menu.addAction(sair)
        self._menu = menu
        self.setContextMenu(menu)

    def _submenu(self, menu: QMenu, titulo: str, opcoes, atual: str, ao_escolher) -> None:
        sub = menu.addMenu(titulo)
        grupo = QActionGroup(sub)
        for nome, rotulo in opcoes:
            a = QAction(rotulo, sub, checkable=True, checked=(nome == atual))
            a.triggered.connect(lambda _=False, n=nome: ao_escolher(n))
            grupo.addAction(a)
            sub.addAction(a)

    def _salvar(self) -> None:
        try:
            salvar_config(self._caminho, self._cfg)
        except OSError:
            pass

    def _ao_silenciar(self, sim: bool) -> None:
        self._cfg.silenciado = sim
        self._comp.silenciar(sim)
        self._salvar()

    def _ao_frequencia(self, nome: str) -> None:
        self._cfg.frequencia = nome
        self._comp.definir_frequencia(nome)
        self._salvar()

    def _ao_agitacao(self, nome: str) -> None:
        self._cfg.agitacao = nome
        self._comp.definir_agitacao(nome)
        self._salvar()

    def _ao_tamanho(self, nome: str) -> None:
        self._cfg.tamanho = nome
        self._comp.definir_lado(TAMANHOS[nome])
        self._salvar()
