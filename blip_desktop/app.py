from __future__ import annotations

import os
import subprocess
import sys
import tempfile
import time
from datetime import datetime

from PySide6.QtCore import QElapsedTimer, QObject, QPoint, QPointF, QRect, Qt, QTimer
from PySide6.QtGui import QCursor, QGuiApplication
from PySide6.QtWidgets import QApplication

from . import __version__
from . import balao as _balao
from .atualizacao import Atualizador
from .balao import JanelaBalao
from .balao_form import BalaoForm, retangulo_alvo
from .bandeja import Bandeja
from .colecao import Colecao
from .comportamento import Comportamento
from . import opcoes, registro, textos
from .janela_opcoes import JanelaOpcoes
from .janela_projecao import JanelaProjecao
from .textos import t
from .atalho_win import AtalhoWin
from .config import TAMANHOS, caminho_padrao, carregar_config, novo_id_rede, salvar_config
from .correio import MAX_NOME, limpar_nome
from .datas import chapeu_do_dia
from . import entradas as _entradas
from .desenho_aderecos import caixa as meia_caixa
from .falas import Banco, carregar_falas
from .janela import JanelaBlip
from .inventario import JanelaInventario
from .janela_adereco import JanelaAdereco
from .janela_caixa import JanelaCaixa
from .janela_linha import JanelaLinha
from .janela_mancha import JanelaMancha
from .memoria import Memoria
from .rede import Rede, nome_do_pc
from .sinais_win import SinaisWin
from .tela_win import TelaWin

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))   # pasta do blip-desktop
ARQUIVO_FALAS = "falas_desktop.md"
QUADRO_MS, REPOUSO_MS = 16, 33
BATERIA_MS, BATERIA_REPOUSO_MS = 50, 66   # na bateria: teto de 20 q/s, 15 parado
LER_TELA_MS = 100                     # Win32 a cada 100 ms, não por quadro
LER_SINAIS_MS = 1000                  # volume, Caps Lock e área de transferência: 1 s basta
LER_TEMA_S = 60.0                     # tema claro/escuro do Windows: muda raramente
SALVAR_CHAPEUS_S = 10.0               # memória e chapéus vão para o disco no máximo a cada 10 s
LER_REDE_MS = 500                     # outros Blips e cartas chegando
ESCONDIDO_MS = LER_TELA_MS            # escondido pela tela cheia: nada a desenhar, só notar a volta
MAX_DT = 0.1
ESPERA_ABERTURA_S = 1.5               # a entrada espera a primeira leitura de tela e sinais


def _tupla(r: QRect) -> tuple[int, int, int, int]:
    return r.x(), r.y(), r.width(), r.height()


def caminho_falas() -> str:
    """Onde está o banco de falas. Pelo Python: na pasta do projeto. Empacotado (.exe):
    ao lado do executável, para o dono editar; se não tiver um lá, a cópia embutida."""
    if getattr(sys, "frozen", False):
        ao_lado = os.path.join(os.path.dirname(sys.executable), ARQUIVO_FALAS)
        if os.path.exists(ao_lado):
            return ao_lado
        return os.path.join(getattr(sys, "_MEIPASS", os.path.dirname(sys.executable)), ARQUIVO_FALAS)
    return os.path.join(RAIZ, ARQUIVO_FALAS)


def intervalo_relogio(escondido_tela_cheia: bool, repouso: bool, balao_saindo: bool,
                      bateria: bool = False, animando: bool = False) -> int:
    """Só a tela cheia baixa o relógio a 10 q/s: a volta dela vem de ler_tela, que zera o
    relógio; nas outras (cenas, chegada) a volta nasce num tick e um dt longo viraria salto.
    Em repouso, 30 q/s, menos enquanto o balão sai (a saída anima a 60) ou a projeção da
    primeira vez anima (`animando`: ele parado, desligado, e o painel abrindo). Na bateria, no
    máximo 20 q/s (15 em repouso)."""
    if escondido_tela_cheia:
        return ESCONDIDO_MS
    if animando:
        return BATERIA_MS if bateria else QUADRO_MS
    if bateria:
        return BATERIA_REPOUSO_MS if repouso and not balao_saindo else BATERIA_MS
    return REPOUSO_MS if repouso and not balao_saindo else QUADRO_MS


MUTEX = "BlipDesktop"                 # o instalador espera este nome sumir antes de copiar
_mutex = None                         # o handle fica vivo enquanto o app roda


def instancia_unica(nome: str = MUTEX) -> bool:
    """Cria o mutex com nome; se já existia, outro Blip está aberto (False). Fora do Windows: True."""
    global _mutex
    if sys.platform != "win32":
        return True
    import ctypes
    k32 = ctypes.windll.kernel32
    k32.CreateMutexW.restype = ctypes.c_void_p
    h = k32.CreateMutexW(None, False, nome)
    if k32.GetLastError() == 183:      # ERROR_ALREADY_EXISTS
        if h:
            k32.CloseHandle(ctypes.c_void_p(h))
        return False
    _mutex = (_mutex or []) + [h]
    return True


