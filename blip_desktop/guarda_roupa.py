"""Guarda-roupa: qual cena de chapéu vem agora, e com que chapéu.

Três cenas trocam o chapéu dele: a do **chapéu novo** (ganhou um: cai do céu), a **troca do
dia** (o dia virou ou é data especial) e a **troca sorteada** (quando o diretor sorteia a cena
de trocar, ele escolhe outro chapéu ganho). Aqui fica só a escolha e o alvo guardado até a cena
pegar; vestir, segurar e soltar o chapéu continuam no `Comportamento` (é física e mão).

Python puro. O `rng` é o mesmo do `Comportamento` (sorteio com semente).
"""
from __future__ import annotations

import random

from . import chapeus as _chapeus
from .colecao import Colecao


class GuardaRoupa:
    def __init__(self, rng: random.Random):
        self._rng = rng
        self.novo: str | None = None                      # o chapéu que a cena CHAPEU_NOVO vai dar
        self.troca: tuple[str, str, bool] | None = None   # (alvo, fala, guarda o atual) da TROCAR_CHAPEU

    @staticmethod
    def revelados(col: Colecao) -> set[str]:
        """Chapéus ganhos que já tiveram a cena de chapéu novo (o pendente ainda é surpresa)."""
        return col.ganhos - set(col.pendentes)

    @classmethod
    def pode_trocar(cls, lugar: str, col: Colecao) -> bool:
        """A cena sorteada de trocar: só com chapéu na cabeça (sem = o dono quer ele sem) e
        pelo menos dois revelados."""
        return lugar == "cabeca" and sum(1 for c in _chapeus.CHAPEUS if c.id in cls.revelados(col)) >= 2

    def escolher_novo(self, col: Colecao, na_cabeca, fora_da_cabeca, dia: int) -> str | None:
        """O próximo chapéu ganho que merece cena (fica em `novo`). O que já está na cabeça conta
        como feito; o que o dono já tirou do inventário sai da fila sem cena."""
        for id in list(col.pendentes):
            if not _chapeus.conhecido(id):
                continue
            if na_cabeca(id):
                col.cena_feita(id, dia)
                continue
            if fora_da_cabeca(id):
                col.pendentes.remove(id)
                col.mudou = True
                continue
            self.novo = id
            return id
        return None

    def pegar_novo(self) -> str | None:
        id, self.novo = self.novo, None
        return id

    @staticmethod
    def troca_do_dia(col: Colecao, dia: int, data: str | None, fora_da_cabeca) -> tuple[str, str, bool] | None:
        """(alvo, fala, False) da troca do dia, ou None. Alvo "" = ficar sem chapéu."""
        alvo = col.troca_do_dia(dia, data)
        if alvo is None or (alvo and fora_da_cabeca(alvo)):
            return None
        fala = f"chapeu_data_{alvo}" if alvo and alvo == data else ("chapeu_troca" if alvo else "")
        return (alvo, fala, False)

    def pegar_troca(self, lugar: str, atual: str, ganhos: set[str], fora: set[str]) -> tuple[str, str, bool] | None:
        """A troca guardada (a do dia), se tem; senão sorteia outro chapéu ganho, revelado e
        conhecido (fora o da cabeça e os que estão na tela). Sem chapéu na cabeça não sorteia."""
        t, self.troca = self.troca, None
        if t is not None:
            return t
        if lugar != "cabeca":
            return None
        cands = [c.id for c in _chapeus.CHAPEUS
                 if c.id in ganhos and c.id != atual and _chapeus.menu_de(c.id) not in fora]
        return (self._rng.choice(cands), "chapeu_troca", True) if cands else None
