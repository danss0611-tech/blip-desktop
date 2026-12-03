"""Bancos de falas por gatilho e sorteio sem repetir.

- blip_banco_de_falas.md: cópia do banco do aparelho (não é editado aqui).
  PAPO/OI/POP pelo cabeçalho `### ID — RARIDADE`; outras seções pelo título.
- falas_desktop.md: falas só do desktop, `## gatilho` + blocos ```text.
O texto fica bruto (com marcações); quem diz é fala.preparar + Locutor.
"""
from __future__ import annotations

import random
import re
from collections import deque
from dataclasses import dataclass


@dataclass(frozen=True)
class Fala:
    id: str
    gatilho: str
    raridade: str
    texto: str


FALAS_EMBUTIDAS: list[Fala] = [
    Fala("EMB-01", "papo", "COMUM", "Não sou fofo.|\nSou compacto.\nÉ diferente."),
    Fala("EMB-02", "papo", "COMUM", "Eu faço tudo que você pede.|\nReclamando.\nMas faço."),
    Fala("EMB-03", "papo", "COMUM", "Estou aqui.|\nNão precisa agradecer."),
]

# Falas do aparelho que não fazem sentido no PC (bateria, rádio, os 4 botões
# do aparelho, "qualquer botão me acorda").
BLOQUEADAS = frozenset({"OI-07", "HUM-03", "PENSA-07", "SONO-01"})

_RARIDADES = ("ÚNICA", "EASTER_EGG", "RARA", "COMUM")
_ID_CAB = re.compile(r"^### ([A-Z]+(?:-[A-Z]+)*-\d+) — (\S+)")
_ID_NEGRITO = re.compile(r"^\*\*([A-Z]+(?:-[A-Z]+)*-\d+)\*\*(.*)")
# travessuras do aparelho que servem no PC (eventos raros do diretor)
_TRAVESSURAS = {"TRV-PIX": "glitch", "TRV-ERR": "falso_erro", "TRV-HAL": "hal"}


def _raridade(texto: str) -> str:
    for r in _RARIDADES:
        if r in texto:
            return r
    return "COMUM"


def _blocos(md: str):
    """Gera (secao, subsecao, id, raridade, texto) para cada bloco ```text."""
    secao = sub = ""
    ident, rar = None, "COMUM"
    linhas = md.splitlines()
    i = 0
    while i < len(linhas):
        ln = linhas[i]
        if ln.startswith("## "):
            secao, sub, ident, rar = ln[3:].strip(), "", None, "COMUM"
        elif ln.startswith("### "):
            m = _ID_CAB.match(ln)
            if m:
                ident, rar = m.group(1), _raridade(m.group(2))
            else:
                sub, ident, rar = ln[4:].strip(), None, _raridade(ln)
        elif _ID_NEGRITO.match(ln):
            m = _ID_NEGRITO.match(ln)
            ident, rar = m.group(1), _raridade(m.group(2))
        elif ln.strip() == "```text":
            corpo = []
            i += 1
            while i < len(linhas) and linhas[i].strip() != "```":
                corpo.append(linhas[i])
                i += 1
            yield secao, sub, ident, rar, "\n".join(corpo).strip()
        i += 1


def _gatilho(secao: str, sub: str, ident: str | None) -> str | None:
    if ident and ident.split("-")[0] in ("PAPO", "POP"):
        return "papo"
    if ident and ident.startswith("OI-"):
        return "oi"
    if secao.startswith("Segurar BACK"):
        return "carinho"
    if secao.startswith("BACK insistente"):
        return "easter" if sub.startswith("7º") else "insistente"
    if secao.startswith("Puxar assunto") and ident and ident.startswith("HUM-"):
        return "noite" if ident == "HUM-07" else "papo"
    if secao.startswith("Dormir e acordar") and ident:
        if ident == "SONO-01":
            return "dormir"
        if ident == "SONO-02":
            return "sonho"
        if ident in ("SONO-03", "SONO-04", "SONO-05"):
            return "acordou"
    if secao.startswith("Pensamentos soltos") and ident and ident.startswith("PENSA-"):
        return "pensamento"
    if secao.startswith("Travessura") and ident:
        return _TRAVESSURAS.get(ident.rsplit("-", 1)[0])
    return None


def carregar_banco_aparelho(caminho: str | None) -> list[Fala]:
    try:
        with open(caminho, encoding="utf-8") as f:
            md = f.read()
    except (OSError, TypeError):
        return list(FALAS_EMBUTIDAS)
    falas: list[Fala] = []
    contagem: dict[str, int] = {}
    for secao, sub, ident, rar, texto in _blocos(md):
        g = _gatilho(secao, sub, ident)
        if g is None or not texto or "{" in texto or ident in BLOQUEADAS:
            continue
        if "BACK" in texto:
            continue
        n = contagem[g] = contagem.get(g, 0) + 1
        fid = ident if ident and g not in ("insistente", "sonho") else f"{g.upper()}-{n}"
        if g == "insistente":
            fid = f"INS-{n}"
        falas.append(Fala(fid, g, rar, texto))
    return falas or list(FALAS_EMBUTIDAS)


def carregar_banco_desktop(caminho: str | None) -> list[Fala]:
    try:
        with open(caminho, encoding="utf-8") as f:
            md = f.read()
    except (OSError, TypeError):
        return []
    falas: list[Fala] = []
    contagem: dict[str, int] = {}
    for secao, _sub, _ident, _rar, texto in _blocos(md):
        g = secao.split()[0] if secao else ""
        if not g or not texto or "{" in texto:
            continue
        n = contagem[g] = contagem.get(g, 0) + 1
        falas.append(Fala(f"DSK-{g}-{n}", g, "COMUM", texto))
    return falas


class Banco:
    """Sorteia por gatilho sem repetir as últimas `memoria`; RARA no máximo
    uma vez por sessão; ÚNICA/EASTER_EGG só quando o gatilho não tem outra."""

    def __init__(self, falas: list[Fala], rng: random.Random | None = None, memoria: int = 16):
        self._rng = rng or random.Random()
        self._por: dict[str, list[Fala]] = {}
        for f in falas:
            self._por.setdefault(f.gatilho, []).append(f)
        self._recentes: deque[str] = deque(maxlen=memoria) if memoria > 0 else deque(maxlen=1)
        self._memoria = memoria
        self._raras_ditas: set[str] = set()

    def tem(self, gatilho: str) -> bool:
        return bool(self._por.get(gatilho))

    def sortear(self, gatilho: str) -> Fala | None:
        todas = self._por.get(gatilho, [])
        comuns = [f for f in todas if f.raridade in ("COMUM", "RARA") and f.id not in self._raras_ditas]
        candidatas = comuns or (todas if not any(f.raridade in ("COMUM", "RARA") for f in todas) else [])
        if not candidatas:
            return None
        livres = [f for f in candidatas if self._memoria == 0 or f.id not in self._recentes] or candidatas
        f = self._rng.choice(livres)
        if self._memoria:
            self._recentes.append(f.id)
        if f.raridade == "RARA":
            self._raras_ditas.add(f.id)
        return f

    def em_ordem(self, gatilho: str, i: int) -> Fala | None:
        lista = self._por.get(gatilho, [])
        return lista[i] if 0 <= i < len(lista) else None