def comando_instalar(caminho: str) -> list[str]:
    """O instalador da versão nova, em silêncio (sem janelas nem perguntas)."""
    return [caminho, "/VERYSILENT", "/SUPPRESSMSGBOXES", "/NORESTART", "/SP-"]


def versao_na_abertura(cfg, atual: str) -> tuple[str | None, bool]:
    """(versão nova, falhou) a anunciar ao sair da caixa, pelo que ficou gravado ao sair."""
    para = cfg.atualizando_para
    if not para:
        return None, False
    return (atual, False) if para == atual else (None, True)


def quieto_agora(comp: Comportamento) -> bool:
    """Na abertura: tela cheia, reunião/apresentação/"Não incomodar", Sossegar ou silenciado.
    Aí a entrada é só aparecer (e não gasta a especial)."""
    return (comp.tela_cheia or comp.recolhimento.quieto or comp.recolhimento.motivo is not None
            or comp.sossego.ativo(comp.agora) or comp.silenciado)


def contexto_entrada(cfg, agora: datetime, monitores: int, versao_nova: bool, quieto: bool,
                     agora_s: float | None = None, ultimo_dia: int = 0) -> _entradas.Contexto:
    """O momento da abertura para o sorteio da entrada (entradas.py). `ultimo_dia`: o da
    `Memoria` lido ao abrir o app, antes de contar hoje (para os dias fora)."""
    hoje = agora.toordinal()
    return _entradas.Contexto(agora=time.time() if agora_s is None else agora_s, hora=agora.hour,
                              dia=hoje, agitacao=cfg.agitacao, quieto=quieto,
                              monitores=monitores, liberados=_entradas.liberados(),
                              versao_nova=versao_nova, dias_fora=_entradas.dias_fora(ultimo_dia, hoje),
                              aniversario=_entradas.e_aniversario(cfg.dia_instalado, hoje))


def aproximar_dia_instalado(cfg, hoje: int, dias: int, ultimo_dia: int) -> None:
    """Quem já usava antes de gravar o dia da primeira vez ganha uma data aproximada (os dias
    de convivência da `Memoria`, com hoje se ainda não contou); sem nenhum, fica sem data."""
    if cfg.primeira_vez_feita and cfg.dia_instalado <= 0:
        cfg.dia_instalado = _entradas.dia_instalado_aproximado(hoje, dias + (0 if ultimo_dia == hoje else 1)
                                                               if dias > 0 else 0)


def abrir_do_dia(comp: Comportamento, cfg, caminho: str, agora: datetime, monitores: int,
                 versao_nova: bool, quieto: bool, agora_s: float | None = None, ultimo_dia: int = 0) -> str:
    """Escolhe a entrada desta abertura, põe para rodar e guarda o histórico."""
    ent = _entradas.Entradas(comp.rng, cfg.entradas)
    ctx = contexto_entrada(cfg, agora, monitores, versao_nova, quieto, agora_s, ultimo_dia)
    ident = ent.escolher(ctx)
    comp.abrir(ident, ctx.dias_fora)
    cfg.entradas = ent.dados()
    try:
        salvar_config(caminho, cfg)
    except OSError:
        pass                                            # sem gravar: amanhã ele só pode repetir
    return ident


def terminar_primeira_vez(comp: Comportamento, cfg, caminho: str, agora: datetime, monitores: int) -> None:
    """A primeira vez acabou (ele acordou): só aqui grava `primeira_vez_feita`. Fechar no meio
    não grava: a próxima abertura começa de novo. Entra no histórico como uma entrada, para o
    `acordar` não vir logo depois (seria repetir o que ele acabou de fazer)."""
    cfg.primeira_vez_feita = True
    cfg.dia_instalado = agora.toordinal()               # o aniversário (caixa_aniversario) conta daqui
    ent = _entradas.Entradas(comp.rng, cfg.entradas)
    ent.registrar("primeira_vez", contexto_entrada(cfg, agora, monitores, False, False))
    cfg.entradas = ent.dados()
    try:
        salvar_config(caminho, cfg)
    except OSError:
        pass


