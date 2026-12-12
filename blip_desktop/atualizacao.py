"""Atualização automática pelo GitHub Releases.

Só lógica e rede (sem Qt): ler o release mais novo, comparar versões, baixar o
instalador conferindo o SHA-256, e a agenda de quando procurar. O app roda isso
numa thread e passa o andamento para o comportamento (a cena ATUALIZAR).
"""
from __future__ import annotations

import hashlib
import json
import os
import re
import threading
import urllib.request
from dataclasses import dataclass

REPO = "danss0611-tech/blip-desktop"
URL_RELEASE = f"https://api.github.com/repos/{REPO}/releases/latest"
TIMEOUT_S = 10
PEDACO = 64 * 1024
PRIMEIRA_S = 60.0                     # depois de abrir: deixa a caixa e a chegada acontecerem
INTERVALO_S = 3600.0                  # 1 h: a API do GitHub aceita 60 por hora sem login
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


def consultar(atual: str, abrir=urllib.request.urlopen) -> Release | None:
    """Pergunta ao GitHub. Sem versão nova (ou release incompleto): None. Sem resposta
    (rede, bloqueio, JSON quebrado): levanta a exceção, para quem chama saber a diferença."""
    resp = abrir(_pedido(URL_RELEASE, atual), timeout=TIMEOUT_S)
    try:
        dados = json.loads(resp.read().decode("utf-8"))
    finally:
        fechar = getattr(resp, "close", None)
        if fechar:
            fechar()
    return ler_release(dados, atual)


def procurar(atual: str, abrir=urllib.request.urlopen) -> Release | None:
    """Como consultar, mas qualquer problema vira None, quieto."""
    try:
        return consultar(atual, abrir)
    except Exception:
        return None


def baixar(rel: Release, pasta: str, abrir=urllib.request.urlopen, progresso=lambda f: None) -> str | None:
    """Baixa o instalador para `pasta`, conferindo tamanho e SHA-256. Errado ou falhou: apaga, None."""
    destino = os.path.join(pasta, f"BlipSetup-{rel.versao}.exe")
    try:
        os.makedirs(pasta, exist_ok=True)
        for velho in os.listdir(pasta):               # instaladores de vezes anteriores
            if _ASSET.match(velho):
                try:
                    os.remove(os.path.join(pasta, velho))
                except OSError:
                    pass
        h, feito = hashlib.sha256(), 0
        resp = abrir(_pedido(rel.url, rel.versao), timeout=TIMEOUT_S)
        try:
            with open(destino, "wb") as f:
                while True:
                    bloco = resp.read(PEDACO)
                    if not bloco:
                        break
                    f.write(bloco)
                    h.update(bloco)
                    feito += len(bloco)
                    if feito > rel.tamanho:
                        raise ValueError("maior que o anunciado")
                    progresso(feito / rel.tamanho)
        finally:
            fechar = getattr(resp, "close", None)
            if fechar:
                fechar()
        if feito != rel.tamanho or h.hexdigest() != rel.sha256:
            raise ValueError("arquivo diferente do release")
        return destino
    except Exception:
        try:
            os.remove(destino)
        except OSError:
            pass
        return None


class Atualizador:
    """Quando procurar, e o andamento: ociosa / procurando / baixando / pronto (e os fins
    falhou / nada, entregues uma vez por consumir_fim). O trabalho de rede roda numa thread."""

    def __init__(self, atual: str, pasta: str, procurar=consultar, baixar=baixar, iniciar_thread: bool = True):
        self.atual, self.pasta = atual, pasta
        self._procurar, self._baixar, self._thread = procurar, baixar, iniciar_thread
        self.fase = "ociosa"
        self.fracao = 0.0
        self.versao: str | None = None
        self.caminho: str | None = None
        self._inicio: float | None = None
        self._proxima: float | None = None
        self._fim: str | None = None
        self.manual = False                     # a procura em curso foi pedida pela pessoa (bandeja)
        self._trava = threading.Lock()

    @property
    def ocupado(self) -> bool:
        return self.fase in ("procurando", "baixando", "pronto")

    def tick(self, agora: float) -> None:
        if self._inicio is None:
            self._inicio, self._proxima = agora, agora + PRIMEIRA_S
        if self._proxima is not None and agora >= self._proxima and not self.ocupado:
            self._proxima = agora + INTERVALO_S
            self._comecar(manual=False)

    def procurar_agora(self) -> None:
        if not self.ocupado:
            self._comecar(manual=True)

    def reiniciar(self) -> None:
        """O instalador baixado não pôde rodar: esquece ele, avisa "falhou" e volta a procurar."""
        self.caminho, self.fracao = None, 0.0
        self._acabar("falhou")

    def consumir_fim(self) -> str | None:
        with self._trava:
            fim, self._fim = self._fim, None
        return fim

    def _comecar(self, manual: bool) -> None:
        self.fase = "procurando"
        self.manual = manual
        if self._thread:
            threading.Thread(target=self._trabalho, args=(manual,), daemon=True, name="BlipUpdate").start()
        else:
            self._trabalho(manual)

    def _acabar(self, fim: str | None) -> None:
        with self._trava:
            self._fim = fim
        self.fase = "ociosa"

    def _trabalho(self, manual: bool) -> None:
        try:
            rel = self._procurar(self.atual)
        except Exception:                               # sem resposta: não dá para dizer "nada novo"
            self._acabar(None)
            return
        if rel is None:
            self._acabar("nada" if manual else None)
            return
        self.versao, self.fracao = rel.versao, 0.0
        self.fase = "baixando"

        def progresso(f: float) -> None:
            self.fracao = f
        try:
            caminho = self._baixar(rel, self.pasta, progresso=progresso)
        except Exception:
            caminho = None
        if caminho is None:
            self._acabar("falhou")
            return
        self.caminho, self.fracao = caminho, 1.0
        self.fase = "pronto"
