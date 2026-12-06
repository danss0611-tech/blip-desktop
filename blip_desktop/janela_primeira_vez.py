"""Primeira abertura: três perguntas antes de o Blip começar a reparar no PC.

Idioma (só aparece com mais de um), se pode olhar o tipo de programa na frente e se quer achar
outros Blips na rede (vem desmarcado). "Pronto" ou fechar a janela: vale o que está marcado e
não pergunta mais. Tudo muda depois em Opções.
"""
from __future__ import annotations

from PySide6.QtCore import Qt
from PySide6.QtWidgets import QCheckBox, QComboBox, QFormLayout, QHBoxLayout, QLabel, QPushButton, QVBoxLayout, QWidget

from . import textos
from .config import Config
from .textos import t


class JanelaPrimeiraVez(QWidget):
    def __init__(self, cfg: Config, ao_mudar, ao_terminar, parent=None):
        super().__init__(parent)
        self._cfg, self._ao_mudar, self._ao_terminar = cfg, ao_mudar, ao_terminar
        self._terminou = False
        self.setWindowTitle(t("primeira.titulo"))
        self.setWindowFlag(Qt.WindowType.WindowMaximizeButtonHint, False)
        self.setWindowFlag(Qt.WindowType.WindowMinimizeButtonHint, False)
        raiz = QVBoxLayout(self)
        oi = QLabel(t("primeira.oi"))
        oi.setWordWrap(True)
        raiz.addWidget(oi)
        self.idioma = QComboBox()
        for i in textos.idiomas():
            self.idioma.addItem(t(f"idioma.{i}"), i)
        self.idioma.setCurrentIndex(max(0, self.idioma.findData(cfg.idioma)))
        if self.idioma.count() > 1:
            forma = QFormLayout()
            forma.addRow(t("opcoes.idioma"), self.idioma)
            raiz.addLayout(forma)
        self.programa = QCheckBox(t("primeira.programa"))
        self.programa.setChecked(cfg.ler_programa)
        raiz.addWidget(self.programa)
        raiz.addWidget(self._dica("opcoes.ler_programa_dica"))
        self.rede = QCheckBox(t("primeira.rede"))
        self.rede.setChecked(cfg.rede_ligada)
        raiz.addWidget(self.rede)
        raiz.addWidget(self._dica("opcoes.rede_dica"))
        depois = QLabel(t("primeira.depois"))
        depois.setWordWrap(True)
        depois.setStyleSheet("color: palette(placeholder-text);")
        raiz.addWidget(depois)
        rodape = QHBoxLayout()
        rodape.addStretch(1)
        pronto = QPushButton(t("primeira.pronto"))
        pronto.setDefault(True)
        pronto.clicked.connect(self.terminar)
        rodape.addWidget(pronto)
        raiz.addLayout(rodape)
        self.setMinimumWidth(420)

    def _dica(self, chave: str) -> QLabel:
        d = QLabel(t(chave))
        d.setWordWrap(True)
        d.setIndent(22)
        d.setStyleSheet("color: palette(placeholder-text);")
        return d

    def terminar(self) -> None:
        if self._terminou:
            return
        self._terminou = True
        self._ao_mudar("idioma", self.idioma.currentData())
        self._ao_mudar("ler_programa", self.programa.isChecked())
        self._ao_mudar("rede_ligada", self.rede.isChecked())
        self._ao_terminar()
        self.close()

    def closeEvent(self, ev) -> None:
        self.terminar()                     # fechar no X vale o que está marcado
        super().closeEvent(ev)

    def abrir(self) -> None:
        self.show()
        lay = self.layout()
        lay.activate()
        altura = lay.totalHeightForWidth(self.width())
        if altura > 0:
            self.resize(self.width(), altura)
        self.raise_()
        self.activateWindow()
