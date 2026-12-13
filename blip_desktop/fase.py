"""Fases (C8 da análise; ideia 8 do ideias.md, "Humor que dura"): blocos de 10–20 min com um
jeito (curioso, preguiçoso, arrumado, brincalhão, leitor) que puxam o sorteio livre do diretor
para coisas coerentes. Ele parece estar *fazendo algo* nesta meia hora, não sorteando.

- A fase só muda o **peso** do que o diretor sorteia (`vies()` vai no `Contexto`). O que pode
  sair, quando e quanto continuam com o diretor: `_pode`, cota de atos, foco/pausa e orçamento
  de movimento. Ocasião (programa, rotina, sinal) vence a fase; o sono segue só a ociosidade.
- A fase não aparece para a pessoa: sem fala, sem aviso. Só se vê no que ele faz.
- Troca por sorteio ponderado, nunca a mesma duas vezes seguidas. O peso base sobe com a hora
  (preguiçoso depois do almoço e à noite, curioso de manhã) e com o afeto (Task 2 do plano de
  continuidade: até lá, `AFETO_NEUTRO`).
- O sorteio é próprio, semeado do estado do rng compartilhado sem gastá-lo (como a
  `piscada.py`): diretor, cenas, falas e animador seguem a mesma sequência de números.

Python puro. Um sistema com `passo(...)` que devolve "mudou" quando troca de fase.
"""
from __future__ import annotations

import random
from types import MappingProxyType
from typing import Mapping

from .diretor import Evento as E

#  nome          peso base, viés nos eventos ou grupos do CATALOGO (multiplica o peso; o do
#                evento vence o do grupo). Conferir os nomes com o `diretor.CATALOGO`.
FASES: dict[str, tuple[float, Mapping]] = {
    "curioso": (3, {"olhar": 3, E.PENSAR: 2, E.LUPA: 3, E.ESPIAR_BORDA: 2, E.TRAMAR: 1.5,
                    "voo": 0.7}),
    "preguicoso": (2, {E.BOCEJO: 3, E.ESPREGUICAR: 2.5, E.SUSPIRAR: 2.5, E.EMBALAR: 2,
                       E.LIVRO: 2, E.CAFE: 1.5, "olhar": 0.6, "gesto": 0.7, "voo": 0.3,
                       "corpo": 0.6, "tela": 0.5}),
    "arrumado": (2, {E.VASSOURA: 4, "cuidado": 4, E.OLHAR_ITEM: 2, E.LUPA: 1.5,
                     "travessura": 0.5, "glitch": 0.5}),
    "brincalhao": (2, {E.BOLA: 3, E.AVIAO: 2.5, E.DANCAR: 2, E.SKATE: 2, "gesto": 2,
                       E.PISCADELA: 2, "som": 2, "travessura": 1.5}),
    "leitor": (2, {E.LIVRO: 5, E.CAFE: 2, E.PENSAR: 2.5, "olhar": 0.5, "gesto": 0.7,
                   "voo": 0.3, "corpo": 0.5, "tela": 0.5, "som": 0.5}),
}
DURACAO_S = (600.0, 1200.0)
AFETO_NEUTRO = 50           # até o vínculo (vinculo.py) existir: nem reservado nem apegado
AFETO_APEGADO = 65          # a partir daqui o brincalhão fica mais provável
_MISTURA = 0x3C6EF372       # separa a semente da dela da da piscada e da respiração
_VIES = {nome: MappingProxyType(dict(v)) for nome, (_, v) in FASES.items()}
_SEM_VIES: Mapping = MappingProxyType({})


def peso(nome: str, hora: int, afeto: int) -> float:
    """O peso de sorteio da fase `nome` nesta hora e com este afeto."""
    p = float(FASES[nome][0])
    if nome == "preguicoso" and (13 <= hora < 15 or hora >= 21 or hora < 5):
        p *= 2.0
    if nome == "curioso" and 6 <= hora < 12:
        p *= 1.5
    if nome == "brincalhao" and afeto >= AFETO_APEGADO:
        p *= 1.5
    return p


class Fase:
    def __init__(self, rng: random.Random):
        self._rng = random.Random(hash(rng.getstate()[1]) ^ _MISTURA)
        self._nome = ""
        self._fim: float | None = None          # None: ainda não começou (o 1º passo sorteia)

    @property
    def nome(self) -> str:
        """A fase de agora ("" antes do primeiro passo)."""
        return self._nome

    def vies(self) -> Mapping:
        """Para o `Contexto` do diretor: evento ou grupo -> multiplicador (só leitura)."""
        return _VIES.get(self._nome, _SEM_VIES)

    def passo(self, agora: float, hora: int, afeto: int = AFETO_NEUTRO) -> str | None:
        """Devolve "mudou" quando troca de fase (o primeiro passo também troca)."""
        if self._fim is not None and agora < self._fim:
            return None
        nomes = [n for n in FASES if n != self._nome]
        self._comecar(self._rng.choices(nomes, [peso(n, hora, afeto) for n in nomes])[0], agora)
        return "mudou"

    def forcar(self, nome: str, agora: float, duracao_s: float | None = None) -> None:
        """Começa a fase `nome` agora (conferência, admin). Sem `duracao_s`, a sorteada."""
        if nome not in FASES:
            raise ValueError(nome)
        self._comecar(nome, agora, duracao_s)

    def _comecar(self, nome: str, agora: float, duracao_s: float | None = None) -> None:
        self._nome = nome
        dur = self._rng.uniform(*DURACAO_S) if duracao_s is None else duracao_s
        self._fim = agora + dur
