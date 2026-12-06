"""Postagem: a parte do correio que é estado e conta.

O que sai para a rede (o aviãozinho esperando a cena jogar e a fila do que já pode ir), quantas
coisas de fora esperam na tela, onde chega o que vem de outro Blip, o pulinho do que sai da
carta, o alvo da bomba de tinta de fora e as falas do resultado e da leitura. Pôr dentro,
espalhar e embrulhar continuam no `Comportamento` (mexem nos objetos soltos); o formato do que
viaja é o `correio`.

Python puro. Sorteios com o `rng` do `Comportamento`, na mesma ordem de antes.
"""
from __future__ import annotations

import random

from .aderecos import Aviao, CaixaPapelao, Carta

MAX_CAIXINHAS = 4           # cartas, caixas e aviões de fora esperando na tela (mais que isso, recusa)
BOMBA_VOO_S = (0.9, 1.5)    # a bomba que veio de outro Blip voa isso até estourar
PULO_LADO = 120.0           # × k: os itens que saem da carta abrem em leque
PULO_ALTO = 150.0           # × k: um pulinho (a tinta não pode cair forte e estourar)

_RESULTADO = {"caixa": ("caixa_enviada", "caixa_falhou"), "aviao": ("aviao_enviado", "aviao_falhou")}


class Postagem:
    def __init__(self):
        self.aviao: dict | None = None                       # o aviãozinho que a cena vai jogar
        self._prontos: list[tuple[str, str, list[dict], str]] = []   # (par, tipo, itens, rótulo)

    def preparar_aviao(self, par: str, rotulo: str, texto: str) -> None:
        self.aviao = {"para": par, "rotulo": rotulo, "texto": texto}

    def pegar_aviao(self) -> dict | None:
        envio, self.aviao = self.aviao, None
        return envio

    def aviao_saiu(self, envio: dict | None) -> None:
        """O aviãozinho passou da borda: o que ele leva já pode ir pela rede."""
        if envio is not None:
            self.pronto(envio["para"], "aviao", [{"tipo": "papel", "texto": envio["texto"]}], envio["rotulo"])

    def pronto(self, par: str, tipo: str, itens: list[dict], rotulo: str) -> None:
        self._prontos.append((par, tipo, itens, rotulo))

    def prontos(self) -> list[tuple[str, str, list[dict], str]]:
        """O que já pode ir para a rede (lido uma vez, esvazia)."""
        p, self._prontos = self._prontos, []
        return p


def gatilho_resultado(ok: bool, tipo: str) -> str:
    """A fala de quando o app avisa se chegou no outro PC."""
    enviada, falhou = _RESULTADO.get(tipo, ("carta_enviada", "carta_falhou"))
    return enviada if ok else falhou


def gatilho_leitura(itens: list[dict], caixa: bool) -> str:
    """A fala de quando abre o que veio de outro Blip."""
    if any(i.get("tipo") == "rabisco" for i in itens):
        return "rabisco_chegou"
    return "caixa_lida" if caixa else "carta_lida"


def esperando(soltos) -> int:
    """Quantas coisas de fora estão na tela esperando abrir (carta ou caixa fechada com algo
    dentro, ou aviãozinho)."""
    n = 0
    for s in soltos:
        o = s.obj
        if s.sumindo or s.do_menu or not getattr(o, "de", ""):
            continue
        if isinstance(o, (Carta, CaixaPapelao)) and o.conteudo and not o.aberta:
            n += 1
        elif isinstance(o, Aviao):
            n += 1
    return n


def chegada_aviao(area: tuple, k: float, rng: random.Random) -> tuple[float, float, float]:
    """(sentido, x, y): o aviãozinho de fora entra voando por uma borda, no alto da tela."""
    sentido = rng.choice((-1.0, 1.0))
    x = area[0] - 40 * k if sentido > 0 else area[0] + area[2] + 40 * k
    y = area[1] + rng.uniform(0.15, 0.4) * area[3]
    return sentido, x, y


def chegada_x(area: tuple, rng: random.Random) -> float:
    """x onde a carta ou a caixa de fora cai (longe das bordas)."""
    margem = 0.1 * area[2]
    return rng.uniform(area[0] + margem, area[0] + area[2] - margem)


def pulo_para_fora(i: int, n: int, k: float) -> tuple[float, float]:
    """(vx, vy) do i-ésimo de n itens saindo da carta ou da caixa."""
    return (i - (n - 1) / 2) * PULO_LADO * k, -PULO_ALTO * k


def alvo_bomba(area: tuple, k: float, rng: random.Random) -> tuple[float, float, float, float]:
    """(x, y, tempo de voo, velocidade) da bomba de tinta de fora: estoura num lugar qualquer."""
    tx = rng.uniform(area[0] + 0.08 * area[2], area[0] + 0.92 * area[2])
    ty = rng.uniform(area[1] + 0.1 * area[3], area[1] + 0.85 * area[3])
    return tx, ty, rng.uniform(*BOMBA_VOO_S), rng.uniform(150, 400) * k
