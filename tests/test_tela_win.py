import pytest

from blip_desktop.tela_win import InfoJanela, TelaFalsa, elegivel, para_logico, tela_cheia

MONITOR = (0, 0, 1920, 1080)
AREA = (0, 0, 1920, 1040)
LADO = 64


def janela(rect=(400, 300, 900, 500), classe="Notepad", maximizada=False, minimizada=False,
           hwnd=10, propria=False):
    return InfoJanela(hwnd, rect, maximizada, minimizada, classe, propria)


def test_elegivel_regras():
    for classe in ("Progman", "WorkerW", "Shell_TrayWnd"):
        assert elegivel(janela(classe=classe), MONITOR, AREA, LADO) is None
    assert elegivel(janela(maximizada=True), MONITOR, AREA, LADO) is None
    assert elegivel(janela(minimizada=True), MONITOR, AREA, LADO) is None
    assert elegivel(janela(propria=True), MONITOR, AREA, LADO) is None
    assert elegivel(janela(rect=(400, 300, 299, 500)), MONITOR, AREA, LADO) is None   # estreita
    assert elegivel(janela(rect=(400, 0, 900, 500)), MONITOR, AREA, LADO) is None     # topo colado
    assert elegivel(janela(rect=(400, 71, 900, 500)), MONITOR, AREA, LADO) is None    # < lado + 8
    assert elegivel(None, MONITOR, AREA, LADO) is None
    s = elegivel(janela(), MONITOR, AREA, LADO)
    assert s is not None and s.dono == 10
    assert s.y == 300
    assert s.x0 == pytest.approx(400 + 0.6 * LADO)
    assert s.x1 == pytest.approx(1300 - 160)


def test_elegivel_escala_com_o_tamanho():
    s = elegivel(janela(), MONITOR, AREA, 128)
    assert s.x1 == pytest.approx(1300 - 320)
    assert elegivel(janela(rect=(400, 300, 500, 500)), MONITOR, AREA, 128) is None     # < 300·k = 600


def test_elegivel_fora_do_monitor_do_blip():
    assert elegivel(janela(rect=(2100, 300, 900, 500)), MONITOR, AREA, LADO) is None


def test_escala_150():
    rect = para_logico((300, 300, 1500, 900), 1.5)      # RECT físico: esquerda, topo, direita, baixo
    assert rect == pytest.approx((200, 200, 800, 400))
    s = elegivel(janela(rect=rect), MONITOR, AREA, LADO)
    assert s is not None and s.y == pytest.approx(200)


def test_escala_com_monitor_fora_da_origem():
    rect = para_logico((2220, 300, 3420, 900), 1.5, (1920, 0))
    assert rect == pytest.approx((2120, 200, 800, 400))


def test_tela_cheia():
    assert tela_cheia(janela(rect=MONITOR), MONITOR)
    assert tela_cheia(janela(rect=(-1, -1, 1922, 1082)), MONITOR)
    assert not tela_cheia(janela(), MONITOR)
    assert not tela_cheia(janela(rect=MONITOR, classe="Progman"), MONITOR)
    assert not tela_cheia(janela(rect=MONITOR, classe="WorkerW"), MONITOR)
    assert not tela_cheia(janela(rect=(0, 0, 1920, 1040)), MONITOR)        # maximizada comum
    assert not tela_cheia(janela(rect=MONITOR, propria=True), MONITOR)
    assert not tela_cheia(None, MONITOR)


def test_tela_falsa():
    t = TelaFalsa()
    assert t.janela_ativa(1.0) is None
    j = janela()
    t.ativa = j
    t.janelas[j.hwnd] = j
    assert t.janela_ativa(1.25) is j and t.janela(10, 1.25) is j and t.janela(99, 1.0) is None


@pytest.mark.parametrize("classe", ["XamlExplorerHostIslandWindow", "Windows.UI.Core.CoreWindow",
                                    "MultitaskingViewFrame", "ForegroundStaging",
                                    "Shell_SecondaryTrayWnd", "TopLevelWindowForOverflowXamlIsland"])
def test_camadas_do_shell_do_windows_11_nao_sao_tela_cheia(classe):
    assert not tela_cheia(janela(rect=MONITOR, classe=classe), MONITOR)
    assert elegivel(janela(classe=classe), MONITOR, AREA, LADO) is None


def test_maximizada_nao_e_tela_cheia_com_a_barra_escondida():
    """Barra de tarefas em ocultar automaticamente: a área de trabalho é o monitor
    inteiro e qualquer janela maximizada o cobre. Isso não é jogo nem vídeo."""
    maximizada = InfoJanela(5, (0.0, 0.0, 1920.0, 1080.0), True, False, "Notepad")
    assert not tela_cheia(maximizada, (0, 0, 1920, 1080))


def test_janela_comum_e_o_nome_do_programa():
    from blip_desktop.tela_win import comum
    assert comum(janela(classe="Notepad")) and janela().exe == ""
    assert not comum(janela(classe="Shell_TrayWnd")) and not comum(janela(propria=True)) and not comum(None)
    assert InfoJanela(1, (0, 0, 1, 1), False, False, "X", False, "notepad.exe").exe == "notepad.exe"
