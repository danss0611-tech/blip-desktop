"""A projeção da primeira vez (janela_projecao.py): logo, apresentação e ajustes num painel de
luz acima dele, com campos Qt de verdade; o feixe e o convite não pegam clique."""
import json
import os

from PySide6.QtCore import QPoint, Qt
from PySide6.QtGui import QKeyEvent, QMouseEvent
from PySide6.QtWidgets import QAbstractButton, QApplication, QLabel

from blip_desktop import opcoes
from blip_desktop import primeira_vez as pv
from blip_desktop.config import Config
from blip_desktop.janela_projecao import JanelaProjecao
from blip_desktop.primeira_vez import PrimeiraVez

_app = QApplication.instance() or QApplication([])
RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CABECA = (930.0, 900.0, 60.0, 40.0)
AREA = (0.0, 0.0, 1920.0, 1040.0)
DT = 1 / 60


def ligada(estado="logo"):
    p = PrimeiraVez()
    p.passo(0.1)
    p.caixa_abriu()
    p.ligar()
    for _ in range(round(pv.LIGANDO_S / DT) + 2):
        p.passo(DT)
    assert p.estado == "logo"
    if estado != "logo":
        p.pular()
    if estado == "opcoes":
        p.pular()
    return p


def montar(p, cfg=None):
    cfg = cfg or Config()
    mud = []

    def ao_mudar(c, v):
        mud.append((c, v))
        opcoes.mudar(cfg, c, v)
    j = JanelaProjecao(cfg, ao_mudar)
    for w in (j, j.feixe, j.convite):
        w.setAttribute(Qt.WidgetAttribute.WA_DontShowOnScreen)
    j.aplicar(p, CABECA, AREA, DT)
    return j, cfg, mud


def andar(j, p, s):
    for _ in range(round(s / DT)):
        p.passo(DT)
        j.aplicar(p, CABECA, AREA, DT)


def tecla(j, k):
    QApplication.sendEvent(j, QKeyEvent(QKeyEvent.Type.KeyPress, k, Qt.KeyboardModifier.NoModifier))


def test_logo_pula_no_clique_e_apresentacao_avanca_ate_os_ajustes():
    p = ligada()
    j, _, _ = montar(p)
    assert j.isVisible() and j.pagina == "logo"
    meio = j.rect().center()
    QApplication.sendEvent(j, QMouseEvent(QMouseEvent.Type.MouseButtonPress, meio, j.mapToGlobal(meio),
                                          Qt.MouseButton.LeftButton, Qt.MouseButton.LeftButton,
                                          Qt.KeyboardModifier.NoModifier))
    j.aplicar(p, CABECA, AREA, DT)
    assert p.estado == "apresentacao" and j.pagina == "apresentacao"
    for i in range(pv.TELAS):
        assert p.tela == i + 1 and j.pontos_apresentacao.atual == i
        j.botao_avancar.click()
        j.aplicar(p, CABECA, AREA, DT)
    assert p.estado == "opcoes" and j.pagina == "opcoes"
    assert j.pontos_opcoes.atual == pv.TELAS


def test_texto_inteiro_de_uma_vez_e_titulo_proprio():
    """Sem letra a letra (não é ele falando): a tela aparece inteira, só com uma transparência
    curta."""
    p = ligada("apresentacao")
    j, _, _ = montar(p)
    assert j.texto_apresentacao.text() == j.texto_apresentacao.text().strip() != ""
    assert j.titulo_apresentacao.text() != ""
    assert j.texto_apresentacao.alignment() & Qt.AlignmentFlag.AlignHCenter
    assert j.veu.isVisible() and 0.0 <= j.veu.k < 1.0   # aparecendo
    andar(j, p, 0.5)
    assert not j.veu.isVisible()                  # parada: nada por cima do texto


def test_esc_nos_ajustes_vale_o_marcado_e_recolhe():
    p = ligada("opcoes")
    j, cfg, mud = montar(p)
    tecla(j, Qt.Key.Key_Escape)
    assert p.estado == "recolhendo"
    assert not cfg.rede_ligada and cfg.ler_programa and cfg.agitacao == "normal"
    assert cfg.procurar_versao


def test_esc_na_logo_pula():
    p = ligada()
    j, _, _ = montar(p)
    tecla(j, Qt.Key.Key_Escape)
    assert p.estado == "apresentacao"


def test_enter_no_botao_com_foco_aperta_ele():
    p = ligada("apresentacao")
    j, _, _ = montar(p)
    j.botao_pular.setFocus()
    j.activateWindow()
    if j.focusWidget() is j.botao_pular:          # (sem tela, o foco às vezes não vem)
        tecla(j, Qt.Key.Key_Return)
        assert p.estado == "opcoes"


def test_fechar_vale_o_marcado_de_qualquer_tela():
    p = ligada()
    j, cfg, _ = montar(p)
    j.close()
    assert p.estado == "recolhendo" and not cfg.rede_ligada


