"""Progressão por convivência (Task 4 do plano de continuidade): os itens do inventário chegam
aos poucos, contados por **dias de uso** (o contador `dias` da `Memoria`), não de calendário.

- Dia 1: bola, livro e avião. Depois: balão (2), skate (4), pipa (6), tinta (8) e o correio
  todo de uma vez (10: papel, carta, caixa, rabisco, presente; só faz sentido junto).
- Um grupo liberado fica **pendente** até a caixa dele ser aberta (o `Comportamento` larga a
  caixa na pausa; sem pressa e sem lembrete). Um grupo por vez, na ordem.
- **Quem já usava** (a memória já tinha `ultimo_dia` antes desta abertura) ganha tudo: nunca
  tirar o que a pessoa já tinha. Marca `progressao_migrada`.
- Sem calendário (dia ≤ 0: testes, relógio quebrado) e antes de decidir, tudo liberado.
- O inventário mostra só os liberados, sem cadeado nem "faltam X dias".

Python puro, sem relógio: o dia chega de fora. `abrir(dia)` vai **antes** do
`Memoria.abrir_dia` do mesmo dia (senão quem instala agora parece quem já usava).
"""
from __future__ import annotations

from .memoria import Memoria

ORDEM: tuple[tuple[int, tuple[str, ...]], ...] = (
    (1, ("bola", "livro", "aviao")),
    (2, ("balao",)),
    (4, ("skate",)),
    (6, ("pipa",)),
    (8, ("tinta",)),
    (10, ("papel", "carta", "caixa", "rabisco", "embrulho")),
)
TODOS = frozenset(n for _, grupo in ORDEM for n in grupo)
ULTIMO = ORDEM[-1][0]


class Progressao:
    def __init__(self, memoria: Memoria):
        self.memoria = memoria

    @property
    def decidida(self) -> bool:
        return self.memoria.possui("progressao_migrada")

    def abrir(self, dia: int) -> None:
        """A primeira abertura com calendário decide: quem já usava ganha tudo."""
        m = self.memoria
        if dia <= 0 or self.decidida:
            return
        # já abriu antes (outro dia, ou mais de um dia de uso: quem atualiza no meio do dia)
        ja_usava = m.possui("ultimo_dia") and (m.valor("ultimo_dia") != dia or m.valor("dias") > 1)
        m.definir("progressao_dia", ULTIMO if ja_usava else ORDEM[0][0])
        m.definir("progressao_migrada", 1)

    def _chegou(self) -> int:
        return self.memoria.valor("progressao_dia")

    def liberados(self) -> set[str]:
        if not self.decidida:
            return set(TODOS)
        ate = self._chegou()
        return {n for d, grupo in ORDEM if d <= ate for n in grupo}

    def pendente(self) -> tuple[str, ...] | None:
        """O próximo grupo que já pode chegar (pelos dias de uso) e ainda não chegou."""
        if not self.decidida:
            return None
        dias, ate = self.memoria.valor("dias"), self._chegou()
        for d, grupo in ORDEM:
            if ate < d <= dias:
                return grupo
        return None

    def entregar(self, grupo: tuple[str, ...]) -> None:
        """A caixa do grupo foi aberta: os itens entram no inventário."""
        for d, g in ORDEM:
            if g == tuple(grupo) and d > self._chegou():
                self.memoria.definir("progressao_dia", d)
                return
