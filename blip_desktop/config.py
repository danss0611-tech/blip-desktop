"""Configuração salva em %APPDATA%/BlipDesktop/config.json."""
from __future__ import annotations

import json
import os
from dataclasses import asdict, dataclass

FREQUENCIAS = ("pouco", "normal", "muito")


@dataclass
class Config:
    silenciado: bool = False
    frequencia: str = "normal"


def caminho_padrao() -> str:
    base = os.environ.get("APPDATA") or os.path.expanduser("~")
    return os.path.join(base, "BlipDesktop", "config.json")


def carregar_config(caminho: str) -> Config:
    try:
        with open(caminho, encoding="utf-8") as f:
            d = json.load(f)
        freq = d.get("frequencia", "normal")
        return Config(bool(d.get("silenciado", False)), freq if freq in FREQUENCIAS else "normal")
    except (OSError, ValueError, AttributeError):
        return Config()


def salvar_config(caminho: str, cfg: Config) -> None:
    os.makedirs(os.path.dirname(caminho), exist_ok=True)
    with open(caminho, "w", encoding="utf-8") as f:
        json.dump(asdict(cfg), f)