class Motor(QObject):
    """Relógio do app: a cada quadro lê o cursor, roda o comportamento e
    entrega a saída às janelas. dt real (QElapsedTimer), 30 q/s em repouso,
    10 q/s escondido pela tela cheia."""

    def __init__(self, comp: Comportamento, janela: JanelaBlip, balao: JanelaBalao):
        super().__init__()
        self._comp, self._janela, self._balao = comp, janela, balao
        self._area: QRect | None = None
        self._soltos: dict[int, JanelaAdereco] = {}
        self._manchas: dict[int, JanelaMancha] = {}
        self._linhas: dict[int, JanelaLinha] = {}
        self._caixa: JanelaCaixa | None = None
        self._inventario = JanelaInventario(comp)
        janela.menu_pedido.connect(self.abrir_inventario)
        comp.zona_guardar = self._inventario.contem
        self._qtela = None
        self._telas: tuple = ()
        self.tela = None                     # TelaWin (ou falsa); None = não lê a tela
        self._timer_tela = QTimer(self)
        self._timer_tela.timeout.connect(self.ler_tela)
        self._timer_tela.start(LER_TELA_MS)
        self.sinais = None                   # SinaisWin (ou falso); None = não lê o sistema
        self._timer_sinais = QTimer(self)
        self._timer_sinais.timeout.connect(self.ler_sinais)
        self._timer_sinais.start(LER_SINAIS_MS)
        self._relogio = QElapsedTimer()
        self._relogio.start()
        self._timer = QTimer(self)
        self._timer.setTimerType(Qt.TimerType.PreciseTimer)
        self._timer.timeout.connect(self.quadro)
        self._timer.start(QUADRO_MS)
        self.na_bateria = False                          # notebook fora da tomada: relógio mais lento
        self.economia = True                             # opção: na bateria, relógio mais lento
        self.rede: Rede | None = None                    # None = sem rede (testes)
        self.ao_chapeus = None                           # () -> None: guarda memória e chapéus
        self._t_chapeus = time.monotonic()
        self.ao_nome = None                              # (nome) -> None: guarda na config
        self._form = BalaoForm()
        self._timer_rede = QTimer(self)
        self._timer_rede.timeout.connect(self.ler_rede)
        self._timer_rede.start(LER_REDE_MS)
        self.atualizador: Atualizador | None = None      # só na versão instalada
        self.procurar_versao = True                       # a opção (o Aplicador põe a da config)
        self.ao_instalar = None                          # (versao, caminho) -> None
        self._fase_vista = "ociosa"
        self._instalando = False
        self.tema_balao = "auto"                         # opção: auto, escuro ou claro
        self._windows_claro: bool | None = None
        self._t_tema: float | None = None                # última leitura do tema do Windows
        self.projecao: JanelaProjecao | None = None      # a primeira vez (só enquanto ela dura)
        self.ao_primeira_feita = None                    # () -> None: grava que a primeira vez acabou
        self._abertura = None                            # () -> None: a entrada, depois de ler
        self._abertura_t0 = 0.0
        self._lidos: set[str] = set()

    def abrir_quando_ler(self, abrir) -> None:
        """Chama `abrir` (a entrada do dia) depois da primeira leitura da tela e dos sinais, ou
        depois de ESPERA_ABERTURA_S (o que vier primeiro)."""
        self._abertura, self._abertura_t0 = abrir, time.monotonic()
        self._lidos = set()

    def _passo_abertura(self) -> None:
        if self._abertura is None:
            return
        precisa = {n for n, v in (("tela", self.tela), ("sinais", self.sinais)) if v is not None}
        if precisa <= self._lidos or time.monotonic() - self._abertura_t0 >= ESPERA_ABERTURA_S:
            abrir, self._abertura = self._abertura, None
            abrir()

    def definir_tema_balao(self, opcao: str) -> None:
        """A opção do tema mudou (ou o app abriu): lê o Windows agora e aplica."""
        self.tema_balao = opcao
        self._ler_tema(forcar=True)

    def _ler_tema(self, forcar: bool = False) -> None:
        agora = time.monotonic()
        ler = getattr(self.sinais, "tema_claro", None)
        if ler is not None and (forcar or self._t_tema is None or agora - self._t_tema >= LER_TEMA_S):
            self._t_tema = agora
            try:
                self._windows_claro = ler()
            except OSError:
                self._windows_claro = None
        _balao.definir_tema(opcoes.tema_balao(self.tema_balao, self._windows_claro))

    def _passo_atualizacao(self) -> None:
        """Leva o andamento do download para o comportamento e, quando ele já saiu pela borda
        de cima, pede para instalar."""
        at, comp = self.atualizador, self._comp
        if at is None:
            return
        if self.procurar_versao and self.projecao is None:   # desligado: só quando a pessoa pede
            at.tick(time.monotonic())                          # (bandeja); nada antes da primeira vez
        fase = at.fase
        if fase != self._fase_vista:
            self._fase_vista = fase
            if fase in ("baixando", "pronto"):
                comp.definir_atualizacao(fase, at.versao, pedida=at.manual)
        fim = at.consumir_fim()
        if fim == "falhou":
            comp.definir_atualizacao("falhou")
        elif fim == "nada":
            comp.dizer_nada_novo()
        if comp.pedido_instalar and at.caminho and not self._instalando and self.ao_instalar:
            self._instalando = True
            if not self.ao_instalar(at.versao, at.caminho):
                self._instalando = False
                at.reiniciar()                          # no próximo quadro vira "falhou" na cena

    def _tela(self, cursor: QPoint):
        m = self._comp.mundo
        ref = cursor if m.estado == "arrastado" else QPoint(round(m.x), round(m.y) - 2)
        # fora de todos (voando no vão entre monitores de alturas diferentes): fica onde estava
        return QGuiApplication.screenAt(ref) or self._qtela or QGuiApplication.primaryScreen()

    def _ler_telas(self) -> None:
        """Os monitores ligados, para ele poder passar de um para o outro."""
        telas = tuple((_tupla(q.availableGeometry()), _tupla(q.geometry()))
                      for q in QGuiApplication.screens())
        if telas != self._telas:
            self._telas = telas
            self._comp.mundo.definir_telas(telas)

    def quadro(self) -> None:
        dt = min(self._relogio.restart() / 1000.0, MAX_DT)
        comp = self._comp
        c = QCursor.pos()
        tela = self._tela(c)
        self._qtela = tela
        area = tela.availableGeometry()
        if area != self._area:
            self._area = area
            comp.definir_area(_tupla(area), _tupla(tela.geometry()))
        self._passo_atualizacao()
        agora = datetime.now()
        comp.definir_agora(agora)
        comp.inventario_aberto = self._inventario.aberto       # aberto: ele espera (não sai voando)
        comp.economia = self.na_bateria and self.economia       # na bateria: menos cenas por hora
        self._passo_abertura()
        s = comp.tick(dt, (c.x(), c.y()), agora.hour, agora.toordinal())
        if self.ao_chapeus is not None and (comp.memoria.mudou or comp.colecao.mudou):
            if time.monotonic() - self._t_chapeus >= SALVAR_CHAPEUS_S:
                self._t_chapeus = time.monotonic()
                self.ao_chapeus()
        self._janela.aplicar(s)
        self._aplicar_soltos(s)
        self._aplicar_manchas(s)
        self._aplicar_linhas(s)
        self._aplicar_caixa(s, area)
        animando = False
        if self.projecao is not None:                   # em tela cheia, a projeção também some
            animando = self.projecao.aplicar(None if s.escondido else comp.primeira, comp.cabeca(),
                                             _tupla(area), dt)
        cab = QRect(*(round(v) for v in comp.cabeca()))
        pedido = None
        for aviso in comp.avisos():
            if aviso[0] == "envio":
                self._mandar(*aviso[1:])
            elif aviso[0] == "menu":
                pedido = aviso[1:]
            elif aviso[0] == "primeira_feita":
                if self.ao_primeira_feita is not None:
                    self.ao_primeira_feita()
                if self.projecao is not None:
                    self.projecao.aplicar(None, comp.cabeca(), _tupla(area), dt)
                    self.projecao.feixe.deleteLater()
                    self.projecao.convite.deleteLater()
                    self.projecao.deleteLater()
                    self.projecao = None
        self._passo_form(cab, area, pedido)
        inv = self._inventario
        if inv.aberto:
            if s.escondido:
                inv.fechar(ja=True)
            else:
                inv.passo(dt, cab, area, comp.nomes_fora(), QPointF(c), comp.segurando, comp.k)
        if s.balao is not None and not s.escondido and not inv.aberto and not self._form.aberto:
            self._balao.mostrar(s.balao, cab, area, dt)
        else:
            self._balao.esconder(dt, ja=s.escondido)
        intervalo = intervalo_relogio(s.escondido and comp.tela_cheia, s.repouso, self._balao.saindo,
                                      self.na_bateria and self.economia, animando)
        if self._timer.interval() != intervalo:
            self._timer.setInterval(intervalo)

    # ------------------------------------------------------------ rede e correio
    def ler_rede(self) -> None:
        rede, comp = self.rede, self._comp
        if rede is None:
            return
        comp.definir_rede([(p.id, p.rotulo, p.estado, p.chapeu) for p in rede.pares()], rede.ativa)
        rede.definir_estado(comp.estado_rede)
        rede.definir_chapeu(comp.chapeu_rede)
        for ev in rede.eventos():
            if ev[0] == "chegou":
                comp.chegou_carta(ev[1], ev[2], ev[3], presente=ev[4])
            elif ev[0] in ("enviada", "falhou"):
                comp.carta_resultado(ev[0] == "enviada", ev[1], ev[2])

    def _mandar(self, par: str, tipo: str, itens: list, rotulo: str) -> None:
        """O aviãozinho passou da borda: agora vai pela rede."""
        if not (self.rede is not None and self.rede.enviar(par, itens, tipo)):
            self._comp.carta_resultado(False, rotulo, tipo)

    def _passo_form(self, cab: QRect, area: QRect, pedido=None) -> None:
        """Abre o balão que o Blip pediu; fecha o de um objeto que sumiu."""
        comp, form = self._comp, self._form
        if form.aberto and isinstance(form.contexto, int) and comp.info_solto(form.contexto) is None:
            form.fechar(avisar=False)
        form.vigiar(QCursor.pos(), comp.k, longe=isinstance(form.contexto, int))
        if pedido is None:
            return
        ident, tipo = pedido
        if form.acabou_de_fechar(ident):             # o clique que fechou o balão foi no próprio objeto
            return
        if self._inventario.aberto:
            self._inventario.fechar(ja=True)
        if tipo == "nome":
            self._abrir_nome(cab, area)
            return
        info = comp.info_solto(ident)
        if info is None:
            return
        x, y = info["caixa"]
        alvo = retangulo_alvo(x, y, meia_caixa(info["nome"]) * comp.lado / 26.0 * 0.6)
        if tipo == "escrever":
            self._abrir_papel(ident, info, alvo, area)
        elif tipo == "rabiscar":
            self._abrir_rabisco(ident, info, alvo, area)
        elif tipo == "destinos":
            self._abrir_destinos(ident, info, alvo, area)

    def _abrir_nome(self, cab: QRect, area: QRect) -> None:
        comp = self._comp

        def escolheu(chave: str, texto: str) -> None:
            nome = limpar_nome(texto)
            if chave == "ok" and nome:
                if self.ao_nome is not None:
                    self.ao_nome(nome)
                if self.rede is not None:
                    self.rede.definir_nome(nome)
                comp.nome_escolhido(nome)

        self._form.abrir(cab, area, t("form.nome_titulo"), escolheu, campo="linha",
                         texto=comp.nome_rede, maximo=MAX_NOME, acoes=[(t("form.pronto"), "ok")],
                         aviso=t("form.nome_aviso"))

    def _abrir_papel(self, ident: int, info: dict, alvo: QRect, area: QRect) -> None:
        comp = self._comp
        if info["de"]:
            def leu(chave: str, _texto: str) -> None:
                if chave == "jogar":
                    comp.jogar_fora(ident)
            self._form.abrir(alvo, area, t("form.papel_de", nome=info["de"]), leu, campo="texto",
                             texto=info["texto"] or t("form.em_branco"), so_ler=True,
                             acoes=[(t("form.jogar_fora"), "jogar")], contexto=ident)
            return

        pares = list(comp.pares_rede) if self.rede is not None and comp.rede_ativa else []
        rotulos = dict(pares)

        def escreveu(chave: str, texto: str) -> None:
            comp.escrever_papel(ident, texto)
            if chave.startswith("aviao:"):
                par = chave[6:]
                comp.mandar_aviao(ident, par, rotulos.get(par, "ele"))

        aviso = t("form.papel_aviso_rede") if pares else t("form.papel_aviso")
        self._form.abrir(alvo, area, t("form.papel_titulo"), escreveu, campo="texto", texto=info["texto"],
                         opcoes=[("✈ " + r, "aviao:" + i) for i, r in pares],
                         acoes=[(t("form.pronto"), "ok")], contexto=ident, aviso=aviso)

    def _abrir_rabisco(self, ident: int, info: dict, alvo: QRect, area: QRect) -> None:
        comp = self._comp
        if info["de"]:
            def viu(chave: str, _pontos: str) -> None:
                if chave == "jogar":
                    comp.jogar_fora(ident)
                else:
                    comp.rabisco_visto(ident)
            self._form.abrir(alvo, area, t("form.rabisco_de", nome=info["de"]), viu, campo="rabisco",
                             texto=info["pontos"], so_ler=True, acoes=[(t("form.jogar_fora"), "jogar")],
                             contexto=ident)
            return

        def rabiscou(_chave: str, pontos: str) -> None:
            comp.rabiscar(ident, pontos)

        self._form.abrir(alvo, area, t("form.rabisco_titulo"), rabiscou, campo="rabisco", texto=info["pontos"],
                         acoes=[(t("form.pronto"), "ok")], contexto=ident, aviso=t("form.rabisco_aviso"))

    def _abrir_destinos(self, ident: int, info: dict, alvo: QRect, area: QRect) -> None:
        comp = self._comp
        pares = list(comp.pares_rede)
        rotulos = dict(pares)
        if self.rede is None:
            aviso = t("form.rede_desligada")
        elif not comp.rede_ativa:
            aviso = t("form.rede_nao_abriu")
        elif not pares:
            aviso = t("form.rede_ninguem")
        else:
            vazia = t("form.caixa_vazia") if info["nome"] == "caixa" else t("form.carta_vazia")
            aviso = "" if info["conteudo"] or info["embrulho"] is not None else vazia
        tipo = "caixa" if info["nome"] == "caixa" else "carta"

        def escolheu(chave: str, _texto: str) -> None:
            if chave.startswith("para:"):
                par = chave[5:]
                presente = comp.embrulho_de(ident)
                itens = comp.enviar_carta(ident)
                if itens is not None and not (self.rede is not None
                                              and self.rede.enviar(par, itens, tipo, presente=presente)):
                    comp.carta_resultado(False, rotulos.get(par, "ele"), tipo)
            elif chave == "esvaziar":
                comp.esvaziar_carta(ident)
            elif chave == "jogar":
                comp.jogar_fora(ident)

        acoes = [(t("form.esvaziar"), "esvaziar")] if info["conteudo"] and info["embrulho"] is None else []
        if not info["do_menu"]:                      # a do inventário volta quando ele recolhe
            acoes.append((t("form.jogar_fora"), "jogar"))
        self._form.abrir(alvo, area, t("form.mandar_titulo"), escolheu,
                         opcoes=[(r, "para:" + i) for i, r in pares], acoes=acoes, aviso=aviso,
                         contexto=ident)

    def abrir_inventario(self) -> None:
        """Botão direito na cabeça: abre o inventário (no lugar do balão) ao lado dele."""
        comp = self._comp
        if self._inventario.aberto:                  # botão direito de novo: fecha
            self._inventario.fechar()
            return
        if comp.mundo.sumido or comp.atualizando:   # atualizando: nada de inventário
            return
        comp.menu_aberto()
        area = self._area or QGuiApplication.primaryScreen().availableGeometry()
        self._balao.esconder(ja=True)
        self._inventario.abrir(QRect(*(round(v) for v in comp.cabeca())), area, comp.nomes_fora())

    def proprias(self) -> set[int]:
        """As janelas do próprio Blip (nunca são "a janela ativa" dele)."""
        ws = [self._janela, self._balao, self._inventario, self._form, *([self._caixa] if self._caixa else []),
              *self._soltos.values(), *self._manchas.values(),
              *self._linhas.values()]
        return {int(w.winId()) for w in ws}

    def alternar_guardado(self) -> None:
        """Atalho global / bandeja: some já; de novo, volta (o relógio não salta)."""
        comp = self._comp
        estava = comp.tela_cheia
        comp.alternar_guardado()
        if estava and not comp.tela_cheia:
            self._relogio.restart()
            self._timer.start(QUADRO_MS)

    def ler_tela(self) -> None:
        self._ler_telas()
        if self.tela is None:
            return
        q = self._qtela or QGuiApplication.primaryScreen()
        g = q.geometry()
        escala, origem = q.devicePixelRatio(), (float(g.x()), float(g.y()))
        comp = self._comp
        estava = comp.tela_cheia
        try:
            ativa = self.tela.janela_ativa(escala, origem)
            comp.definir_janela_ativa(ativa)
            apoio = comp.mundo.apoio
            if apoio is not None and (ativa is None or ativa.hwnd != apoio):
                comp.definir_janela_apoio(self.tela.janela(apoio, escala, origem))
        except OSError:
            pass
        if estava and not comp.tela_cheia:   # voltou: o tempo do relógio lento não vira salto
            self._relogio.restart()
            self._timer.start(QUADRO_MS)
        self._lidos.add("tela")

    def ler_sinais(self) -> None:
        if self.sinais is None:
            return
        try:
            leitura = self.sinais.ler()
        except OSError:
            return
        self._lidos.add("sinais")
        self._comp.definir_sinais(leitura.volume, leitura.caps, leitura.copias, leitura.spotify,
                                  leitura.microfone, leitura.camera, leitura.aviso)
        self._comp.definir_ocioso(leitura.ocioso)
        if leitura.bateria is not None:
            self.na_bateria = leitura.bateria
        self._ler_tema()                                # no máximo 1×/min (LER_TEMA_S)

    def _aplicar_caixa(self, s, area: QRect) -> None:
        """A caixa da abertura: uma janela enquanto ela existe."""
        if s.caixa is not None:
            if self._caixa is None:
                self._caixa = JanelaCaixa(self._comp)
            self._caixa.aplicar(s.caixa, area.top())
        elif self._caixa is not None:
            self._caixa.close()
            self._caixa.deleteLater()
            self._caixa = None

    def _aplicar_manchas(self, s) -> None:
        """Uma janelinha (transparente ao mouse) por mancha de tinta; em tela cheia, nenhuma."""
        vivas = set()
        for m in ([] if s.escondido else s.manchas):
            vivas.add(m.id)
            j = self._manchas.get(m.id)
            if j is None:
                j = self._manchas[m.id] = JanelaMancha(s.lado)
            j.aplicar(m)
        for ident in [i for i in self._manchas if i not in vivas]:
            j = self._manchas.pop(ident)
            j.close()
            j.deleteLater()

    def _aplicar_linhas(self, s) -> None:
        """Uma janelinha por linha de pipa (viva ou sumindo); em tela cheia, nenhuma."""
        vivas = set()
        for l in ([] if s.escondido else s.linhas):
            vivas.add(l.id)
            j = self._linhas.get(l.id)
            if j is None:
                j = self._linhas[l.id] = JanelaLinha(self._comp, s.lado)
            j.aplicar(l)
        for ident in [i for i in self._linhas if i not in vivas]:
            j = self._linhas.pop(ident)
            j.close()
            j.deleteLater()

    def _aplicar_soltos(self, s) -> None:
        """Uma janelinha por adereço solto: nasce quando ele sai da mão e
        fecha quando ele some."""
        vivos = set()
        for solto in s.soltos:
            vivos.add(solto.id)
            j = self._soltos.get(solto.id)
            if j is None:
                j = self._soltos[solto.id] = JanelaAdereco(self._comp, solto.id, solto.nome, s.lado)
            j.aplicar(solto)
        for ident in [i for i in self._soltos if i not in vivos]:
            j = self._soltos.pop(ident)
            j.close()
            j.deleteLater()


