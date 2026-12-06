"""Skate do Blip: o pedido da cena e as contas do skate solto.

A cena SKATE começa por três caminhos: o dono **entregou** o skate (soltou encostado nele), o
dono **largou o Blip em cima** de um skate parado (pula a caminhada) ou ele mesmo vai dar
**uma volta antes de guardar** um skate esquecido. Aqui fica esse pedido até a cena pegar, onde
o skate fica quando ele desce e quando um skate arremessado dá susto. Subir, descer e segurar
continuam no `Comportamento` (mexem na mão e nos objetos soltos).

Python puro.
"""
from __future__ import annotations

SUSTO_VX = 300.0            # px/s (× k): mais devagar que isso, o skate passando não assusta
SUSTO_PERTO = 0.4           # × lado: só assusta passando bem por baixo dele
LADO_DESCE = 0.8            # × lado: o skate fica desse tanto ao lado quando ele desce


class SkateDoBlip:
    def __init__(self):
        self.entregue: int | None = None        # o skate que a cena vai pegar
        self.ja_em_cima = False                 # largado em cima do skate: pula a caminhada
        self.para_guardar = False               # a volta de skate é antes de guardá-lo

    def entregar(self, ident: int) -> None:
        self.entregue = ident

    def pousou(self, ident: int) -> None:
        self.entregue, self.ja_em_cima = ident, True

    def volta_antes_de_guardar(self, ident: int) -> None:
        self.entregue, self.para_guardar = ident, True

    def nao_comecou(self) -> None:
        """A cena não pegou: o pedido some."""
        self.entregue, self.ja_em_cima, self.para_guardar = None, False, False

    def pegar_ja_em_cima(self) -> bool:
        """A cena pergunta uma vez se ele já está em cima."""
        ja, self.ja_em_cima = self.ja_em_cima, False
        return ja

    def montou(self) -> None:
        self.entregue = None

    def fim_de_cena(self) -> None:
        self.para_guardar = self.ja_em_cima = False     # valiam só para esta cena

    def desceu(self, terminou: bool) -> bool:
        """Desceu do skate: True se era a volta antes de guardar e ela terminou (guarda já)."""
        guardar, self.para_guardar = self.para_guardar and terminou, False
        return guardar


def lugar_ao_descer(x_blip: float, lado: float, area: tuple, meia_tabua: float) -> float:
    """x do skate quando ele desce: ao lado (à direita, ou à esquerda se não cabe), dentro da tela."""
    x0, x1 = area[0] + meia_tabua, area[0] + area[2] - meia_tabua
    x = x_blip + LADO_DESCE * lado
    if x > x1:
        x = x_blip - LADO_DESCE * lado
    return min(max(x, x0), x1)


def susto(passou: bool, dx: float, lado: float, pego: bool, vx: float, k: float,
          y: float, chao: float) -> tuple[bool, bool]:
    """Skate arremessado cruzando o Blip: (passou agora, assusta agora). Uma vez por passagem:
    longe dele, a passagem zera."""
    if dx > lado:
        return False, False
    if passou or pego or abs(vx) < SUSTO_VX * k or dx > SUSTO_PERTO * lado or y < chao - lado:
        return passou, False
    return True, True
