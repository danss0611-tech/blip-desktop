"""Fala do Blip: lê as marcações do banco e diz letra por letra (porte de fala.cpp).

Marcações: `[nome]`/`[nome:ms]` mudam a cara no ponto exato do texto; `|` é
pausa; `~texto~` é pensamento (linha própria, sem voz); `[som:x]` some (o
desktop é mudo). Uma tag que não existe fica no texto como está.
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field

from .reacoes import conhecida, normalizar

INICIO_S = 0.30
LETRA_S = 0.036
LETRA_PENSA_S = 0.020
VIRGULA_S = 0.17
PONTO_S = 0.38
PAUSA_S = 0.54
LEITURA_BASE, LEITURA_LETRA, LEITURA_MIN, LEITURA_MAX = 1.6, 0.06, 2.5, 7.0
FADE_S = 0.15

_TAG = re.compile(r"\[([^\]\n]{1,24})\]")
_VOGAIS = set("aeiouáàâãéêíóôõúü")


@dataclass
class Marca:
    pos: int
    tipo: str          # "expressao" | "pensar"
    nome: str = ""
    ms: int = 0


@dataclass
class Preparada:
    letras: str = ""
    pensa: list[bool] = field(default_factory=list)
    pausas: set[int] = field(default_factory=set)
    marcas: list[Marca] = field(default_factory=list)


def preparar(texto: str) -> Preparada:
    p = Preparada()
    letras: list[str] = []
    pensando = False
    quebrar_depois = False

    def por(c: str) -> None:
        nonlocal quebrar_depois
        if quebrar_depois and c not in " \n":
            if letras and letras[-1] != "\n":
                letras.append("\n"); p.pensa.append(False)
            quebrar_depois = False
        if quebrar_depois and c == " ":
            return
        letras.append(c)
        p.pensa.append(pensando)

    i = 0
    while i < len(texto):
        c = texto[i]
        if c == "[":
            m = _TAG.match(texto, i)
            if m:
                nome, _, arg = m.group(1).partition(":")
                if normalizar(nome) == "som":
                    i = m.end(); continue
                if conhecida(nome) and (arg == "" or arg.isdigit()):
                    p.marcas.append(Marca(len(letras), "expressao", normalizar(nome), int(arg or 0)))
                    i = m.end(); continue
        if c == "|":
            if letras:
                p.pausas.add(len(letras) - 1)
            i += 1; continue
        if c == "~":
            if not pensando:
                while letras and letras[-1] == " ":
                    letras.pop(); p.pensa.pop()
                if letras and letras[-1] != "\n":
                    letras.append("\n"); p.pensa.append(False)
                p.marcas.append(Marca(len(letras), "pensar"))
                pensando = True
            else:
                pensando = False
                quebrar_depois = True
            i += 1; continue
        por(c)
        i += 1
    p.letras = "".join(letras)
    return p


def tempo_leitura(p: Preparada) -> float:
    n = len(p.letras.replace("\n", ""))
    return max(LEITURA_MIN, min(LEITURA_MAX, LEITURA_BASE + LEITURA_LETRA * n))


def _pausa_depois(c: str) -> float:
    if c in ",;:":
        return VIRGULA_S
    if c in ".!?":
        return PONTO_S
    return LETRA_S


class Locutor:
    """Diz uma fala preparada letra por letra e dispara as marcas no tempo."""

    def __init__(self):
        self.prep: Preparada | None = None
        self.pos = 0
        self.silaba = False
        self._espera = 0.0
        self._acc = 0.0
        self._prox_marca = 0
        self._pendentes: list[Marca] = []
        self._desde = 0.0
        self._terminou_ha: float | None = None

    # ------------------------------------------------------------ estado
    @property
    def falando(self) -> bool:
        return self.prep is not None and self._terminou_ha is None

    @property
    def acabou(self) -> bool:
        return self.prep is None or (self._terminou_ha is not None
                                     and self._terminou_ha >= tempo_leitura(self.prep))

    @property
    def ativo(self) -> bool:
        return not self.acabou

    def opacidade(self) -> float:
        if self.prep is None:
            return 0.0
        a = min(1.0, self._desde / FADE_S)
        if self._terminou_ha is not None:
            a *= max(0.0, min(1.0, (tempo_leitura(self.prep) - self._terminou_ha) / FADE_S))
        return a

    def visivel(self) -> list[tuple[str, bool]]:
        if self.prep is None:
            return []
        trechos: list[tuple[str, bool]] = []
        for c, pensa in zip(self.prep.letras[:self.pos], self.prep.pensa):
            if trechos and trechos[-1][1] == pensa:
                trechos[-1] = (trechos[-1][0] + c, pensa)
            else:
                trechos.append((c, pensa))
        return trechos

    # ------------------------------------------------------------ comandos
    def dizer(self, prep: Preparada) -> None:
        self.prep = prep
        self.pos = 0
        self._espera = INICIO_S
        self._acc = 0.0
        self._prox_marca = 0
        self._desde = 0.0
        self._pendentes = []
        self._terminou_ha = None if prep.letras else 0.0
        self._disparar(0)

    def completar(self) -> None:
        if not self.falando:
            return
        self.pos = len(self.prep.letras)
        self._disparar(self.pos)
        self._terminou_ha = 0.0

    def calar(self) -> None:
        self.prep = None
        self._pendentes = []

    def _disparar(self, ate: int) -> bool:
        pensar = False
        marcas = self.prep.marcas
        while self._prox_marca < len(marcas) and marcas[self._prox_marca].pos <= ate:
            m = marcas[self._prox_marca]
            self._prox_marca += 1
            self._pendentes.append(m)
            pensar |= m.tipo == "pensar"
        return pensar

    def passo(self, dt: float) -> list[Marca]:
        self.silaba = False
        if self.prep is None:
            return []
        self._desde += dt
        if self._terminou_ha is not None:
            self._terminou_ha += dt
        else:
            self._acc += dt
            p = self.prep
            while self._terminou_ha is None and self._acc >= self._espera:
                self._acc -= self._espera
                i = self.pos
                c = p.letras[i]
                if not p.pensa[i] and c.lower() in _VOGAIS:
                    self.silaba = True
                self.pos += 1
                espera = PAUSA_S if i in p.pausas else _pausa_depois(c)
                if c == "." and i + 1 < len(p.letras) and p.letras[i + 1] == ".":
                    espera = LETRA_S * 3
                if p.pensa[i] and espera == LETRA_S:
                    espera = LETRA_PENSA_S
                if self._disparar(self.pos) and espera < PAUSA_S:
                    espera = PAUSA_S
                self._espera = espera
                if self.pos >= len(p.letras):
                    self._terminou_ha = 0.0
        saida, self._pendentes = self._pendentes, []
        return saida
