"""O que ele faz com o item que a pessoa entregou (ou deixou perto dele). Python puro.

A entrega (soltar devagar encostado nele) vira um pedido: a cena do item lê o pedido uma vez
no começo e usa a instância da pessoa (`Comportamento.pegar_do_chao`), em vez de tirar uma do
bolso. Skate e pipa têm o pedido deles (`skate.py` e o `_pipa_entregue` do `Comportamento`).
"""
from __future__ import annotations

import math

from .diretor import Evento

ENTREGA = {"bola": Evento.BOLA, "livro": Evento.LIVRO}    # item entregue -> a cena que ele começa
BOLA_ALCANCE_L = 6.0                        # lados: a BOLA do sorteio vai até a bola da pessoa
LIVRO_ALCANCE_L = 1.0                       # lados: o LIVRO (fica) só pega o que está ao alcance


ATINGE_VEL = 500.0                          # × k: mais devagar que isso só encosta (a entrega é até 300)
AVIAO_ANTES_L = 1.2                         # lados: o avião vindo a essa distância da cabeça, ele abaixa
REBOTE = 0.45                               # o que sobra da velocidade de quem bate nele e volta
ATINGE_FOLGA_L = 0.15                       # lados de folga em volta da cabeça


def atingiu(nome: str, x: float, y: float, vx: float, vy: float, voando: bool,
            cabeca: tuple[float, float, float, float], lado: float, k: float) -> bool:
    """O item que a pessoa jogou pega nele agora? Bola e livro: rápido e dentro da cabeça
    (`cabeca` = x, y, largura, altura). Avião: voando, na altura da cabeça e vindo para ela,
    a até AVIAO_ANTES_L (ele abaixa antes). Os outros itens ele não sente."""
    cx, cy, cl, ca = cabeca
    folga = ATINGE_FOLGA_L * lado
    na_altura = cy - folga <= y <= cy + ca + folga
    if nome == "aviao":
        meio = cx + cl / 2
        return (voando and na_altura and (meio - x) * vx > 0
                and abs(meio - x) <= cl / 2 + AVIAO_ANTES_L * lado)
    if nome not in ("bola", "livro") or math.hypot(vx, vy) < ATINGE_VEL * k:
        return False
    return na_altura and cx - folga <= x <= cx + cl + folga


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