def test_cada_campo_chama_o_ao_mudar():
    p = ligada("opcoes")
    j, cfg, mud = montar(p)
    j.campo_programa.setChecked(False)
    j.campo_rede.setChecked(True)
    j.campo_procurar.setChecked(False)
    j.campo_agitacao["calmo"].click()
    assert ("ler_programa", False) in mud and ("rede_ligada", True) in mud
    assert ("procurar_versao", False) in mud and ("agitacao", "calmo") in mud
    assert cfg.agitacao == "calmo" and not cfg.procurar_versao
    j.botao_pronto.click()
    assert p.estado == "recolhendo"


def test_clicar_na_linha_inteira_liga_a_chave():
    p = ligada("opcoes")
    j, cfg, mud = montar(p)
    c = j.campo_rede
    c.resize(360, c.ALTURA)
    ponto = QPoint(20, c.ALTURA // 2)              # em cima do texto, longe da chave
    for tipo in (QMouseEvent.Type.MouseButtonPress, QMouseEvent.Type.MouseButtonRelease):
        QApplication.sendEvent(c, QMouseEvent(tipo, ponto, c.mapToGlobal(ponto), Qt.MouseButton.LeftButton,
                                              Qt.MouseButton.LeftButton if tipo == QMouseEvent.Type.MouseButtonPress
                                              else Qt.MouseButton.NoButton, Qt.KeyboardModifier.NoModifier))
    assert c.isChecked() and ("rede_ligada", True) in mud


def test_padroes_marcados():
    """O seguro desmarcado (a rede); procurar versão nova vem marcado (nada sai antes de a
    primeira vez acabar: quem segura é o motor)."""
    p = ligada("opcoes")
    j, _, _ = montar(p)
    assert j.campo_programa.isChecked() and not j.campo_rede.isChecked()
    assert j.campo_procurar.isChecked() and j.campo_agitacao["normal"].isChecked()
    assert j.botao_pronto.isDefault()


def test_dicas_ficam_na_dica_e_no_leitor_de_tela():
    p = ligada("opcoes")
    j, _, _ = montar(p)
    for c in (j.campo_programa, j.campo_rede, j.campo_procurar):
        assert c.toolTip() and c.accessibleDescription() == c.toolTip()


def test_todo_texto_vem_da_tabela():
    with open(os.path.join(RAIZ, "blip_desktop", "textos", "pt-BR.json"), encoding="utf-8") as f:
        tabela = set(json.load(f).values())
    for estado in ("logo", "apresentacao", "opcoes"):
        p = ligada(estado)
        j, _, _ = montar(p)
        for w in j.findChildren(QLabel) + j.findChildren(QAbstractButton):
            for texto in (w.text(), w.toolTip()):
                if texto:
                    assert texto in tabela, texto
    assert j.convite.texto in tabela


def test_todas_as_telas_do_mesmo_tamanho_e_centradas_nele():
    p = ligada()
    j, _, _ = montar(p)
    r0 = j.geometry()
    p.pular()
    j.aplicar(p, CABECA, AREA, DT)
    p.pular()
    j.aplicar(p, CABECA, AREA, DT)
    assert j.geometry() == r0                     # nada pula de tamanho entre as telas
    assert abs(r0.center().x() - (CABECA[0] + CABECA[2] / 2)) <= 1


def test_so_anima_quando_muda():
    p = ligada("opcoes")
    j, _, _ = montar(p)
    andar(j, p, 1.0)
    assert not j.aplicar(p, CABECA, AREA, DT)     # parado nos ajustes: nada a redesenhar
    p2 = ligada()
    j2, _, _ = montar(p2)
    p2.passo(DT)
    assert j2.aplicar(p2, CABECA, AREA, DT)       # a logo anima


def test_feixe_e_convite_nao_pegam_clique_e_o_painel_fica_acima_dele():
    p = ligada()
    j, _, _ = montar(p)
    for w in (j.feixe, j.convite):
        assert w.windowFlags() & Qt.WindowType.WindowTransparentForInput
    assert j.geometry().bottom() < CABECA[1]
    assert j.geometry().left() >= AREA[0] and j.geometry().right() <= AREA[2]


def test_convite_so_depois_da_espera_e_some_ao_ligar():
    p = PrimeiraVez()
    p.passo(0.1)
    p.caixa_abriu()
    j = JanelaProjecao(Config(), lambda c, v: None)
    for w in (j, j.feixe, j.convite):
        w.setAttribute(Qt.WidgetAttribute.WA_DontShowOnScreen)
    andar(j, p, pv.LED_ESPERA_S - 0.5)
    assert not j.convite.isVisible()
    andar(j, p, 1.5)
    assert j.convite.isVisible() and not j.isVisible()
    assert j.convite.geometry().bottom() < CABECA[1]
    p.ligar()
    j.aplicar(p, CABECA, AREA, DT)
    assert not j.convite.isVisible()


def test_some_fora_da_projecao():
    p = ligada()
    j, _, _ = montar(p)
    p.pular(); p.pular(); p.pronto()
    andar(j, p, pv.RECOLHER_S + 0.1)
    assert p.estado == "acordando" and not j.isVisible() and not j.feixe.isVisible()
