"""Vizinhos: o Blip repara nos outros Blips da rede.

Quem chegou ("Chegou o Blip de Ana"), o que os outros estão fazendo (foi dormir, está
dançando: ele dança junto) e o chapéu deles (igual ao dele, um que ele não tem e vira pista,
um que ele nem conhece). Com folgas, para não virar encheção.

Python puro. `ver(...)` recebe a lista da rede (~2×/s) e devolve avisos de saída:
("fala", gatilho, valores) e ("dancar",). Quem fala e quando é o `Comportamento`.
"""
from __future__ import annotations

import random

from . import chapeus as _chapeus
from . import correio

ESTADO_FALA_GAP_S = 150.0   # entre dois comentários sobre o que os outros Blips estão fazendo
ESTADO_FALA_CHANCE = 0.6    # nem toda mudança de estado de outro Blip rende comentário
REDE_CHEGOU_GAP_S = 120.0   # entre dois "chegou um Blip na rede"
# o que os outros Blips estão fazendo que rende comentário (rede_<estado> em falas_desktop.md)
ESTADOS_FALA = ("dormindo", "dancando", "skate", "voando", "lendo", "pipa", "cafe")


def rotulo(nome) -> str:
    return correio.limpar_nome(nome) or "Blip"


class Vizinhos:
    def __init__(self, rng: random.Random):
        self._rng = rng                              # o mesmo do Comportamento (sorteio com semente)
        self._vistos: set[str] = set()
        self._chegou_em = -1e9
        self._estados: dict[str, str] = {}          # id -> o que o outro Blip está fazendo
        self._fala_em = -1e9
        self._chapeus: dict[str, str] = {}          # id -> o chapéu do outro Blip
        self._pistas_dia: dict[str, int] = {}       # chapéu -> dia da última pista (só na sessão)

    def ver(self, t: float, pares: list[tuple], dia: int, ganhos) -> list[tuple]:
        """`pares`: (id, rótulo[, estado[, chapéu]]). `ganhos`: chapéus que ele já tem."""
        avisos: list[tuple] = []
        self._estados_passo(t, {str(p[0]): (rotulo(p[1]), p[2] if len(p) > 2 else "") for p in pares},
                            avisos)
        lista = [(str(p[0]), rotulo(p[1])) for p in pares]
        novos = [r for i, r in lista if i not in self._vistos]
        self._vistos |= {i for i, _ in lista}
        if novos and t - self._chegou_em >= REDE_CHEGOU_GAP_S:
            self._chegou_em = t
            if len(novos) == 1:
                avisos.append(("fala", "rede_chegou", {"nome": novos[0]}))
            else:
                avisos.append(("fala", "rede_chegaram", {"quantos": len(novos), "nomes": ", ".join(novos[:3])}))
        self._chapeus_passo(t, {str(p[0]): (rotulo(p[1]), p[3] if len(p) > 3 else "") for p in pares},
                            dia, ganhos, avisos)
        return avisos

    def _estados_passo(self, t: float, estados: dict[str, tuple[str, str]], avisos: list) -> None:
        mudou = []
        for i, (nome, estado) in estados.items():
            antes = self._estados.get(i)
            if antes is not None and estado and estado != antes and estado in ESTADOS_FALA:
                mudou.append((nome, estado))
        self._estados = {i: e for i, (_, e) in estados.items()}
        if not mudou or t - self._fala_em < ESTADO_FALA_GAP_S:
            return
        if self._rng.random() >= ESTADO_FALA_CHANCE:
            return
        nome, estado = self._rng.choice(mudou)
        self._fala_em = t
        avisos.append(("fala", "rede_" + estado, {"nome": nome}))
        if estado == "dancando":                     # o do outro está dançando: dança junto
            avisos.append(("dancar",))

    def _chapeus_passo(self, t: float, chapeus: dict[str, tuple[str, str]], dia: int, ganhos,
                       avisos: list) -> None:
        """Repara no chapéu dos outros: igual ao dele, um que ele não tem (pista) ou um que não conhece."""
        mudou = []
        for i, (nome, chapeu) in chapeus.items():
            chapeu = _chapeus.conferir_id(chapeu)
            if chapeu and chapeu != self._chapeus.get(i):
                mudou.append((nome, chapeu))
        self._chapeus = {i: _chapeus.conferir_id(c) for i, (_, c) in chapeus.items()}
        candidatos = []
        for nome, chapeu in mudou:
            if chapeu in ganhos:
                candidatos.append((nome, chapeu, "rede_chapeu_igual"))
            elif _chapeus.conhecido(chapeu):
                if self._pistas_dia.get(chapeu) != dia:
                    candidatos.append((nome, chapeu, f"pista_{chapeu}"))
            else:
                candidatos.append((nome, chapeu, "rede_chapeu_novo"))
        if not candidatos or t - self._fala_em < ESTADO_FALA_GAP_S:
            return
        if self._rng.random() >= ESTADO_FALA_CHANCE:
            return
        nome, chapeu, gatilho = self._rng.choice(candidatos)
        self._fala_em = t
        if gatilho.startswith("pista_"):
            self._pistas_dia[chapeu] = dia
        avisos.append(("fala", gatilho, {"nome": nome}))
