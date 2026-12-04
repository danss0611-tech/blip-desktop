"""Publica uma versão nova do Blip no GitHub Releases (os PCs instalados se atualizam sozinhos).

  python ferramentas/publicar.py 1.1.0 "O que mudou nesta versão."

Na ordem: confere (branch main, nada por commitar, versão maior que a atual), grava a
versão, roda os testes, gera o executável e o instalador (Inno Setup), commita, cria a
tag, envia e cria o release com o BlipSetup e o SHA-256 dele nas notas. Se algo falhar
antes do commit, desfaz a versão gravada.
"""
from __future__ import annotations

import hashlib
import os
import re
import shutil
import subprocess
import sys

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, RAIZ)

from blip_desktop.atualizacao import versao_tupla  # noqa: E402

ARQ_VERSAO = os.path.join(RAIZ, "blip_desktop", "__init__.py")
EMPACOTAR = os.path.join(RAIZ, "ferramentas", "empacotar.py")
ISS = os.path.join(RAIZ, "ferramentas", "blip.iss")
_LINHA = re.compile(r'^__version__\s*=\s*"[^"]*"', re.MULTILINE)


def trocar_versao(texto_init: str, nova: str) -> str:
    return _LINHA.sub(f'__version__ = "{nova}"', texto_init, count=1)


def ler_versao() -> str:
    with open(ARQ_VERSAO, encoding="utf-8") as f:
        m = re.search(r'^__version__\s*=\s*"([^"]*)"', f.read(), re.MULTILINE)
    return m[1] if m else "0.0.0"


def notas(texto: str, sha: str) -> str:
    return f"{texto}\n\nsha256: {sha}"


def achar_iscc() -> str | None:
    candidatos = [shutil.which("ISCC"), shutil.which("iscc")]
    local = os.environ.get("LOCALAPPDATA")
    if local:
        candidatos.append(os.path.join(local, "Programs", "Inno Setup 6", "ISCC.exe"))
    candidatos += [r"C:\Program Files (x86)\Inno Setup 6\ISCC.exe", r"C:\Program Files\Inno Setup 6\ISCC.exe"]
    return next((c for c in candidatos if c and os.path.exists(c)), None)


def caminho_setup(versao: str) -> str:
    return os.path.join(RAIZ, "dist", f"BlipSetup-{versao}.exe")


def sha256_de(caminho: str) -> str:
    h = hashlib.sha256()
    with open(caminho, "rb") as f:
        for bloco in iter(lambda: f.read(1 << 20), b""):
            h.update(bloco)
    return h.hexdigest()


class _Falhou(Exception):
    pass


def _erro(msg: str) -> int:
    print(f"publicar: {msg}", file=sys.stderr)
    return 1


def main(argv: list[str], rodar=subprocess.run, atual: str | None = None) -> int:
    if len(argv) != 2:
        return _erro('uso: python ferramentas/publicar.py X.Y.Z "o que mudou"')
    nova, texto = argv
    atual = atual or ler_versao()

    def cmd(*args: str, msg: str) -> str:
        r = rodar(list(args), cwd=RAIZ, capture_output=True, text=True)
        if r.returncode != 0:
            raise _Falhou(f"{msg}\n{(r.stderr or r.stdout or '').strip()[-2000:]}")
        return r.stdout or ""

    if versao_tupla(nova) is None:
        return _erro(f"versão inválida: {nova!r} (use X.Y.Z)")
    if versao_tupla(nova) < versao_tupla(atual):
        return _erro(f"a versão {nova} precisa ser maior que a atual ({atual})")
    tag = f"v{nova}"
    try:
        if nova == atual and cmd("git", "tag", "--list", tag, msg="git falhou").strip():
            return _erro(f"a versão {nova} já foi publicada; a nova precisa ser maior que a atual ({atual})")
        if cmd("git", "branch", "--show-current", msg="git falhou").strip() != "main":
            return _erro("publique a partir do branch main")
        if cmd("git", "status", "--porcelain", msg="git falhou").strip():
            return _erro("há mudanças não commitadas; deixe a árvore limpa antes de publicar")
    except _Falhou as e:
        return _erro(str(e))

    primeira = nova == atual                     # a versão atual ainda sem tag: não há o que commitar
    with open(ARQ_VERSAO, encoding="utf-8") as f:
        antes = f.read()
    if not primeira:
        with open(ARQ_VERSAO, "w", encoding="utf-8", newline="") as f:
            f.write(trocar_versao(antes, nova))
    try:
        print("Rodando os testes...")
        cmd(sys.executable, "-m", "pytest", "tests", "-q", msg="os testes falharam")
        print("Gerando o executável...")
        cmd(sys.executable, EMPACOTAR, msg="o empacotar.py falhou")
        iscc = achar_iscc()
        if iscc is None:
            raise _Falhou("não achei o ISCC.exe do Inno Setup 6 (instale: winget install JRSoftware.InnoSetup)")
        print("Gerando o instalador...")
        cmd(iscc, f"/DVersao={nova}", f"/DRaiz={RAIZ}", ISS, msg="o Inno Setup falhou")
        setup = caminho_setup(nova)
        if not os.path.exists(setup):
            raise _Falhou(f"o instalador não apareceu em {setup}")
        sha = sha256_de(setup)
    except _Falhou as e:
        rodar(["git", "checkout", "--", ARQ_VERSAO], cwd=RAIZ)
        return _erro(str(e))

    try:
        if not primeira:
            cmd("git", "commit", "-m", f"release: {tag}", "--", ARQ_VERSAO, msg="o commit falhou")
        cmd("git", "tag", tag, msg="a tag falhou")
        print("Enviando...")
        cmd("git", "push", "origin", "main", tag, msg="o push falhou")
        print("Criando o release...")
        cmd("gh", "release", "create", tag, setup, "--title", f"Blip {nova}", "--notes", notas(texto, sha),
            msg="o gh release falhou")
    except _Falhou as e:
        return _erro(f"{e}\n(o commit/tag {tag} pode já existir: confira e termine à mão)")
    print(f"\nPronto: Blip {nova} publicado. Os PCs instalados se atualizam em até 4 horas.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
