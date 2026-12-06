"""Janela de opções: montada da tabela `opcoes.OPCOES`, com os textos de `textos`.

Cada mudança vai para `ao_mudar(campo, valor)` (o app confere, grava e aplica). Ao abrir de
novo, relê a config (a bandeja e a primeira abertura também mudam coisas).
"""
from __future__ import annotations

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (QCheckBox, QComboBox, QFormLayout, QGroupBox, QHBoxLayout, QLabel,
                               QPushButton, QVBoxLayout, QWidget)

from . import opcoes, textos
from .config import Config
from .textos import t


def rotulo_escolha(o: opcoes.Opcao, valor: str) -> str:
    if o.campo == "idioma":
        return t(f"idioma.{valor}")
    return t(f"{o.texto}.{valor}")


def escolhas(o: opcoes.Opcao) -> tuple:
    return tuple(textos.idiomas()) if o.campo == "idioma" else o.escolhas


class JanelaOpcoes(QWidget):
    def __init__(self, cfg: Config, ao_mudar, parent=None):
        super().__init__(parent)
        self._cfg, self._ao_mudar = cfg, ao_mudar
        self._campos: dict[str, QWidget] = {}
        self.setWindowTitle(t("opcoes.titulo"))
        self.setWindowFlag(Qt.WindowType.WindowMaximizeButtonHint, False)
        raiz = QVBoxLayout(self)
        for secao, lista in opcoes.secoes():
            caixa = QGroupBox(t(f"opcoes.secao.{secao}"))
            coluna = QVBoxLayout(caixa)
            forma = QFormLayout()                       # escolhas: rótulo e lista lado a lado
            coluna.addLayout(forma)
            for o in lista:
                if o.escolhas:
                    w = QComboBox()
                    for v in escolhas(o):
                        w.addItem(rotulo_escolha(o, v), v)
                    w.currentIndexChanged.connect(lambda _i, c=o.campo, w=w: self._mudou(c, w.currentData()))
                    forma.addRow(t(o.texto), w)
                else:
                    w = QCheckBox(t(o.texto))
                    w.toggled.connect(lambda sim, c=o.campo: self._mudou(c, sim))
                    coluna.addWidget(w)
                if o.dica:
                    dica = QLabel(t(o.dica))
                    dica.setWordWrap(True)
                    dica.setStyleSheet("color: palette(placeholder-text);")
                    dica.setIndent(22)
                    coluna.addWidget(dica)
                self._campos[o.campo] = w
            if secao == "geral":
                aviso = QLabel(t("opcoes.idioma_reabrir"))
                aviso.setWordWrap(True)
                aviso.setStyleSheet("color: palette(placeholder-text);")
                aviso.setVisible(len(textos.idiomas()) > 1)
                coluna.addWidget(aviso)
            raiz.addWidget(caixa)
        rodape = QHBoxLayout()
        rodape.addStretch(1)
        fechar = QPushButton(t("opcoes.fechar"))
        fechar.clicked.connect(self.close)
        rodape.addWidget(fechar)
        raiz.addLayout(rodape)
        self.setMinimumWidth(420)
        self.recarregar()

    def recarregar(self) -> None:
        """Põe nos controles o que está na config, sem disparar mudanças."""
        for campo, w in self._campos.items():
            valor = getattr(self._cfg, campo)
            w.blockSignals(True)
            if isinstance(w, QComboBox):
                i = w.findData(valor)
                w.setCurrentIndex(max(0, i))
            else:
                w.setChecked(bool(valor))
            w.blockSignals(False)

    def _mudou(self, campo: str, valor) -> None:
        self._ao_mudar(campo, valor)

    def ajustar_altura(self) -> None:
        """Texto com quebra de linha: a altura certa depende da largura (o sizeHint erra)."""
        lay = self.layout()
        lay.activate()
        altura = lay.totalHeightForWidth(self.width())
        if altura > 0:
            self.resize(self.width(), max(altura, self.minimumSizeHint().height()))

    def abrir(self) -> None:
        self.recarregar()
        self.show()
        self.ajustar_altura()
        self.raise_()
        self.activateWindow()
