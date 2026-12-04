"""Configuração salva em %APPDATA%/BlipDesktop/config.json.

Cada campo é conferido sozinho: o que faltar ou vier estranho volta ao padrão
(config antiga, sem os campos novos, continua valendo)."""
from __future__ import annotations

import json
import os
import uuid
from dataclasses import asdict, dataclass, field

FREQUENCIAS = ("pouco", "normal", "muito")
TAMANHOS = {"pequeno": 48, "medio": 64, "grande": 88}
AGITACOES = ("calmo", "normal", "agitado")


@dataclass
class Config:
    silenciado: bool = False
    frequencia: str = "normal"
    tamanho: str = "medio"
    agitacao: str = "normal"
    rotina: dict = field(default_factory=dict)      # faixa do dia -> dia em que já aconteceu
    atualizando_para: str = ""                      # saiu para instalar esta versão ("" = não)
    nome: str = ""                                  # como os outros Blips da rede te chamam
    id_rede: str = ""                               # id aleatório deste Blip na rede


def novo_id_rede() -> str:
    return uuid.uuid4().hex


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

    rotina = d.get("rotina")
    if not isinstance(rotina, dict):
        rotina = {}
    rotina = {k: v for k, v in rotina.items()
              if isinstance(k, str) and isinstance(v, int) and not isinstance(v, bool)}
    sil = d.get("silenciado")
    para = d.get("atualizando_para")
    nome = d.get("nome")
    ident = d.get("id_rede")
    return Config(
        silenciado=sil if isinstance(sil, bool) else padrao.silenciado,
        frequencia=escolha("frequencia", FREQUENCIAS),
        tamanho=escolha("tamanho", TAMANHOS),
        agitacao=escolha("agitacao", AGITACOES),
        rotina=rotina,
        atualizando_para=para if isinstance(para, str) else padrao.atualizando_para,
        nome=nome[:24] if isinstance(nome, str) else padrao.nome,
        id_rede=ident if isinstance(ident, str) and 8 <= len(ident) <= 64 and ident.isalnum() else "",
    )


def salvar_config(caminho: str, cfg: Config) -> None:
    os.makedirs(os.path.dirname(caminho), exist_ok=True)
    with open(caminho, "w", encoding="utf-8") as f:
        json.dump(asdict(cfg), f)
