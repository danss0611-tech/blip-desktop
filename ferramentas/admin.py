"""Menu admin do Blip: abre o Blip pelo código com um painel de testes ao lado.

  python ferramentas/admin.py              config separada (admin-config.json), não mexe no seu Blip
  python ferramentas/admin.py --config-real   usa a config de verdade (%APPDATA%\\BlipDesktop\\config.json)
  python ferramentas/admin.py --sem-rede      não aparece para os outros Blips da rede

Não muda nada em `blip_desktop/`: troca o `Motor` do app por um que abre o painel e
deixa fingir a data. Só para teste, não vai no instalador.
"""
from __future__ import annotations

import os
import sys
from datetime import date, datetime, timedelta

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, RAIZ)

from PySide6.QtCore import Qt, QTimer  # noqa: E402
from PySide6.QtWidgets import (QComboBox, QDateEdit, QGridLayout, QHBoxLayout, QLabel,  # noqa: E402
                               QLineEdit, QListWidget, QPushButton, QSpinBox, QTabWidget,
                               QVBoxLayout, QWidget)

from blip_desktop import app as app_mod  # noqa: E402
from blip_desktop import chapeus as _chapeus  # noqa: E402
from blip_desktop import config as config_mod  # noqa: E402
from blip_desktop import entradas as _entradas  # noqa: E402
from blip_desktop.datas import DATAS  # noqa: E402
from blip_desktop.fase import FASES  # noqa: E402
from blip_desktop.diretor import Evento  # noqa: E402
from blip_desktop.rosto import Humor  # noqa: E402
from blip_desktop.segredos import DIAS_TOUCA  # noqa: E402

# ------------------------------------------------------------------ data fingida
_desvio = timedelta(0)


class _Relogio(datetime):
    """datetime.now() com o desvio do painel (o app pega a data daqui a cada quadro)."""

    @classmethod
    def now(cls, tz=None):
        r = datetime.now(tz) + _desvio
        return datetime(r.year, r.month, r.day, r.hour, r.minute, r.second, r.microsecond, r.tzinfo)


def fingir_data(d: date | None, hora: int | None = None) -> None:
    global _desvio
    if d is None:
        _desvio = timedelta(0)
        return
    agora = datetime.now()
    alvo = datetime.combine(d, agora.time())
    if hora is not None:
        alvo = alvo.replace(hour=hora)
    _desvio = alvo - agora


# ------------------------------------------------------------------ painel
def _botao(texto: str, acao) -> QPushButton:
    b = QPushButton(texto)
    b.clicked.connect(acao)
    return b


