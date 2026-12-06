import os
import sys

from blip_desktop import app as A


def _empacotado(monkeypatch, tmp_path):
    exe_dir = tmp_path / "Blip"
    interno = exe_dir / "_internal"
    interno.mkdir(parents=True)
    (interno / A.ARQUIVO_FALAS).write_text("## papo\n", encoding="utf-8")
    monkeypatch.setattr(sys, "frozen", True, raising=False)
    monkeypatch.setattr(sys, "executable", str(exe_dir / "Blip.exe"))
    monkeypatch.setattr(sys, "_MEIPASS", str(interno), raising=False)
    return exe_dir, interno


def test_falas_da_pasta_do_projeto_rodando_pelo_python():
    assert A.caminho_falas() == os.path.join(A.RAIZ, A.ARQUIVO_FALAS)


def test_empacotado_usa_as_falas_ao_lado_do_exe(monkeypatch, tmp_path):
    exe_dir, _ = _empacotado(monkeypatch, tmp_path)
    (exe_dir / A.ARQUIVO_FALAS).write_text("## papo\n", encoding="utf-8")
    assert A.caminho_falas() == str(exe_dir / A.ARQUIVO_FALAS)


def test_empacotado_sem_falas_ao_lado_usa_a_copia_embutida(monkeypatch, tmp_path):
    _, interno = _empacotado(monkeypatch, tmp_path)
    assert A.caminho_falas() == str(interno / A.ARQUIVO_FALAS)


# ------------------------------------------------------------------ atualização
def test_comando_instalar():
    assert A.comando_instalar(r"C:\T\BlipSetup-1.1.0.exe") == [
        r"C:\T\BlipSetup-1.1.0.exe", "/VERYSILENT", "/SUPPRESSMSGBOXES", "/NORESTART", "/SP-"]


def test_versao_na_abertura():
    from blip_desktop.config import Config
    assert A.versao_na_abertura(Config(atualizando_para="1.1.0"), "1.1.0") == ("1.1.0", False)
    assert A.versao_na_abertura(Config(atualizando_para="1.1.0"), "1.0.0") == (None, True)
    assert A.versao_na_abertura(Config(), "1.0.0") == (None, False)


def test_instancia_unica():
    import pytest
    if sys.platform != "win32":
        pytest.skip("mutex do Windows")
    nome = f"BlipTeste-{os.getpid()}"
    assert A.instancia_unica(nome) is True
    assert A.instancia_unica(nome) is False


def test_instalar_que_nao_abre_devolve_false(monkeypatch, tmp_path):
    from blip_desktop.config import Config
    def explode(*a, **k):
        raise OSError("sem permissão")
    monkeypatch.setattr(A.subprocess, "Popen", explode)
    saiu = []
    monkeypatch.setattr(A.QApplication, "quit", lambda: saiu.append(1))
    cfg = Config()
    assert A._instalar(cfg, str(tmp_path / "c.json"), "1.1.0", "s.exe") is False
    assert cfg.atualizando_para == "" and saiu == []


def test_instalar_grava_e_fecha(monkeypatch, tmp_path):
    from blip_desktop.config import Config, carregar_config
    rodou, saiu = [], []
    monkeypatch.setattr(A.subprocess, "Popen", lambda cmd, **k: rodou.append(cmd))
    monkeypatch.setattr(A.QApplication, "quit", lambda: saiu.append(1))
    cam = str(tmp_path / "c.json")
    assert A._instalar(Config(), cam, "1.1.0", "s.exe") is True
    assert rodou == [A.comando_instalar("s.exe")] and saiu == [1]
    assert carregar_config(cam).atualizando_para == "1.1.0"


def test_guardar_chapeus_salva_e_zera(tmp_path):
    from blip_desktop.app import _guardar_chapeus
    from blip_desktop.config import Config, carregar_config
    import random
    from blip_desktop.comportamento import Comportamento
    from blip_desktop.falas import Banco
    comp = Comportamento((0, 0, 1920, 1040), 64, Banco([]), random.Random(1))
    comp.memoria.contar("dias"); comp.colecao.ganhar("touca")
    cfg, caminho = Config(), str(tmp_path / "c.json")
    _guardar_chapeus(caminho, cfg, comp)
    c = carregar_config(caminho)
    assert c.memoria == {"dias": 1} and c.chapeus == ["touca"] and c.pendentes == ["touca"]
    assert not comp.memoria.mudou and not comp.colecao.mudou


def test_guardar_chapeus_que_falha_deixa_para_tentar_de_novo(tmp_path, monkeypatch):
    from blip_desktop.config import Config, carregar_config
    import random
    from blip_desktop.comportamento import Comportamento
    from blip_desktop.falas import Banco
    comp = Comportamento((0, 0, 1920, 1040), 64, Banco([]), random.Random(1))
    comp.memoria.contar("dias"); comp.colecao.ganhar("touca")
    cfg, caminho = Config(), str(tmp_path / "c.json")

    def falha(caminho, cfg):
        raise OSError("sem permissão")
    monkeypatch.setattr(A, "salvar_config", falha)
    A._guardar_chapeus(caminho, cfg, comp)
    assert comp.memoria.mudou and comp.colecao.mudou       # o próximo quadro tenta de novo
    monkeypatch.undo()
    A._guardar_chapeus(caminho, cfg, comp)
    assert carregar_config(caminho).chapeus == ["touca"]
    assert not comp.memoria.mudou and not comp.colecao.mudou


def test_intervalo_do_relogio_na_bateria():
    from blip_desktop.app import (BATERIA_MS, BATERIA_REPOUSO_MS, ESCONDIDO_MS, QUADRO_MS, REPOUSO_MS,
                                  intervalo_relogio)
    assert intervalo_relogio(False, False, False) == QUADRO_MS
    assert intervalo_relogio(False, True, False) == REPOUSO_MS
    assert intervalo_relogio(False, False, False, bateria=True) == BATERIA_MS      # teto 20 q/s
    assert intervalo_relogio(False, True, False, bateria=True) == BATERIA_REPOUSO_MS
    assert intervalo_relogio(True, False, False, bateria=True) == ESCONDIDO_MS
    assert 1000 / BATERIA_MS <= 20