class Aplicador:
    """Uma opção mudou (bandeja, janela de opções, primeira abertura): confere, grava e
    aplica o efeito. `aplicar_tudo` na abertura põe a config inteira em vigor."""

    def __init__(self, cfg, caminho: str, comp, motor, ligar_rede, atalho, app):
        self.cfg, self.caminho, self.comp, self.motor = cfg, caminho, comp, motor
        self.ligar_rede, self.atalho, self.app = ligar_rede, atalho, app

    def mudar(self, campo: str, valor) -> bool:
        if not opcoes.mudar(self.cfg, campo, valor):
            return False
        try:
            salvar_config(self.caminho, self.cfg)
        except OSError:
            pass
        self.aplicar(campo)
        return True

    def aplicar_tudo(self) -> None:
        for o in opcoes.OPCOES:
            self.aplicar(o.campo)

    def aplicar(self, campo: str) -> None:
        v, comp, motor = getattr(self.cfg, campo), self.comp, self.motor
        if campo == "silenciado":
            comp.silenciar(v)
        elif campo == "frequencia":
            comp.definir_frequencia(v)
        elif campo == "agitacao":
            comp.definir_agitacao(v)
        elif campo == "tamanho":
            if comp.lado != TAMANHOS[v]:
                comp.definir_lado(TAMANHOS[v])
        elif campo == "rede_ligada":
            self.ligar_rede(v)
        elif campo == "ler_spotify":
            if motor.sinais is not None:
                motor.sinais.ler_spotify = v
        elif campo == "ler_programa":
            if motor.tela is not None:
                motor.tela.ler_programa = v
        elif campo == "reuniao":
            comp.recolhimento.ligado = v
        elif campo == "economia":
            motor.economia = v
        elif campo == "procurar_versao":
            motor.procurar_versao = v
        elif campo == "atalho":
            if v:
                self.atalho.registrar(self.app)     # combinação ocupada: segue sem atalho
            else:
                self.atalho.soltar()
        elif campo == "tema_balao":
            motor.definir_tema_balao(v)
        elif campo == "idioma":
            textos.definir_idioma(v)                # menus já abertos mudam ao reabrir o Blip