def _grade(botoes: list[QPushButton], colunas: int = 3) -> QWidget:
    w = QWidget()
    g = QGridLayout(w)
    g.setContentsMargins(0, 0, 0, 0)
    for i, b in enumerate(botoes):
        g.addWidget(b, i // colunas, i % colunas)
    return w


class Painel(QWidget):
    def __init__(self, comp, motor):
        super().__init__(None, Qt.WindowType.Tool | Qt.WindowType.WindowStaysOnTopHint)
        self.comp, self.motor = comp, motor
        self.setWindowTitle("Blip • admin")
        self.resize(460, 560)
        lay = QVBoxLayout(self)
        self.status = QLabel()
        self.status.setWordWrap(True)
        self.status.setStyleSheet("font-family: Consolas, monospace; font-size: 11px;")
        lay.addWidget(self.status)
        lay.addWidget(_botao("Parar cena / calar", self.parar))
        abas = QTabWidget()
        abas.addTab(self._aba_cenas(), "Cenas")
        abas.addTab(self._aba_chapeus(), "Chapéus")
        abas.addTab(self._aba_humor(), "Caras")
        abas.addTab(self._aba_falas(), "Falas")
        abas.addTab(self._aba_memoria(), "Memória")
        abas.addTab(self._aba_convivio(), "Convívio")
        abas.addTab(self._aba_extras(), "Extras")
        lay.addWidget(abas, 1)
        self.aviso = QLabel()
        self.aviso.setStyleSheet("color: #a33;")
        lay.addWidget(self.aviso)
        t = QTimer(self)
        t.timeout.connect(self.atualizar)
        t.start(300)
        self.atualizar()

    # ---------------------------------------------------------- utilidades
    def avisar(self, texto: str) -> None:
        self.aviso.setText(texto)
        QTimer.singleShot(4000, lambda: self.aviso.text() == texto and self.aviso.setText(""))

    def parar(self) -> None:
        self.comp.diretora.cancelar("admin")
        self.comp.locutor.calar()

    def atualizar(self) -> None:
        c = self.comp
        col = c.colecao
        ativa = c.diretora.ativa.name if c.diretora.ativa else "—"
        data = _Relogio.now().strftime("%d/%m/%Y %H:%M") + (" (fingida)" if _desvio else "")
        self.status.setText(
            f"cena: {ativa}   estado: {c.mundo.estado}   sono: {c._sono}\n"
            f"cabeça: {c.chapeu.modelo if c.chapeu.lugar != 'fora' else '—'} ({c.chapeu.lugar})   "
            f"dono: {col.dono or '—'}\n"
            f"ganhos: {', '.join(col.chapeus) or '—'}\n"
            f"pendentes: {', '.join(col.pendentes) or '—'}\n"
            f"fase: {c.fase.nome}   afeto: {c.vinculo.afeto} ({c.vinculo.faixa})   "
            f"dias de uso: {c.memoria.valor('dias')}\n"
            f"item pendente: {', '.join(c.progressao.pendente() or ()) or '—'}\n"
            f"data: {data}")
        if self._aba_mem_visivel():
            self._preencher_memoria()

    # ---------------------------------------------------------- cenas
    def _aba_cenas(self) -> QWidget:
        w = QWidget()
        lay = QVBoxLayout(w)
        self.lista_cenas = QListWidget()
        fora = {Evento.OCASIAO, Evento.ATUALIZAR}
        for ev in Evento:
            if ev not in fora:
                self.lista_cenas.addItem(ev.name)
        self.lista_cenas.itemDoubleClicked.connect(lambda _: self.encenar())
        lay.addWidget(QLabel("Duplo clique para encenar (cancela a cena atual)."))
        lay.addWidget(self.lista_cenas, 1)
        lay.addWidget(_botao("Encenar", self.encenar))
        return w

    def encenar(self) -> None:
        item = self.lista_cenas.currentItem()
        if item is None:
            return
        ev = Evento[item.text()]
        c = self.comp
        c.diretora.cancelar("admin")
        if c._sono != "acordado":
            c.chamar()
        if ev in (Evento.SKATE, Evento.PIPA, Evento.GUARDAR, Evento.BUSCAR_CHAPEU, Evento.CHAPEU_NOVO,
                  Evento.TROCAR_CHAPEU, Evento.AVIAO_REDE):
            self.avisar(f"{ev.name} precisa de condição (objeto no chão, chapéu...); tentando assim mesmo")
        if not c.encenar(ev):
            self.avisar(f"{ev.name} não começou (ele não está livre: no ar, arrastado, falando?)")

    # ---------------------------------------------------------- chapéus
    def _aba_chapeus(self) -> QWidget:
        w = QWidget()
        lay = QVBoxLayout(w)
        g = QGridLayout()
        for i, ch in enumerate(_chapeus.CHAPEUS):
            g.addWidget(QLabel(f"{ch.rotulo} ({ch.id})"), i, 0)
            g.addWidget(_botao("Ganhar", lambda _=False, id=ch.id: self.ganhar(id)), i, 1)
            g.addWidget(_botao("Vestir", lambda _=False, id=ch.id: self.vestir(id)), i, 2)
            g.addWidget(_botao("Cair do céu", lambda _=False, id=ch.id: self.do_ceu(id)), i, 3)
        lay.addLayout(g)
        lay.addWidget(_grade([
            _botao("Tirar da cabeça", lambda: self.comp.trocar_chapeu("")),
            _botao("Troca sorteada", lambda: self._cena(Evento.TROCAR_CHAPEU)),
            _botao("Ganhar todos", self.ganhar_todos),
            _botao("Zerar coleção", self.zerar_colecao),
        ], 2))
        lay.addWidget(QLabel("<b>Segredos</b>"))
        lay.addWidget(_grade([
            _botao("Cutucar 7× (boné)", lambda: self.comp._segredos_passo("cutucada_7")),
            _botao(f"{DIAS_TOUCA} dias de sono (touca)", self.sono_touca),
        ], 2))
        lay.addWidget(QLabel("“Ganhar” põe na fila: a cena do chapéu novo roda quando ele estiver livre no chão."))
        lay.addStretch(1)
        return w

    def ganhar(self, id: str) -> None:
        if not self.comp.colecao.ganhar(id):
            self.avisar(f"{id} já foi ganho (use Zerar coleção para ver a cena de novo)")

    def ganhar_todos(self) -> None:
        for ch in _chapeus.CHAPEUS:
            self.comp.colecao.ganhar(ch.id)

    def vestir(self, id: str) -> None:
        col = self.comp.colecao
        if id not in col.chapeus:
            col.chapeus.append(id)
            col.mudou = True
        self.comp.trocar_chapeu(id)

    def do_ceu(self, id: str) -> None:
        c = self.comp
        c.chapeu_do_ceu(id, c.mundo.x)

    def zerar_colecao(self) -> None:
        c = self.comp
        col = c.colecao
        col.chapeus.clear()
        col.pendentes.clear()
        col.dono = col.cabeca = ""
        col.cabeca_dia = 0
        col.mudou = True
        if c.chapeu.lugar != "fora":
            c.chapeu.tirar()

    def sono_touca(self) -> None:
        m = self.comp.memoria
        m._por("dias_sono_longo", max(m.valor("dias_sono_longo"), DIAS_TOUCA))
        m.mudou = True
        self.comp._segredos_passo(None)

    def _cena(self, ev: Evento) -> None:
        self.comp.diretora.cancelar("admin")
        if not self.comp.encenar(ev):
            self.avisar(f"{ev.name} não começou")

    # ---------------------------------------------------------- caras
    def _aba_humor(self) -> QWidget:
        bs = [_botao(h.name.lower(), lambda _=False, h=h: self.comp.reagir(h, 3.0)) for h in Humor]
        w = QWidget()
        lay = QVBoxLayout(w)
        lay.addWidget(QLabel("Mostra a cara por 3 s."))
        lay.addWidget(_grade(bs, 3))
        lay.addStretch(1)
        return w

    # ---------------------------------------------------------- falas
    def _aba_falas(self) -> QWidget:
        w = QWidget()
        lay = QVBoxLayout(w)
        self.filtro = QLineEdit()
        self.filtro.setPlaceholderText("filtrar gatilhos...")
        self.lista_falas = QListWidget()
        self._gatilhos = sorted(self.comp.banco._por)
        self.lista_falas.addItems(self._gatilhos)
        self.filtro.textChanged.connect(self._filtrar)
        self.lista_falas.itemDoubleClicked.connect(lambda _: self.falar())
        lay.addWidget(self.filtro)
        lay.addWidget(self.lista_falas, 1)
        lay.addWidget(_botao("Falar (duplo clique também)", self.falar))
        return w

    def _filtrar(self, txt: str) -> None:
        self.lista_falas.clear()
        self.lista_falas.addItems([g for g in self._gatilhos if txt.lower() in g.lower()])

    def falar(self) -> None:
        item = self.lista_falas.currentItem()
        if item is None:
            return
        c = self.comp
        c.locutor.calar()
        valores = {"nome": "Teste", "quantos": 10, "versao": "9.9.9", "n": 3}
        try:
            ok = c.dizer(item.text(), **valores)
        except (KeyError, IndexError, ValueError) as e:
            self.avisar(f"fala precisa de outro valor: {e}")
            return
        if not ok:
            self.avisar("não falou (silenciado, tela cheia ou ocupado?)")

    # ---------------------------------------------------------- memória
    def _aba_memoria(self) -> QWidget:
        self._mem_w = w = QWidget()
        lay = QVBoxLayout(w)
        self.lista_mem = QListWidget()
        lay.addWidget(self.lista_mem, 1)
        h = QHBoxLayout()
        self.mem_nome = QComboBox()
        self.mem_nome.setEditable(True)
        self.mem_valor = QSpinBox()
        self.mem_valor.setRange(0, 1_000_000)
        h.addWidget(self.mem_nome, 1)
        h.addWidget(self.mem_valor)
        h.addWidget(_botao("Gravar", self.gravar_memoria))
        lay.addLayout(h)
        lay.addWidget(QLabel("Marcos (ex.: 10ª vez) são comentados quando o contador passa deles."))
        return w

    def _aba_mem_visivel(self) -> bool:
        return getattr(self, "_mem_w", None) is not None and self._mem_w.isVisible()

    def _preencher_memoria(self) -> None:
        dados = self.comp.memoria.para_salvar()
        linhas = [f"{k} = {v}" for k, v in sorted(dados.items())]
        if [self.lista_mem.item(i).text() for i in range(self.lista_mem.count())] != linhas:
            self.lista_mem.clear()
            self.lista_mem.addItems(linhas)
            atual = self.mem_nome.currentText()
            self.mem_nome.clear()
            self.mem_nome.addItems(sorted(dados))
            self.mem_nome.setCurrentText(atual)

    def gravar_memoria(self) -> None:
        nome = self.mem_nome.currentText().strip()
        if not nome:
            return
        m = self.comp.memoria
        m._por(nome, self.mem_valor.value())
        m.mudou = True

    # ---------------------------------------------------------- convívio (plano de continuidade)
    def _aba_convivio(self) -> QWidget:
        """Fases, vínculo, ritmo e progressão sem esperar dias."""
        w = QWidget()
        lay = QVBoxLayout(w)
        c = self.comp
        h = QHBoxLayout()
        self.afeto = QSpinBox()
        self.afeto.setRange(0, 100)
        self.afeto.setValue(c.vinculo.afeto)
        h.addWidget(QLabel("<b>Afeto</b>"))
        h.addWidget(self.afeto)
        h.addWidget(_botao("Usar", lambda: c.memoria.definir("afeto", self.afeto.value())))
        lay.addLayout(h)
        h = QHBoxLayout()
        self.fase = QComboBox()
        self.fase.addItems(list(FASES))
        h.addWidget(QLabel("<b>Fase</b>"))
        h.addWidget(self.fase, 1)
        h.addWidget(_botao("Forçar fase", lambda: c.fase.forcar(self.fase.currentText(), c._t)))
        lay.addLayout(h)
        lay.addWidget(_grade([
            _botao("Avançar 1 dia de uso", self.avancar_dia),
            _botao("Começar como novo", self.progressao_nova),
            _botao("Liberar todos os itens", lambda: c.memoria.definir("progressao_dia", 10)),
            _botao("Voltou da pausa", lambda: c.ocasioes.sinal(c._t, "voltou_pausa")),
            _botao("Voltou do almoço", lambda: c.ocasioes.sinal(c._t, "voltou_almoco")),
            _botao("Muito foco (na pausa)", lambda: c.ocasioes.sinal(c._t, "muito_foco")),
            _botao("Abrir depois de 4 dias", self.abrir_dias_fora),
            _botao("Fala de apego", lambda: c.dizer("apego")),
        ], 2))
        lay.addWidget(QLabel("O item novo chega numa caixa na próxima pausa (mouse e teclado "
                             "parados por 15 s)."))
        lay.addStretch(1)
        return w

    def avancar_dia(self) -> None:
        """Um dia de uso a mais: a data fingida vai para o dia seguinte (o próximo quadro conta)."""
        fingir_data(_Relogio.now().date() + timedelta(days=1))

    def progressao_nova(self) -> None:
        """Como quem acabou de instalar: só os três primeiros itens, no dia 1 de uso."""
        m = self.comp.memoria
        m.definir("progressao_migrada", 1)
        m.definir("progressao_dia", 1)
        m._por("dias", 1)

    def abrir_dias_fora(self) -> None:
        self.comp.esperar_abertura()
        self.comp.abrir("subir", 4)

    # ---------------------------------------------------------- extras
    def _aba_extras(self) -> QWidget:
        w = QWidget()
        lay = QVBoxLayout(w)
        c = self.comp
        lay.addWidget(_grade([
            _botao("Chamar o Blip", c.chamar),
            _botao("Abrir inventário", self.motor.abrir_inventario),
            _botao("Pedir o nome", c.pedir_nome_agora),
            _botao("Chegou carta", lambda: self._chegou("carta")),
            _botao("Chegou caixa", lambda: self._chegou("caixa")),
            _botao("Chegou presente", lambda: self._chegou("caixa", presente=0)),
            _botao("Chegou aviãozinho", lambda: self._chegou("aviao")),
            _botao("Fingir atualização", self.fingir_atualizacao),
            _botao("Já atualizei (fala)", lambda: c.anunciar_versao("9.9.9", False)),
            _botao("Rever a primeira vez", self.rever_primeira),
        ], 3))
        h = QHBoxLayout()
        self.entrada = QComboBox()
        self.entrada.addItems([e.id for e in _entradas.TABELA] + list(_entradas.TIPOS_FORA)[:2])
        h.addWidget(QLabel("<b>Entrada</b>"))
        h.addWidget(self.entrada, 1)
        h.addWidget(_botao("Forçar entrada", self.forcar_entrada))
        lay.addLayout(h)
        lay.addWidget(QLabel("<b>Data fingida</b> (datas especiais, troca do dia, rotina)"))
        h = QHBoxLayout()
        self.data = QDateEdit(date.today())
        self.data.setCalendarPopup(True)
        self.hora = QSpinBox()
        self.hora.setRange(0, 23)
        self.hora.setValue(datetime.now().hour)
        self.hora.setSuffix(" h")
        h.addWidget(self.data)
        h.addWidget(self.hora)
        h.addWidget(_botao("Usar", lambda: fingir_data(self.data.date().toPython(), self.hora.value())))
        h.addWidget(_botao("Hoje", lambda: fingir_data(None)))
        lay.addLayout(h)
        atalhos = []
        for d in DATAS:
            alvo = next(date(date.today().year, m, dd) for m in range(1, 13) for dd in range(1, 29 if m == 2 else 31)
                        if d.ativa(date(date.today().year, m, dd)))
            atalhos.append(_botao(f"{d.id} ({alvo:%d/%m})", lambda _=False, a=alvo: fingir_data(a)))
        atalhos.append(_botao("Amanhã", lambda: fingir_data(_Relogio.now().date() + timedelta(days=1))))
        lay.addWidget(_grade(atalhos, 3))
        lay.addStretch(1)
        return w

    def rever_primeira(self) -> None:
        """A primeira vez de novo, do começo (a caixa cai, ele desligado). As escolhas da projeção
        não gravam nada e o fim não marca a config (é só para ver)."""
        from blip_desktop.janela_projecao import JanelaProjecao
        m = self.motor
        if m.projecao is None:
            m.projecao = JanelaProjecao(config_mod.Config(), lambda campo, valor: None)
        m.ao_primeira_feita = None
        self.comp.iniciar_primeira_vez()

    def forcar_entrada(self) -> None:
        """Esconde e chega com a entrada escolhida (sem passar pelo sorteio nem gravar)."""
        self.comp.esperar_abertura()
        self.comp.abrir(self.entrada.currentText())

    def _chegou(self, tipo: str, presente: int | None = None) -> None:
        itens = [{"tipo": "papel", "texto": "Oi! Carta de teste do menu admin."}]
        if tipo == "caixa":
            itens = [{"tipo": "bola"}, {"tipo": "livro"}]
        if not self.comp.chegou_carta("Admin", itens, tipo=tipo, presente=presente):
            self.avisar("não chegou (já tem coisa demais esperando na tela)")

    def fingir_atualizacao(self) -> None:
        """Roda a cena de atualização sem baixar nada (ela fica esperando e depois falha e volta)."""
        self.comp.definir_atualizacao("baixando", "9.9.9")
        QTimer.singleShot(6000, lambda: self.comp.definir_atualizacao("falhou"))


# ------------------------------------------------------------------ ligação com o app
class _MotorAdmin(app_mod.Motor):
    def __init__(self, comp, janela, balao):
        super().__init__(comp, janela, balao)
        self.painel = Painel(comp, self)
        self.painel.show()


def main(argv: list[str]) -> int:
    app_mod.Motor = _MotorAdmin
    app_mod.datetime = _Relogio
    if "--config-real" not in argv:
        caminho = os.path.join(os.path.dirname(config_mod.caminho_padrao()), "admin-config.json")
        app_mod.caminho_padrao = lambda: caminho
        print(f"admin: config separada em {caminho}")
    if "--sem-rede" in argv:
        app_mod.Rede.iniciar = lambda self: None
    return app_mod.main()


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
