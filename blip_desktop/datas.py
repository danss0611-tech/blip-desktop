"""Datas especiais: dias em que o Blip ganha um chapéu (Python puro, sem Qt).

Cada data é uma função `ativa(date)`, então o formato aceita data móvel (Páscoa...) depois.
A data é sempre injetada; aqui nunca se lê o relógio.
"""
from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from datetime import date


@dataclass(frozen=True)
class DataEspecial:
    id: str
    chapeu: str
    ativa: Callable[[date], bool]


DATAS: tuple[DataEspecial, ...] = (
    DataEspecial("natal", "gorro_natal", lambda d: d.month == 12 and d.day in (24, 25, 26)),
    DataEspecial("ano_novo", "cone_ano_novo",
                 lambda d: (d.month == 12 and d.day == 31) or (d.month == 1 and d.day == 1)),
)


def datas_de(d: date) -> list[DataEspecial]:
    return [x for x in DATAS if x.ativa(d)]


def chapeu_do_dia(d: date) -> str | None:
    """O chapéu da primeira data ativa em `d`, ou None."""
    ativas = datas_de(d)
    return ativas[0].chapeu if ativas else None
