"""O que ele faz com o item que a pessoa entregou (ou deixou perto dele). Python puro.

A entrega (soltar devagar encostado nele) vira um pedido: a cena do item lê o pedido uma vez
no começo e usa a instância da pessoa (`Comportamento.pegar_do_chao`), em vez de tirar uma do
bolso. Skate e pipa têm o pedido deles (`skate.py` e o `_pipa_entregue` do `Comportamento`).
"""
from __future__ import annotations

from .diretor import Evento

ENTREGA = {"bola": Evento.BOLA, "livro": Evento.LIVRO}    # item entregue -> a cena que ele começa
BOLA_ALCANCE_L = 6.0                        # lados: a BOLA do sorteio vai até a bola da pessoa
LIVRO_ALCANCE_L = 1.0                       # lados: o LIVRO (fica) só pega o que está ao alcance


class Usos:
    def __init__(self) -> None:
        self._pedido: int | None = None     # o id do item entregue, até a cena ler

    def entregar(self, ident: int) -> None:
        self._pedido = ident

    def consumir(self) -> int | None:
        """O item entregue (uma vez só)."""
        ident, self._pedido = self._pedido, None
        return ident

    def esquecer(self) -> None:
        self._pedido = None
