"""Catálogo de chapéus do Blip (Python puro, sem Qt nem Win32).

Cada chapéu tem um id estável (vai para a config e para a rede); o nome no menu vem da tabela
de textos (`chapeu.<id>`).
O inventário mostra os chapéus nesta ordem; quais estão destrancados é com `colecao`.
"""
from __future__ import annotations

import re
from dataclasses import dataclass

from .textos import t


@dataclass(frozen=True)
class Chapeu:
    id: str

    @property
    def chave(self) -> str:
        return f"chapeu.{self.id}"

    @property
    def rotulo(self) -> str:
        return t(self.chave)


CHAPEUS: tuple[Chapeu, ...] = (
    Chapeu("gorro_natal"),
    Chapeu("cone_ano_novo"),
    Chapeu("bone_cutuque"),
    Chapeu("touca"),
    Chapeu("coroa"),
)
POR_ID: dict[str, Chapeu] = {c.id: c for c in CHAPEUS}

PREFIXO = "chapeu:"
_PADRAO = re.compile(r"[a-z0-9_]{1,24}")


def conferir_id(v) -> str:
    """O id se tiver o formato certo, senão "". Não exige ser conhecido (chapéu de versão
    mais nova ainda passa)."""
    if isinstance(v, str) and _PADRAO.fullmatch(v):
        return v
    return ""


def conhecido(id: str) -> bool:
    return id in POR_ID


def menu_de(id: str) -> str:
    """Nome da entrada do menu para o chapéu."""
    return PREFIXO + id


def id_do_menu(nome: str) -> str | None:
    """O id do chapéu de uma entrada do menu, ou None se não for de chapéu."""
    if isinstance(nome, str) and nome.startswith(PREFIXO):
        return conferir_id(nome[len(PREFIXO):]) or None
    return None
