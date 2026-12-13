"""Ícone da bandeja (ações rápidas): versão · (a primeira vez, desligado: Ligar o Blip) · Silenciar · Sossegar por 1 hora · Chamar o Blip · Esconder ·
Opções... · Meu nome na rede · Bloquear um Blip · (instalado: Abrir com o Windows · Procurar
atualização) · Sair. As escolhas (tamanho, fala, rede, privacidade...) ficam na janela de
opções; a bandeja e a janela mudam a config pelo mesmo `ao_mudar(campo, valor)`."""
from __future__ import annotations

import random
import sys
from datetime import datetime, timedelta

from PySide6.QtCore import Qt
from PySide6.QtGui import QAction, QIcon, QImage, QPainter, QPixmap
from PySide6.QtWidgets import QApplication, QMenu, QSystemTrayIcon

from . import inicio_win, opcoes
from .animacao import Animador
from .config import Config, salvar_config
from .corpo import desenhar_blip
from .textos import t

# rótulos são chaves da tabela de textos (textos.t)
ROTULO_BLOQUEAR = "bandeja.bloquear"
ROTULO_DESBLOQUEAR = "bandeja.desbloquear"
ROTULO_NINGUEM = "bandeja.ninguem"
ROTULO_ESCONDER = "bandeja.esconder"
ROTULO_OPCOES = "bandeja.opcoes"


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
    def __init__(self, comportamento, cfg: Config, caminho_cfg: str, versao: str = "",
                 instalado: bool = False, ao_procurar=None, ao_mudar=None, ao_esconder=None,
                 ao_opcoes=None, pares_rede=None, ao_bloquear=None, parent=None):
        super().__init__(icone(), parent)
        self._comp, self._cfg, self._caminho = comportamento, cfg, caminho_cfg
        self._ao_mudar = ao_mudar
        self._pares_rede, self._ao_bloquear = pares_rede, ao_bloquear
        self.setToolTip(f"Blip {versao}".strip())
        menu = QMenu()
        topo = QAction(f"Blip {versao}".strip(), menu)
        topo.setEnabled(False)
        menu.addAction(topo)
        self._ligar = QAction(t("bandeja.ligar"), menu)      # só com ele desligado, antes do clique
        self._ligar.triggered.connect(self._ligar_blip)
        self._ligar.setVisible(bool(getattr(comportamento, "pode_ligar", False)))
        menu.addAction(self._ligar)
        menu.addSeparator()
        self._silenciar = QAction(t("bandeja.silenciar"), menu, checkable=True, checked=cfg.silenciado)
        self._silenciar.toggled.connect(lambda sim: self._mudar("silenciado", sim))
        menu.addAction(self._silenciar)
        self._sossegar = QAction(t("bandeja.sossegar"), menu, checkable=True)
        self._sossegar.triggered.connect(self._comp.sossegar)
        menu.addAction(self._sossegar)
        chamar = QAction(t("bandeja.chamar"), menu)
        chamar.triggered.connect(self._comp.chamar)
        menu.addAction(chamar)
        esconder = QAction(t(ROTULO_ESCONDER), menu)
        esconder.triggered.connect(lambda: ao_esconder and ao_esconder())
        menu.addAction(esconder)
        menu.addSeparator()
        abrir_opcoes = QAction(t(ROTULO_OPCOES), menu)
        abrir_opcoes.triggered.connect(lambda: ao_opcoes and ao_opcoes())
        menu.addAction(abrir_opcoes)
        nome = QAction(t("bandeja.nome"), menu)
        nome.triggered.connect(self._comp.pedir_nome_agora)
        menu.addAction(nome)
        self._bloquear = menu.addMenu(t(ROTULO_BLOQUEAR))
        self._bloquear.aboutToShow.connect(self._montar_bloquear)
        self._win: QAction | None = None
        if instalado:
            menu.addSeparator()
            self._win = QAction(t("bandeja.abrir_com_windows"), menu, checkable=True)
            self._win.triggered.connect(self._ao_iniciar_com_windows)
            menu.addAction(self._win)
            menu.aboutToShow.connect(self._reler_inicio)
            procurar = QAction(t("bandeja.procurar"), menu)
            procurar.triggered.connect(lambda: ao_procurar and ao_procurar())
            menu.addAction(procurar)
        menu.addSeparator()
        sair = QAction(t("bandeja.sair"), menu)
        sair.triggered.connect(QApplication.quit)
        menu.addAction(sair)
        menu.aboutToShow.connect(self._reler)
        self._menu = menu
        self.setContextMenu(menu)

    def _mudar(self, campo: str, valor) -> None:
        if self._ao_mudar is not None:
            self._ao_mudar(campo, valor)
        else:
            opcoes.mudar(self._cfg, campo, valor)

    def _ligar_blip(self) -> None:
        ligar = getattr(self._comp, "ligar_blip", None)
        if ligar is not None:
            ligar()
        self._ligar.setVisible(False)

    def _reler(self) -> None:
        """A janela de opções também muda a config, e o sossego vence sozinho: o menu confere
        ao abrir."""
        self._ligar.setVisible(bool(getattr(self._comp, "pode_ligar", False)))
        if self._silenciar.isChecked() != self._cfg.silenciado:
            self._silenciar.blockSignals(True)
            self._silenciar.setChecked(self._cfg.silenciado)
            self._silenciar.blockSignals(False)
        resta = self._comp.sossego_restante
        self._sossegar.setChecked(resta > 0)
        if resta > 0:
            ate = (datetime.now() + timedelta(seconds=resta)).strftime("%H:%M")
            self._sossegar.setText(t("bandeja.sossegado_ate", hora=ate))
        else:
            self._sossegar.setText(t("bandeja.sossegar"))

    def _salvar(self) -> None:
        try:
            salvar_config(self._caminho, self._cfg)
        except OSError:
            pass

    def _reler_inicio(self) -> None:
        """O instalador também mexe nesse valor: o menu confere a cada vez que abre."""
        if self._win is not None:
            self._win.setChecked(inicio_win.ligado())

    def _ao_iniciar_com_windows(self, sim: bool) -> None:
        ok = inicio_win.ligar(sys.executable) if sim else inicio_win.desligar()
        if not ok:
            self._reler_inicio()

    def _montar_bloquear(self) -> None:
        """Quem está na rede agora (quem mandou algo ruim acabou de aparecer): clicar bloqueia."""
        sub = self._bloquear
        sub.clear()
        pares = [(i, r) for i, r in (self._pares_rede() if self._pares_rede else [])
                 if i not in self._cfg.bloqueados]
        if not pares:
            vazio = QAction(t(ROTULO_NINGUEM), sub)
            vazio.setEnabled(False)
            sub.addAction(vazio)
        for ident, rotulo in pares:
            a = QAction(rotulo, sub)
            a.triggered.connect(lambda _=False, i=ident: self._bloquear_id(i))
            sub.addAction(a)
        if self._cfg.bloqueados:
            sub.addSeparator()
            desb = QAction(t(ROTULO_DESBLOQUEAR, quantos=len(self._cfg.bloqueados)), sub)
            desb.triggered.connect(lambda: self._mudar_bloqueados([]))
            sub.addAction(desb)

    def _bloquear_id(self, ident: str) -> None:
        if ident not in self._cfg.bloqueados:
            self._mudar_bloqueados([*self._cfg.bloqueados, ident])

    def _mudar_bloqueados(self, ids: list) -> None:
        self._cfg.bloqueados = list(ids)
        self._salvar()
        if self._ao_bloquear is not None:
            self._ao_bloquear(self._cfg.bloqueados)
