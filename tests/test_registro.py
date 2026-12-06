import logging
import sys
import threading

import pytest

from blip_desktop import registro


@pytest.fixture(autouse=True)
def _restaura():
    gancho, gancho_t, err = sys.excepthook, threading.excepthook, sys.stderr
    yield
    sys.excepthook, threading.excepthook, sys.stderr = gancho, gancho_t, err
    registro.parar()


def _texto(pasta):
    for h in logging.getLogger(registro.NOME).handlers:
        h.flush()
    return (pasta / registro.ARQUIVO).read_text(encoding="utf-8")


def test_pasta_dos_logs_fica_no_appdata(monkeypatch, tmp_path):
    monkeypatch.setenv("APPDATA", str(tmp_path))
    assert registro.pasta_padrao() == str(tmp_path / "BlipDesktop" / "logs")


def test_abertura_anota_a_versao(tmp_path):
    assert registro.iniciar(str(tmp_path), "9.9.9") is not None
    assert "9.9.9" in _texto(tmp_path)


def test_excecao_sem_tratamento_vai_para_o_log(tmp_path):
    registro.iniciar(str(tmp_path), "1.0")
    try:
        raise ValueError("quebrou no quadro")
    except ValueError:
        sys.excepthook(*sys.exc_info())
    texto = _texto(tmp_path)
    assert "ValueError: quebrou no quadro" in texto
    assert "Traceback" in texto


def test_excecao_em_thread_vai_para_o_log(tmp_path):
    registro.iniciar(str(tmp_path), "1.0")

    def explode():
        raise RuntimeError("na rede")
    t = threading.Thread(target=explode)
    t.start()
    t.join()
    assert "RuntimeError: na rede" in _texto(tmp_path)


def test_sem_console_o_stderr_vai_para_o_log(tmp_path, monkeypatch):
    monkeypatch.setattr(sys, "stderr", None)               # pythonw / .exe sem janela
    registro.iniciar(str(tmp_path), "1.0")
    print("aviso perdido", file=sys.stderr)
    assert "aviso perdido" in _texto(tmp_path)


def test_log_tem_tamanho_maximo(tmp_path):
    registro.iniciar(str(tmp_path), "1.0")
    h = logging.getLogger(registro.NOME).handlers[0]
    assert h.maxBytes == registro.MAX_BYTES and h.backupCount == registro.COPIAS


def test_pasta_que_nao_abre_nao_impede_o_blip(tmp_path):
    arquivo = tmp_path / "ocupado"
    arquivo.write_text("x")
    assert registro.iniciar(str(arquivo / "logs"), "1.0") is None   # o Blip abre sem log
