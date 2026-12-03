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
