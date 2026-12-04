"""Banco de falas por gatilho e sorteio sem repetir.

falas_desktop.md: `## gatilho` + blocos ```text; um subtítulo `### RARA` ou
`### ÚNICA` (ou `### COMUM`) vale para os blocos seguintes da seção. Sem o
arquivo (ou sem fala nele), ficam as embutidas.
O texto fica bruto (com marcações); quem diz é fala.preparar + Locutor.
`{2-6}` vira um número sorteado de 2 a 6 cada vez que a fala sai; `{nome}`, `{nomes}`,
`{quantos}` e `{eu}` ficam no texto para quem diz preencher (Comportamento.dizer).
"""
from __future__ import annotations

import random
import re
from collections import deque
from dataclasses import dataclass, replace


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

_NUMERO = re.compile(r"\{(\d+)-(\d+)\}")
_VARIAVEIS = re.compile(r"\{(nome|nomes|quantos|eu)\}")

_RARIDADES = ("ÚNICA", "EASTER_EGG", "RARA", "COMUM")


def _raridade(texto: str) -> str:
    for r in _RARIDADES:
        if r in texto:
            return r
    return "COMUM"


def _fim_sem_fechar(ln: str) -> bool:
    """Título ou bloco novo dentro de um bloco: a ``` de fechar foi esquecida."""
    return ln.startswith(("## ", "### ")) or ln.strip().startswith("```")


def _blocos(md: str):
    """Gera (secao, raridade, texto) para cada bloco ```text. Um bloco sem a ```
    de fechar termina no próximo título ou bloco (que continua valendo), então
    o estrago fica só nessa fala, sem engolir a seção seguinte."""
    secao, rar = "", "COMUM"
    linhas = md.splitlines()
    i = 0
    while i < len(linhas):
        ln = linhas[i]
        if ln.startswith("## "):
            secao, rar = ln[3:].strip(), "COMUM"
        elif ln.startswith("### "):
            rar = _raridade(ln)
        elif ln.strip() == "```text":
            corpo = []
            i += 1
            while i < len(linhas) and linhas[i].strip() != "```":
                if _fim_sem_fechar(linhas[i]):
                    i -= 1                      # a linha volta para o laço de fora
                    break
                corpo.append(linhas[i])
                i += 1
            yield secao, rar, "\n".join(corpo).strip()
        i += 1


def carregar_falas(caminho: str | None) -> list[Fala]:
    """Todas as falas do arquivo, com ids `gatilho-n` na ordem em que aparecem.
    Lê UTF-8 (com ou sem BOM); salvo em ANSI pelo Bloco de Notas, lê como cp1252
    (o que nem assim for letra vira �): o app abre de qualquer jeito."""
    try:
        with open(caminho, "rb") as f:
            dados = f.read()
    except (OSError, TypeError):
        return list(FALAS_EMBUTIDAS)
    try:
        md = dados.decode("utf-8-sig")
    except UnicodeDecodeError:
        md = dados.decode("cp1252", errors="replace")
    falas: list[Fala] = []
    contagem: dict[str, int] = {}
    for secao, rar, texto in _blocos(md):
        g = secao.split()[0].lower() if secao else ""      # `## Papo` também é papo
        if not g or not texto or "{" in _VARIAVEIS.sub("", _NUMERO.sub("", texto)):
            continue
        n = contagem[g] = contagem.get(g, 0) + 1
        falas.append(Fala(f"{g}-{n}", g, rar, texto))
    return falas or list(FALAS_EMBUTIDAS)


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
        return self._com_numeros(f)

    def em_ordem(self, gatilho: str, i: int) -> Fala | None:
        lista = self._por.get(gatilho, [])
        return self._com_numeros(lista[i]) if 0 <= i < len(lista) else None

    def _com_numeros(self, f: Fala) -> Fala:
        """Troca cada `{a-b}` por um número sorteado entre a e b."""
        if "{" not in f.texto:
            return f
        def numero(m: re.Match) -> str:
            a, b = sorted((int(m.group(1)), int(m.group(2))))
            return str(self._rng.randint(a, b))
        return replace(f, texto=_NUMERO.sub(numero, f.texto))
