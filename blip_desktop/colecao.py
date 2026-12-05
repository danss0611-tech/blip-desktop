"""Coleção de chapéus do Blip: o que já ganhou, quem usa qual (Python puro, sem Qt).

Nunca lê o relógio: o dia (ordinal) vem de fora. Toda mudança põe `mudou = True`.
"""
from __future__ import annotations

from . import chapeus as _chapeus


class Colecao:
    def __init__(self, chapeus: list[str], dono: str = "", cabeca: str = "",
                 cabeca_dia: int = 0, pendentes: list[str] | None = None):
        self.chapeus: list[str] = list(chapeus)
        self.dono = dono
        self.cabeca = cabeca
        self.cabeca_dia = cabeca_dia
        self.pendentes: list[str] = list(pendentes) if pendentes else []
        self.mudou = False

    @property
    def ganhos(self) -> set[str]:
        return set(self.chapeus)

    def ganhar(self, id: str) -> bool:
        """Chapéu novo entra na coleção e na fila de cenas; repetido não muda nada."""
        if id in self.chapeus:
            return False
        self.chapeus.append(id)
        self.pendentes.append(id)
        self.mudou = True
        return True

    def proximo_pendente(self) -> str | None:
        return self.pendentes[0] if self.pendentes else None

    def cena_feita(self, id: str, dia: int) -> None:
        """A cena do chapéu novo acabou: ele sai da fila e vai para a cabeça (hoje)."""
        if id in self.pendentes:
            self.pendentes.remove(id)
        self.cabeca = id
        self.cabeca_dia = dia
        self.mudou = True

    def chapeu_do_dia(self, dia: int, data_chapeu: str | None) -> str:
        if self.cabeca_dia == dia:
            id = self.cabeca
        elif data_chapeu and data_chapeu in self.chapeus:
            id = data_chapeu
        else:
            id = self.dono
        return id if _chapeus.conhecido(id) else ""

    def troca_do_dia(self, dia: int, data_chapeu: str | None) -> str | None:
        """Chapéu a vestir com cena porque o dia virou ou é data; None se nada a trocar."""
        novo = self.chapeu_do_dia(dia, data_chapeu)
        if novo != self.cabeca and self.cabeca_dia != dia:
            return novo
        return None

    def vestir(self, id: str, dia: int) -> None:
        self.cabeca = id
        self.cabeca_dia = dia
        self.mudou = True

    def dar(self, id: str, dia: int) -> str:
        """Define o dono, veste e devolve o chapéu que estava na cabeça."""
        antigo = self.cabeca
        self.dono = id
        self.vestir(id, dia)
        return antigo

    def tirar(self) -> None:
        self.dono = ""
        self.cabeca = ""
        self.mudou = True
