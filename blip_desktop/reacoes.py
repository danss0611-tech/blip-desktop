"""Livro de poses: o que cada marcação [nome] faz com o Blip (porte de
reacaoExpressao, reacoes.cpp, com os nomes de fala_comandos.cpp)."""
from __future__ import annotations

import unicodedata
from dataclasses import dataclass, replace

from .animacao import Gesto
from .rosto import Efeito, Humor


@dataclass(frozen=True)
class Reacao:
    humor: Humor | None = None        # None = não muda o rosto
    gesto: Gesto | None = None
    humor_s: float = 0.0
    gesto_s: float = 0.0
    efeito: Efeito | None = None
    efeito_s: float | None = None     # None = duração padrão do efeito
    pular: bool = False
    olhar: tuple[float, float] | None = None
    volta: bool = False               # [volta]: cancela e volta ao rosto de repouso


H, G, E = Humor, Gesto, Efeito
_TABELA: dict[str, Reacao] = {
    "volta": Reacao(volta=True),
    "normal": Reacao(H.NORMAL, None, 1.5),
    "feliz": Reacao(H.FELIZ, None, 1.8),
    "triste": Reacao(H.TRISTE, None, 2.2),
    "bravo": Reacao(H.BRAVO, None, 1.8),
    "confuso": Reacao(H.CONFUSO, None, 1.8),
    "cocando": Reacao(H.CONFUSO, G.COCAR, 1.8, 1.6),
    "surpreso": Reacao(H.SURPRESO, None, 1.0, efeito=E.SUSTO),
    "piscadela": Reacao(H.PISCADELA, None, 0.9),
    "coracao": Reacao(H.CORACAO, None, 2.0),
    "atento": Reacao(H.ATENTO, None, 1.8),
    "achei": Reacao(H.BRILHO, G.COMEMORAR, 2.0, 1.4),
    "animado": Reacao(H.ANIMADO, None, 2.0),
    "entediado": Reacao(H.ENTEDIADO, None, 2.5),
    "sonolento": Reacao(H.SONOLENTO, None, 2.5),
    "comemorando": Reacao(H.FELIZ, G.COMEMORAR, 1.8, 1.4, pular=True),
    "acenando": Reacao(None, G.ACENAR, 0.0, 1.4),
    "orgulhoso": Reacao(H.ORGULHOSO, G.CINTURA, 1.8, 1.8, olhar=(0.5, -0.5)),
    "recusando": Reacao(H.RECUSANDO, G.CRUZAR, 1.8, 1.8, olhar=(0.8, -0.4)),
    "pensando": Reacao(H.PENSANDO, None, 3.0, olhar=(0.7, -0.8)),
    "dancando": Reacao(H.ANIMADO, G.DANCAR, 2.5, 2.5),
    "pulo": Reacao(pular=True),
    "tramando": Reacao(H.TRAMANDO, G.ESFREGAR, 2.5, 2.5, olhar=(-0.5, 0.1)),
    "pego": Reacao(H.PEGO, G.ESCONDER, 2.2, 2.2, olhar=(0.0, -0.9)),
    "cedendo": Reacao(H.NORMAL, None, 1.5, efeito=E.REVIRAR),
    "murchou": Reacao(H.TRISTE, G.PENDER, 2.5, 2.5, efeito=E.MURCHAR),
    "alivio": Reacao(H.NORMAL, None, 1.0, efeito=E.SUSPIRO),
    "encantado": Reacao(H.ENCANTADO, G.ROSTO, 1.8, 1.5, pular=True),
    "segredo": Reacao(H.SEGREDO, G.SEGREDO, 2.0, 2.0, olhar=(0.8, 0.0)),
    "pergunta": Reacao(H.PERGUNTA, None, 1.5),
    "exclamacao": Reacao(efeito=E.ESTICAR, pular=True),
    "cantarolando": Reacao(H.FELIZ, None, 3.0, efeito=E.BALANCO),
    "assobiando": Reacao(H.NORMAL, None, 2.5, efeito=E.ASSOBIO),
    "hal": Reacao(H.HAL, None, 4.0),
    "bocejo": Reacao(efeito=E.BOCEJO),
    "indisposto": Reacao(H.INDISPOSTO, None, 2.5),
    "carregando": Reacao(H.CARREGANDO, None, 2.0),
}


def normalizar(nome: str) -> str:
    sem = unicodedata.normalize("NFD", nome.strip().lower())
    return "".join(c for c in sem if not unicodedata.combining(c))


def conhecida(nome: str) -> bool:
    return normalizar(nome) in _TABELA


def reacao(nome: str, ms: int = 0) -> Reacao | None:
    r = _TABELA.get(normalizar(nome))
    if r is None or ms <= 0:
        return r
    s = ms / 1000.0
    return replace(r,
                   humor_s=s if r.humor_s > 0 else r.humor_s,
                   gesto_s=s if r.gesto is not None else r.gesto_s,
                   efeito_s=s if r.efeito is not None else r.efeito_s)
