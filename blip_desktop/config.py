"""Configuração salva em %APPDATA%/BlipDesktop/config.json.

Cada campo é conferido sozinho: o que faltar ou vier estranho volta ao padrão
(config antiga, sem os campos novos, continua valendo)."""
from __future__ import annotations

import json
import os
from dataclasses import asdict, dataclass

FREQUENCIAS = ("pouco", "normal", "muito")
TAMANHOS = {"pequeno": 48, "medio": 64, "grande": 88}
AGITACOES = ("calmo", "normal", "agitado")


@dataclass
class Config:
    silenciado: bool = False
    frequencia: str = "normal"
    tamanho: str = "medio"
    agitacao: str = "normal"


def caminho_padrao() -> str:
    base = os.environ.get("APPDATA") or os.path.expanduser("~")
    return os.path.join(base, "BlipDesktop", "config.json")


def carregar_config(caminho: str) -> Config:
    try:
        with open(caminho, encoding="utf-8") as f:
            d = json.load(f)
    except (OSError, ValueError):
        return Config()
    if not isinstance(d, dict):
        return Config()
    padrao = Config()

    def escolha(nome: str, validos) -> str:
        v = d.get(nome)
        return v if isinstance(v, str) and v in validos else getattr(padrao, nome)

    sil = d.get("silenciado")
    return Config(
        silenciado=sil if isinstance(sil, bool) else padrao.silenciado,
        frequencia=escolha("frequencia", FREQUENCIAS),
        tamanho=escolha("tamanho", TAMANHOS),
        agitacao=escolha("agitacao", AGITACOES),
    )


def salvar_config(caminho: str, cfg: Config) -> None:
    os.makedirs(os.path.dirname(caminho), exist_ok=True)
    with open(caminho, "w", encoding="utf-8") as f:
        json.dump(asdict(cfg), f)
