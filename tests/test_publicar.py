import os
import subprocess
import sys

import pytest

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(RAIZ, "ferramentas"))

import publicar as P  # noqa: E402


def test_trocar_versao():
    texto = '"""doc"""\n__version__ = "1.0.0"\n'
    assert P.trocar_versao(texto, "1.2.0") == '"""doc"""\n__version__ = "1.2.0"\n'


def test_notas():
    assert P.notas("Coisas novas.", "ab" * 32) == "Coisas novas.\n\nsha256: " + "ab" * 32


class Rodar:
    """Executor falso: responde git branch/status e registra o resto."""

    def __init__(self, branch="main", sujo=""):
        self.branch, self.sujo, self.feitos = branch, sujo, []

    def __call__(self, cmd, **kw):
        self.feitos.append(cmd)
        saida = ""
        if cmd[:3] == ["git", "branch", "--show-current"]:
            saida = self.branch + "\n"
        elif cmd[:3] == ["git", "status", "--porcelain"]:
            saida = self.sujo
        return subprocess.CompletedProcess(cmd, 0, stdout=saida, stderr="")


@pytest.mark.parametrize("rodar,args,motivo", [
    (Rodar(branch="outro"), ["1.1.0", "x"], "main"),
    (Rodar(sujo=" M a.py\n"), ["1.1.0", "x"], "limp"),
    (Rodar(), ["0.9.0", "x"], "maior"),
    (Rodar(), ["banana", "x"], "vers"),
    (Rodar(), ["1.1.0"], "uso"),
])
def test_recusa(rodar, args, motivo, capsys):
    assert P.main(args, rodar=rodar, atual="1.0.0") != 0
    assert motivo in capsys.readouterr().err.lower()
    assert not any(c[0] in ("gh",) or c[:2] == ["git", "commit"] for c in rodar.feitos)


def test_ordem_dos_passos(tmp_path, monkeypatch):
    init = tmp_path / "__init__.py"
    init.write_text('__version__ = "1.0.0"\n', encoding="utf-8")
    setup = tmp_path / "BlipSetup-1.1.0.exe"
    setup.write_bytes(b"setup")
    monkeypatch.setattr(P, "ARQ_VERSAO", str(init))
    monkeypatch.setattr(P, "caminho_setup", lambda v: str(setup))
    monkeypatch.setattr(P, "achar_iscc", lambda: r"C:\Inno\ISCC.exe")
    r = Rodar()
    assert P.main(["1.1.0", "Coisas."], rodar=r, atual="1.0.0") == 0
    assert '__version__ = "1.1.0"' in init.read_text(encoding="utf-8")
    nomes = [" ".join(c[:2]) for c in r.feitos]
    ordem = [nomes.index(n) for n in (f"{sys.executable} -m", f"{sys.executable} {P.EMPACOTAR}",
                                       r"C:\Inno\ISCC.exe /DVersao=1.1.0", "git commit", "git tag",
                                       "git push", "gh release")]
    assert ordem == sorted(ordem)
    gh = r.feitos[-1]
    assert gh[:3] == ["gh", "release", "create"] and gh[3] == "v1.1.0" and str(setup) in gh
    assert gh[gh.index("--notes") + 1].endswith("sha256: " + __import__("hashlib").sha256(b"setup").hexdigest())


def test_sem_iscc_para_antes_de_commitar(tmp_path, monkeypatch, capsys):
    init = tmp_path / "__init__.py"
    init.write_text('__version__ = "1.0.0"\n', encoding="utf-8")
    monkeypatch.setattr(P, "ARQ_VERSAO", str(init))
    monkeypatch.setattr(P, "achar_iscc", lambda: None)
    r = Rodar()
    assert P.main(["1.1.0", "x"], rodar=r, atual="1.0.0") != 0
    assert "inno" in capsys.readouterr().err.lower()
    assert not any(c[:2] == ["git", "commit"] for c in r.feitos)
    assert ["git", "checkout", "--", str(init)] in r.feitos      # desfaz a versão gravada


class RodarTags(Rodar):
    def __init__(self, tags=""):
        super().__init__()
        self.tags = tags

    def __call__(self, cmd, **kw):
        r = super().__call__(cmd, **kw)
        if cmd[:2] == ["git", "tag"] and "--list" in cmd:
            return subprocess.CompletedProcess(cmd, 0, stdout=self.tags, stderr="")
        return r


def test_primeira_publicacao_da_versao_atual_sem_tag(tmp_path, monkeypatch):
    init = tmp_path / "__init__.py"
    init.write_text('__version__ = "1.0.0"\n', encoding="utf-8")
    setup = tmp_path / "BlipSetup-1.0.0.exe"
    setup.write_bytes(b"setup")
    monkeypatch.setattr(P, "ARQ_VERSAO", str(init))
    monkeypatch.setattr(P, "caminho_setup", lambda v: str(setup))
    monkeypatch.setattr(P, "achar_iscc", lambda: r"C:\Inno\ISCC.exe")
    r = RodarTags(tags="")
    assert P.main(["1.0.0", "Primeira."], rodar=r, atual="1.0.0") == 0
    assert not any(c[:2] == ["git", "commit"] for c in r.feitos)      # nada a commitar
    assert ["git", "tag", "v1.0.0"] in r.feitos and r.feitos[-1][:4] == ["gh", "release", "create", "v1.0.0"]


def test_versao_atual_que_ja_tem_tag_e_recusada(capsys):
    r = RodarTags(tags="v1.0.0\n")
    assert P.main(["1.0.0", "x"], rodar=r, atual="1.0.0") != 0
    assert "maior" in capsys.readouterr().err.lower()