def _guardar_rotina(caminho: str, cfg, comp: Comportamento) -> None:
    cfg.rotina = dict(comp.ocasioes.feitos)
    try:
        salvar_config(caminho, cfg)
    except OSError:
        pass                                            # sem permissão: ele só repete amanhã


def _guardar_chapeus(caminho: str, cfg, comp: Comportamento) -> None:
    col = comp.colecao
    cfg.memoria = comp.memoria.para_salvar()
    cfg.chapeus = list(col.chapeus)
    cfg.chapeu_dono = col.dono
    cfg.chapeu_cabeca = col.cabeca
    cfg.chapeu_cabeca_dia = col.cabeca_dia
    cfg.pendentes = list(col.pendentes)
    try:
        salvar_config(caminho, cfg)
    except OSError:
        return                                          # não gravou: as marcas ficam e tenta de novo depois
    comp.memoria.mudou = False
    col.mudou = False


def _instalar(cfg, caminho: str, versao: str, setup: str) -> bool:
    """Ele já saiu pela borda de cima: grava para onde foi, roda o instalador e fecha.
    Se o instalador nem abre, desfaz e devolve False (quem chamou avisa a falha)."""
    cfg.atualizando_para = versao
    try:
        salvar_config(caminho, cfg)
    except OSError:
        pass
    flags = getattr(subprocess, "DETACHED_PROCESS", 0) | getattr(subprocess, "CREATE_NEW_PROCESS_GROUP", 0)
    try:
        subprocess.Popen(comando_instalar(setup), creationflags=flags, close_fds=True)
    except OSError:                                     # não deu nem para começar: ele volta
        cfg.atualizando_para = ""
        try:
            salvar_config(caminho, cfg)
        except OSError:
            pass
        return False
    QApplication.quit()
    return True


