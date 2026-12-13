"""Segredos: condições escondidas que dão chapéus (Python puro, sem Qt).

Nunca lê o relógio: `agora` e `sortear` chegam de fora.
"""
from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from datetime import datetime

from .datas import DATAS, DataEspecial
from .memoria import Memoria

COROA_CHANCE = 1 / 60           # ~2 meses de uso (plano de continuidade)
DIAS_TOUCA = 5

Condicao = Callable[[Memoria, datetime, "str | None", Callable[[], float]], bool]


@dataclass(frozen=True)
class Segredo:
    id: str
    premio: tuple[str, str]   # ("chapeu", id_do_chapeu)
    condicao: Condicao


def _de_data(data: DataEspecial) -> Segredo:
    return Segredo(f"data_{data.id}", ("chapeu", data.chapeu),
                   lambda mem, agora, evento, sortear: data.ativa(agora.date()))


def _coroa(mem, agora, evento, sortear) -> bool:
    return mem.primeira_vez_hoje("dia_sorteio_coroa", agora.toordinal()) and sortear() < COROA_CHANCE


SEGREDOS: tuple[Segredo, ...] = (
    *(_de_data(d) for d in DATAS),
    Segredo("bone_cutuque", ("chapeu", "bone_cutuque"),
            lambda mem, agora, evento, sortear: evento == "cutucada_7"),
    Segredo("touca", ("chapeu", "touca"),
            lambda mem, agora, evento, sortear: mem.valor("dias_sono_longo") >= DIAS_TOUCA),
    Segredo("coroa", ("chapeu", "coroa"), _coroa),
)


def checar(mem: Memoria, agora: datetime, evento: str | None, ganhos: set[str],
           sortear: Callable[[], float]) -> list[Segredo]:
    """Segredos que valeram agora, pulando os cujo chapéu já foi ganho."""
    return [s for s in SEGREDOS
            if s.premio[1] not in ganhos and s.condicao(mem, agora, evento, sortear)]
