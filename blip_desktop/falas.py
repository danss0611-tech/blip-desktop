"""Falas do Blip: leitura do banco do aparelho e sorteio sem repetir."""
from __future__ import annotations

import random
import re
from collections import deque
from dataclasses import dataclass


@dataclass(frozen=True)
class Fala:
    id: str
    raridade: str
    linhas: list[str]


FALAS_EMBUTIDAS: list[Fala] = [
    Fala("EMB-01", "COMUM", ["Não sou fofo.", "Sou compacto.", "É diferente."]),
    Fala("EMB-02", "COMUM", ["Eu faço tudo que você pede.", "Reclamando.", "Mas faço."]),
    Fala("EMB-03", "COMUM", ["Estou aqui.", "Não precisa agradecer."]),
]

_CABECALHO = re.compile(r"^### ((?:PAPO|OI)-\d+) — (\S+)", re.M)
_BLOCO = re.compile(r"```text\n(.*?)```", re.S)
_TAG = re.compile(r"\[[^\]\n]{1,24}\]")
_PENSAMENTO = re.compile(r"~([^~\n]+)~")


def _limpar(texto: str) -> list[str]:
    texto = _TAG.sub("", texto).replace("|", "")
    linhas: list[str] = []
    for bruta in texto.split("\n"):
        # pensamento vai para linha própria
        pos = 0
        for m in _PENSAMENTO.finditer(bruta):
            antes = bruta[pos:m.start()].strip()
            if antes:
                linhas.append(antes)
            linhas.append(m.group(1).strip())
            pos = m.end()
        resto = bruta[pos:].strip()
        if resto:
            linhas.append(resto)
    return linhas


def _parse(md: str) -> list[Fala]:
    falas: list[Fala] = []
    cabecalhos = list(_CABECALHO.finditer(md))
    for i, c in enumerate(cabecalhos):
        fim = cabecalhos[i + 1].start() if i + 1 < len(cabecalhos) else len(md)
        bloco = _BLOCO.search(md, c.end(), fim)
        if not bloco or "{" in bloco.group(1):
            continue
        linhas = _limpar(bloco.group(1))
        if linhas:
            falas.append(Fala(c.group(1), c.group(2), linhas))
    return falas


def carregar_falas(caminho: str | None) -> list[Fala]:
    if not caminho:
        return list(FALAS_EMBUTIDAS)
    try:
        with open(caminho, encoding="utf-8") as f:
            falas = _parse(f.read())
    except OSError:
        return list(FALAS_EMBUTIDAS)
    return falas or list(FALAS_EMBUTIDAS)


class Sorteador:
    def __init__(self, falas: list[Fala], memoria: int = 8, rng: random.Random | None = None):
        self._falas = [f for f in falas if f.raridade == "COMUM"]
        self._recentes: deque[str] = deque(maxlen=memoria)
        self._rng = rng or random.Random()

    def proxima(self) -> Fala | None:
        if not self._falas:
            return None
        livres = [f for f in self._falas if f.id not in self._recentes] or self._falas
        escolhida = self._rng.choice(livres)
        self._recentes.append(escolhida.id)
        return escolhida
