"""Tabela de textos da interface (menus, opções, avisos, dicas): tudo o que a pessoa lê e
não é fala do Blip (as falas estão em `falas_desktop.md`).

Um JSON por idioma em `blip_desktop/textos/` (`pt-BR.json` é o completo). Num idioma novo,
basta o arquivo com as chaves traduzidas: o que faltar sai em português. `{nome}` no texto
vira o valor passado (`t("form.papel_de", nome="Ana")`). Python puro.
"""
from __future__ import annotations

import json
import os
import sys

PADRAO = "pt-BR"


def _pasta() -> str:
    base = getattr(sys, "_MEIPASS", None)            # empacotado: a cópia vai junto
    if base and os.path.isdir(os.path.join(base, "blip_desktop", "textos")):
        return os.path.join(base, "blip_desktop", "textos")
    return os.path.join(os.path.dirname(os.path.abspath(__file__)), "textos")


PASTA = _pasta()
_atual: dict[str, str] = {}
_idioma = ""


class _Sobra(dict):
    def __missing__(self, chave):
        return "{" + chave + "}"


def _ler(idioma: str) -> dict[str, str]:
    try:
        with open(os.path.join(PASTA, idioma + ".json"), encoding="utf-8") as f:
            d = json.load(f)
    except (OSError, ValueError):
        return {}
    return {k: v for k, v in d.items() if isinstance(k, str) and isinstance(v, str)} if isinstance(d, dict) else {}


def idiomas() -> list[str]:
    try:
        return sorted(n[:-5] for n in os.listdir(PASTA) if n.endswith(".json"))
    except OSError:
        return [PADRAO]


def definir_idioma(idioma: str) -> None:
    global _atual, _idioma
    tabela = _ler(PADRAO)
    if idioma != PADRAO:
        tabela.update(_ler(idioma))
    _atual, _idioma = tabela, idioma


def idioma() -> str:
    return _idioma or PADRAO


def t(chave: str, **valores) -> str:
    if not _atual:
        definir_idioma(_idioma or PADRAO)
    texto = _atual.get(chave, chave)
    return texto.format_map(_Sobra(valores)) if valores else texto
