"""Ícone da bandeja: versão · Silenciar · Fala · Agitação · Tamanho · Chamar o Blip ·
Achar outros Blips na rede (desligado até a pessoa ligar) · Meu nome na rede ·
(instalado: Abrir com o Windows · Procurar atualização) · Sair."""
from __future__ import annotations

import random
import sys

from PySide6.QtCore import Qt
from PySide6.QtGui import QAction, QActionGroup, QIcon, QImage, QPainter, QPixmap
from PySide6.QtWidgets import QApplication, QMenu, QSystemTrayIcon

from . import inicio_win
from .animacao import Animador
from .config import TAMANHOS, Config, salvar_config
from .corpo import desenhar_blip

OPCOES_FALA = (("pouco", "Pouco"), ("normal", "Normal"), ("muito", "Muito"))
OPCOES_AGITACAO = (("calmo", "Calmo"), ("normal", "Normal"), ("agitado", "Agitado"))
OPCOES_TAMANHO = (("pequeno", "Pequeno"), ("medio", "Médio"), ("grande", "Grande"))
ROTULO_REDE = "Achar outros Blips na rede"
ROTULO_BLOQUEAR = "Bloquear um Blip da rede"
ROTULO_DESBLOQUEAR = "Desbloquear todos"
ROTULO_NINGUEM = "Nenhum Blip na rede agora"
ROTULO_ESCONDER = "Esconder / trazer de volta (Ctrl+Alt+B)"
ROTULO_SPOTIFY = "Comentar a música do Spotify (olha o título da janela)"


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
                 instalado: bool = False, ao_procurar=None, ao_rede=None, ao_spotify=None, ao_esconder=None, pares_rede=None, ao_bloquear=None, parent=None):
        super().__init__(icone(), parent)
        self._comp, self._cfg, self._caminho = comportamento, cfg, caminho_cfg
        self._ao_rede, self._ao_spotify = ao_rede, ao_spotify
        self._pares_rede, self._ao_bloquear = pares_rede, ao_bloquear
        self.setToolTip(f"Blip {versao}".strip())
        menu = QMenu()
        topo = QAction(f"Blip {versao}".strip(), menu)
        topo.setEnabled(False)
        menu.addAction(topo)
        menu.addSeparator()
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
        esconder = QAction(ROTULO_ESCONDER, menu)
        esconder.triggered.connect(lambda: ao_esconder and ao_esconder())
        menu.addAction(esconder)
        rede = QAction(ROTULO_REDE, menu, checkable=True, checked=cfg.rede_ligada)
        rede.toggled.connect(self._ao_ligar_rede)
        menu.addAction(rede)
        spotify = QAction(ROTULO_SPOTIFY, menu, checkable=True, checked=cfg.ler_spotify)
        spotify.toggled.connect(self._ao_ler_spotify)
        menu.addAction(spotify)
        self._bloquear = menu.addMenu(ROTULO_BLOQUEAR)
        self._bloquear.aboutToShow.connect(self._montar_bloquear)
        nome = QAction("Meu nome na rede...", menu)
        nome.triggered.connect(self._comp.pedir_nome_agora)
        menu.addAction(nome)
        self._win: QAction | None = None
        if instalado:
            menu.addSeparator()
            self._win = QAction("Abrir com o Windows", menu, checkable=True)
            self._win.triggered.connect(self._ao_iniciar_com_windows)
            menu.addAction(self._win)
            menu.aboutToShow.connect(self._reler_inicio)
            procurar = QAction("Procurar atualização", menu)
            procurar.triggered.connect(lambda: ao_procurar and ao_procurar())
            menu.addAction(procurar)
            menu.addSeparator()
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

    def _reler_inicio(self) -> None:
        """O instalador também mexe nesse valor: o menu confere a cada vez que abre."""
        if self._win is not None:
            self._win.setChecked(inicio_win.ligado())

    def _ao_iniciar_com_windows(self, sim: bool) -> None:
        ok = inicio_win.ligar(sys.executable) if sim else inicio_win.desligar()
        if not ok:
            self._reler_inicio()

    def _ao_silenciar(self, sim: bool) -> None:
        self._cfg.silenciado = sim
        self._comp.silenciar(sim)
        self._salvar()

    def _ao_ligar_rede(self, sim: bool) -> None:
        self._cfg.rede_ligada = sim
        self._salvar()
        if self._ao_rede is not None:
            self._ao_rede(sim)

    def _montar_bloquear(self) -> None:
        """Quem está na rede agora (quem mandou algo ruim acabou de aparecer): clicar bloqueia."""
        sub = self._bloquear
        sub.clear()
        pares = [(i, r) for i, r in (self._pares_rede() if self._pares_rede else [])
                 if i not in self._cfg.bloqueados]
        if not pares:
            vazio = QAction(ROTULO_NINGUEM, sub)
            vazio.setEnabled(False)
            sub.addAction(vazio)
        for ident, rotulo in pares:
            a = QAction(rotulo, sub)
            a.triggered.connect(lambda _=False, i=ident: self._bloquear_id(i))
            sub.addAction(a)
        if self._cfg.bloqueados:
            sub.addSeparator()
            desb = QAction(f"{ROTULO_DESBLOQUEAR} ({len(self._cfg.bloqueados)})", sub)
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

    def _ao_ler_spotify(self, sim: bool) -> None:
        self._cfg.ler_spotify = sim
        self._salvar()
        if self._ao_spotify is not None:
            self._ao_spotify(sim)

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
