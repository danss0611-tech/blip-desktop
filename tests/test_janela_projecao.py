"""A projeção da primeira vez (janela_projecao.py): logo, apresentação e configurações num
painel de luz acima dele, com campos Qt de verdade; o feixe não pega clique."""
import json
import os

from PySide6.QtCore import Qt
from PySide6.QtGui import QKeyEvent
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


def ligada(estado="logo"):
    p = PrimeiraVez()
    p.passo(0.1)
    p.caixa_abriu()
    p.ligar()
    for _ in range(80):
        p.passo(1 / 60)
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
    j.setAttribute(Qt.WidgetAttribute.WA_DontShowOnScreen)
    j.feixe.setAttribute(Qt.WidgetAttribute.WA_DontShowOnScreen)
    j.aplicar(p, CABECA, AREA, 1 / 60)
    return j, cfg, mud


def tecla(j, k):
    QApplication.sendEvent(j, QKeyEvent(QKeyEvent.Type.KeyPress, k, Qt.KeyboardModifier.NoModifier))


def test_pular_na_logo_e_avancar_na_apresentacao():
    p = ligada()
    j, _, _ = montar(p)
    assert j.isVisible() and j.pagina == "logo"
    j.botao_pular.click()
    j.aplicar(p, CABECA, AREA, 1 / 60)
    assert p.estado == "apresentacao" and j.pagina == "apresentacao"
    j.botao_avancar.click()                       # texto ainda aparecendo: completa primeiro
    assert p.tela == 1 and j.texto_apresentacao.text() == j.texto_inteiro
    for _ in range(pv.TELAS):
        j.botao_avancar.click()
        j.aplicar(p, CABECA, AREA, 1 / 60)
        j.botao_avancar.click()
        j.aplicar(p, CABECA, AREA, 1 / 60)
    assert p.estado == "opcoes" and j.pagina == "opcoes"


def test_texto_aparece_letra_a_letra():
    p = ligada("apresentacao")
    j, _, _ = montar(p)
    curto = j.texto_apresentacao.text()
    for _ in range(30):
        j.aplicar(p, CABECA, AREA, 1 / 60)
    assert len(curto) < len(j.texto_apresentacao.text()) < len(j.texto_inteiro)
    assert j.texto_apresentacao.accessibleName() == j.texto_inteiro   # leitor de tela: tudo


def test_esc_nas_opcoes_vale_o_marcado_e_recolhe():
    p = ligada("opcoes")
    j, cfg, mud = montar(p)
    tecla(j, Qt.Key.Key_Escape)
    assert p.estado == "recolhendo"
    assert not cfg.rede_ligada and cfg.ler_programa and cfg.agitacao == "normal"
    assert not cfg.procurar_versao


def test_esc_na_logo_pula():
    p = ligada()
    j, _, _ = montar(p)
    tecla(j, Qt.Key.Key_Escape)
    assert p.estado == "apresentacao"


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
    j.campo_procurar.setChecked(True)
    j.campo_agitacao["calmo"].click()
    assert ("ler_programa", False) in mud and ("rede_ligada", True) in mud
    assert ("procurar_versao", True) in mud and ("agitacao", "calmo") in mud
    assert cfg.agitacao == "calmo" and cfg.procurar_versao
    j.botao_pronto.click()
    assert p.estado == "recolhendo"


def test_padroes_seguros_marcados():
    p = ligada("opcoes")
    j, _, _ = montar(p)
    assert j.campo_programa.isChecked() and not j.campo_rede.isChecked()
    assert not j.campo_procurar.isChecked() and j.campo_agitacao["normal"].isChecked()
    assert j.botao_pronto.isDefault()


def test_todo_texto_vem_da_tabela():
    with open(os.path.join(RAIZ, "blip_desktop", "textos", "pt-BR.json"), encoding="utf-8") as f:
        tabela = set(json.load(f).values())
    for estado in ("logo", "apresentacao", "opcoes"):
        p = ligada(estado)
        j, _, _ = montar(p)
        for w in j.findChildren(QLabel) + j.findChildren(QAbstractButton):
            texto = w.accessibleName() if isinstance(w, QLabel) and w is j.texto_apresentacao else w.text()
            if texto:
                assert texto in tabela, texto


def test_so_pinta_animando():
    p = ligada("opcoes")
    j, _, _ = montar(p)
    for _ in range(60):
        j.aplicar(p, CABECA, AREA, 1 / 60)
    assert not j.aplicar(p, CABECA, AREA, 1 / 60)      # parado nas opções: nada a redesenhar
    p2 = ligada()
    j2, _, _ = montar(p2)
    assert j2.aplicar(p2, CABECA, AREA, 1 / 60)          # a logo anima


def test_feixe_nao_pega_clique_e_o_painel_fica_acima_dele():
    p = ligada()
    j, _, _ = montar(p)
    assert j.feixe.windowFlags() & Qt.WindowType.WindowTransparentForInput
    assert j.geometry().bottom() < CABECA[1]
    assert j.geometry().left() >= AREA[0] and j.geometry().right() <= AREA[2]


def test_some_fora_da_projecao():
    p = ligada()
    j, _, _ = montar(p)
    p.pular(); p.pular(); p.pronto()
    for _ in range(round(pv.RECOLHER_S * 60) + 5):
        p.passo(1 / 60)
        j.aplicar(p, CABECA, AREA, 1 / 60)
    assert p.estado == "acordando" and not j.isVisible() and not j.feixe.isVisible()
