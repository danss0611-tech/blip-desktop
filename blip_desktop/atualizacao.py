"""Atualização automática pelo GitHub Releases.

Só lógica e rede (sem Qt): ler o release mais novo, comparar versões, baixar o
instalador conferindo o SHA-256, e a agenda de quando procurar. O app roda isso
numa thread e passa o andamento para o comportamento (a cena ATUALIZAR).
"""
from __future__ import annotations

import json
import re
import urllib.request
from dataclasses import dataclass

REPO = "danss0611-tech/blip-desktop"
URL_RELEASE = f"https://api.github.com/repos/{REPO}/releases/latest"
TIMEOUT_S = 10
_VERSAO = re.compile(r"^v?(\d+)\.(\d+)\.(\d+)$")
_SHA = re.compile(r"^sha256:\s*([0-9a-f]{64})\s*$", re.IGNORECASE | re.MULTILINE)
_ASSET = re.compile(r"^BlipSetup-.*\.exe$")


@dataclass(frozen=True)
class Release:
    versao: str
    url: str
    tamanho: int
    sha256: str


def versao_tupla(texto: object) -> tuple[int, int, int] | None:
    if not isinstance(texto, str):
        return None
    m = _VERSAO.match(texto.strip())
    return (int(m[1]), int(m[2]), int(m[3])) if m else None


def ler_release(dados: object, atual: str) -> Release | None:
    """O release do JSON da API, se for mais novo que `atual` e estiver completo."""
    if not isinstance(dados, dict):
        return None
    nova, velha = versao_tupla(dados.get("tag_name")), versao_tupla(atual)
    if nova is None or velha is None or nova <= velha:
        return None
    corpo = dados.get("body")
    m = _SHA.search(corpo) if isinstance(corpo, str) else None
    if m is None:
        return None
    assets = dados.get("assets")
    if not isinstance(assets, list):
        return None
    for a in assets:
        if not isinstance(a, dict) or not isinstance(a.get("name"), str) or not _ASSET.match(a["name"]):
            continue
        url, tam = a.get("browser_download_url"), a.get("size")
        if isinstance(url, str) and isinstance(tam, int) and not isinstance(tam, bool) and tam > 0:
            return Release("%d.%d.%d" % nova, url, tam, m[1].lower())
    return None


def _pedido(url: str, atual: str) -> urllib.request.Request:
    return urllib.request.Request(url, headers={"User-Agent": f"BlipDesktop/{atual}"})


def procurar(atual: str, abrir=urllib.request.urlopen) -> Release | None:
    """Pergunta ao GitHub. Qualquer problema (rede, JSON, release incompleto): None, quieto."""
    try:
        resp = abrir(_pedido(URL_RELEASE, atual), timeout=TIMEOUT_S)
        try:
            dados = json.loads(resp.read().decode("utf-8"))
        finally:
            fechar = getattr(resp, "close", None)
            if fechar:
                fechar()
        return ler_release(dados, atual)
    except Exception:
        return None
