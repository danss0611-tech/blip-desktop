from PySide6.QtWidgets import QApplication

from blip_desktop import bandeja as B
from blip_desktop.config import Config
from blip_desktop.textos import t

_app = QApplication.instance() or QApplication([])


class CompFalso:
    def chamar(self):
        pass

    def pedir_nome_agora(self):
        pass


def textos(b):
    return [a.text() for a in b._menu.actions()]


def acao(b, texto):
    return next(a for a in b._menu.actions() if a.text() == texto)


def test_versao_no_topo_desabilitada():
    b = B.Bandeja(CompFalso(), Config(), "x.json", versao="1.2.3", instalado=False)
    topo = b._menu.actions()[0]
    assert topo.text() == "Blip 1.2.3" and not topo.isEnabled()


def test_rodando_pelo_python_sem_itens_de_instalado():
    b = B.Bandeja(CompFalso(), Config(), "x.json", versao="1.0.0", instalado=False)
    assert "Abrir com o Windows" not in textos(b) and "Procurar atualização" not in textos(b)


def test_instalado_abrir_com_windows_e_procurar(monkeypatch):
    estado = {"ligado": True, "exe": None}
    monkeypatch.setattr(B.inicio_win, "ligado", lambda: estado["ligado"])
    monkeypatch.setattr(B.inicio_win, "ligar", lambda exe: estado.update(ligado=True, exe=exe) or True)
    monkeypatch.setattr(B.inicio_win, "desligar", lambda: estado.update(ligado=False) or True)
    monkeypatch.setattr(B.sys, "executable", r"C:\P\Blip.exe")
    procurou = []
    b = B.Bandeja(CompFalso(), Config(), "x.json", versao="1.0.0", instalado=True,
                  ao_procurar=lambda: procurou.append(1))
    win = acao(b, "Abrir com o Windows")
    b._menu.aboutToShow.emit()
    assert win.isCheckable() and win.isChecked()
    win.trigger()                                  # desmarca
    assert estado["ligado"] is False
    win.trigger()                                  # marca de novo
    assert estado == {"ligado": True, "exe": r"C:\P\Blip.exe"}
    estado["ligado"] = False                       # mudou por fora (instalador): o menu relê
    b._menu.aboutToShow.emit()
    assert not win.isChecked()
    acao(b, "Procurar atualização").trigger()
    assert procurou == [1]


def test_achar_outros_blips_vem_desmarcado_e_avisa(tmp_path):
    escolhas = []
    cfg = Config()
    b = B.Bandeja(CompFalso(), cfg, str(tmp_path / "c.json"), versao="1.0.0",
                  ao_rede=escolhas.append)
    rede = acao(b, t(B.ROTULO_REDE))
    assert rede.isCheckable() and not rede.isChecked()
    rede.trigger()
    assert escolhas == [True] and cfg.rede_ligada is True
    rede.trigger()
    assert escolhas == [True, False] and cfg.rede_ligada is False


def test_achar_outros_blips_lembra_a_escolha():
    b = B.Bandeja(CompFalso(), Config(rede_ligada=True), "x.json", versao="1.0.0")
    assert acao(b, t(B.ROTULO_REDE)).isChecked()


def test_spotify_vem_desmarcado_e_avisa(tmp_path):
    escolhas = []
    cfg = Config()
    b = B.Bandeja(CompFalso(), cfg, str(tmp_path / "c.json"), versao="1.0.0",
                  ao_spotify=escolhas.append)
    sp = acao(b, t(B.ROTULO_SPOTIFY))
    assert sp.isCheckable() and not sp.isChecked()
    sp.trigger()
    assert escolhas == [True] and cfg.ler_spotify is True


def test_esconder_pela_bandeja():
    apertos = []
    b = B.Bandeja(CompFalso(), Config(), "x.json", versao="1.0.0", ao_esconder=lambda: apertos.append(1))
    acao(b, t(B.ROTULO_ESCONDER)).trigger()
    assert apertos == [1]
    assert "Ctrl+Alt+B" in t(B.ROTULO_ESCONDER)


def test_bloquear_um_blip_da_lista(tmp_path):
    cfg = Config(rede_ligada=True)
    bloqueou = []
    b = B.Bandeja(CompFalso(), cfg, str(tmp_path / "c.json"), versao="1.0.0",
                  pares_rede=lambda: [("abcdef1234", "Ana"), ("bbbbbb1234", "Bia")],
                  ao_bloquear=bloqueou.append)
    sub = acao(b, t(B.ROTULO_BLOQUEAR)).menu()
    sub.aboutToShow.emit()
    nomes = [a.text() for a in sub.actions()]
    assert "Ana" in nomes and "Bia" in nomes
    next(a for a in sub.actions() if a.text() == "Ana").trigger()
    assert cfg.bloqueados == ["abcdef1234"] and bloqueou == [cfg.bloqueados]
    sub.aboutToShow.emit()
    assert "Ana" not in [a.text() for a in sub.actions()]
    desb = next(a for a in sub.actions() if a.text().startswith(t(B.ROTULO_DESBLOQUEAR, quantos=1)))
    desb.trigger()
    assert cfg.bloqueados == [] and bloqueou[-1] == []


def test_bloquear_sem_ninguem_na_rede(tmp_path):
    b = B.Bandeja(CompFalso(), Config(), str(tmp_path / "c.json"), versao="1.0.0")
    sub = acao(b, t(B.ROTULO_BLOQUEAR)).menu()
    sub.aboutToShow.emit()
    assert all(not a.isEnabled() for a in sub.actions())