def main() -> int:
    instalado = getattr(sys, "frozen", False)
    if instalado and not instancia_unica():
        return 0                                        # já tem um Blip aberto
    registro.iniciar(registro.pasta_padrao(), __version__)   # erro sem console vai para o log
    app = QApplication(sys.argv)
    app.setQuitOnLastWindowClosed(False)
    caminho = caminho_padrao()
    cfg = carregar_config(caminho)
    textos.definir_idioma(cfg.idioma)                   # antes de qualquer menu ou balão
    nova, falhou = versao_na_abertura(cfg, __version__)
    if cfg.atualizando_para:
        cfg.atualizando_para = ""
        try:
            salvar_config(caminho, cfg)
        except OSError:
            pass
    falas = carregar_falas(caminho_falas())
    tela = app.primaryScreen()
    comp = Comportamento(_tupla(tela.availableGeometry()), TAMANHOS[cfg.tamanho], Banco(falas),
                         monitor=_tupla(tela.geometry()))
    comp.silenciar(cfg.silenciado)
    comp.definir_frequencia(cfg.frequencia)
    comp.definir_agitacao(cfg.agitacao)
    comp.memoria = Memoria(cfg.memoria)
    ultimo_dia = comp.memoria.valor("ultimo_dia")       # antes de contar hoje: os dias fora
    aproximar_dia_instalado(cfg, datetime.now().toordinal(), comp.memoria.valor("dias"), ultimo_dia)
    comp.colecao = Colecao(cfg.chapeus, cfg.chapeu_dono, cfg.chapeu_cabeca, cfg.chapeu_cabeca_dia,
                           cfg.pendentes)
    agora = datetime.now()
    comp.definir_agora(agora)                           # o dia certo antes de escolher o chapéu
    hoje = agora.toordinal()
    de_hoje = comp.colecao.chapeu_do_dia(hoje, chapeu_do_dia(agora.date()))
    if de_hoje:
        comp.vestir_chapeu(de_hoje, pop=False)
        comp.colecao.vestir(de_hoje, hoje)
    comp.anunciar_versao(nova, falhou)                  # voltou de uma atualização?
    comp.esperar_abertura()                             # a entrada espera ler a tela e os sinais
    comp.ocasioes.carregar(cfg.rotina)                  # a rotina do dia lembra o que já fez hoje
    if not cfg.id_rede:
        cfg.id_rede = novo_id_rede()
        try:
            salvar_config(caminho, cfg)
        except OSError:
            pass
    comp.definir_nome(cfg.nome, perguntar=cfg.rede_ligada)   # com rede e sem nome, ele pergunta
    comp.ocasioes.ao_marcar = lambda: _guardar_rotina(caminho, cfg, comp)
    janela = JanelaBlip(comp)
    balao = JanelaBalao()
    atualizador = Atualizador(__version__, os.path.join(tempfile.gettempdir(), "BlipUpdate")) if instalado else None
    motor = Motor(comp, janela, balao)

    def ligar_rede(sim: bool) -> None:
        """A rede só abre se a pessoa ligar (em rede de empresa: firewall, TI, quem manda o quê)."""
        if sim and motor.rede is None:
            rede = Rede(cfg.id_rede, nome_do_pc(), cfg.nome)
            rede.definir_bloqueados(cfg.bloqueados)
            rede.iniciar()                              # não abriu: ele só fica sozinho
            motor.rede = rede
            comp.definir_nome(cfg.nome, perguntar=True)
        elif not sim and motor.rede is not None:
            motor.rede.parar()
            motor.rede = None
            comp.definir_rede([], False)

    if sys.platform == "win32":
        motor.tela = TelaWin(motor.proprias)
        motor.sinais = SinaisWin()
    atalho = AtalhoWin(motor.alternar_guardado)
    aplicador = Aplicador(cfg, caminho, comp, motor, ligar_rede, atalho, app)
    janela_opcoes = JanelaOpcoes(cfg, aplicador.mudar)
    bandeja = Bandeja(comp, cfg, caminho, versao=__version__, instalado=instalado,
                      ao_procurar=atualizador.procurar_agora if atualizador else None,
                      ao_mudar=aplicador.mudar, ao_esconder=motor.alternar_guardado,
                      ao_opcoes=janela_opcoes.abrir,
                      pares_rede=lambda: [(p.id, p.rotulo) for p in motor.rede.pares()] if motor.rede else [],
                      ao_bloquear=lambda ids: motor.rede is not None and motor.rede.definir_bloqueados(ids))
    bandeja.show()
    motor.atualizador = atualizador
    motor.ao_instalar = lambda versao, setup: _instalar(cfg, caminho, versao, setup)

    def guardar_nome(nome: str) -> None:
        cfg.nome = nome
        try:
            salvar_config(caminho, cfg)
        except OSError:
            pass

    motor.ao_nome = guardar_nome
    motor.ao_chapeus = lambda: _guardar_chapeus(caminho, cfg, comp)
    aplicador.aplicar_tudo()                            # rede, atalho, reunião, privacidade...
    app.aboutToQuit.connect(atalho.soltar)
    app.atalho, app.opcoes = atalho, janela_opcoes
    app.aboutToQuit.connect(lambda: ligar_rede(False))
    app.aboutToQuit.connect(lambda: _guardar_chapeus(caminho, cfg, comp))
    if not cfg.primeira_vez_feita:                      # chega desligado numa caixa; liga no clique
        motor.projecao = JanelaProjecao(cfg, aplicador.mudar)
        motor.ao_primeira_feita = lambda: terminar_primeira_vez(comp, cfg, caminho, datetime.now(),
                                                                len(app.screens()))
        motor.abrir_quando_ler(comp.iniciar_primeira_vez)
    else:
        motor.abrir_quando_ler(lambda: abrir_do_dia(
            comp, cfg, caminho, datetime.now(), len(app.screens()), versao_nova=bool(nova or falhou),
            quieto=quieto_agora(comp), ultimo_dia=ultimo_dia))   # cada dia ele chega de um jeito
    motor.quadro()
    app.motor = motor
    return app.exec()
