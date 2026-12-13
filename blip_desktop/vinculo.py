"""Vínculo (Task 2 do plano de continuidade; ideia 8 do ideias.md, "Humor que dura"): um afeto
de 0 a 100 que cresce devagar com os dias de convivência e o carinho, e fica salvo na `Memoria`
(que vai para o `config.json`).

Princípios (do plano): recompensa sem cobrança, mudança lenta, ignorar não é castigo.
- **Ganhos** com teto de +4 por dia (não dá para "farmar"): dia novo de uso +2, carinho +1
  (no máximo 2 por dia), pausa feita junto +1 (uma por dia), item entregue e usado +1 (um por dia).
- **Nenhuma perda por ação.** Só um decaimento lento por ausência: -1 a cada 3 dias sem uso,
  com piso de 20. Ele não esquece a pessoa.
- **Faixas**: `reservado` (0–29, mais independente), `conhecido` (30–64, o de sempre) e
  `apegado` (65–100). O número nunca aparece para a pessoa.
- **Migração**: quem já usava começa com `dias` × 2 (até 70); quem nunca usou, com 20.

Python puro, sem relógio: o dia (ordinal de data) sempre chega de fora.
"""
from __future__ import annotations

from .memoria import Memoria

AFETO_INICIAL = 20
PISO = 20                     # o decaimento por ausência não desce daqui
MIGRACAO_POR_DIA = 2
MIGRACAO_TETO = 70
TETO_DIA = 4                  # o máximo que ganha num dia, somando tudo
DIAS_POR_PERDA = 3            # -1 a cada tantos dias sem uso
GANHO_DIA = 2

#  motivo: (ganho, chave do quanto já ganhou por ele hoje, máximo de vezes por dia)
GANHOS: dict[str, tuple[int, str, int]] = {
    "carinho": (1, "afeto_carinho", 2),
    "pausa": (1, "afeto_pausa", 1),
    "item": (1, "afeto_item", 1),
}
_POR_DIA = ("afeto_hoje",) + tuple(chave for _, chave, _ in GANHOS.values())

FAIXAS = (("reservado", 0), ("conhecido", 30), ("apegado", 65))
RAIO_ATENTO_FAIXA = {"reservado": 0.7, "conhecido": 1.0, "apegado": 1.25}
PISCADA_FAIXA = {"reservado": 1.0, "conhecido": 1.0, "apegado": 1.6}
CARA_REENCONTRO = {"reservado": "atento", "conhecido": "piscadela", "apegado": "feliz"}


def faixa_de(afeto: int) -> str:
    nome = FAIXAS[0][0]
    for n, desde in FAIXAS:
        if afeto >= desde:
            nome = n
    return nome


class Vinculo:
    def __init__(self, memoria: Memoria):
        self.memoria = memoria

    @property
    def afeto(self) -> int:
        m = self.memoria
        if not m.possui("afeto"):          # migração: quem já usava não é estranho
            return max(AFETO_INICIAL, min(m.valor("dias") * MIGRACAO_POR_DIA, MIGRACAO_TETO))
        return max(0, min(100, m.valor("afeto")))

    def _fixar(self) -> None:
        """Grava o afeto migrado na primeira vez que algo acontece (os `dias` seguem contando)."""
        if not self.memoria.possui("afeto"):
            self.memoria.definir("afeto", self.afeto)

    @property
    def faixa(self) -> str:
        return faixa_de(self.afeto)

    def _virar_dia(self, dia: int) -> None:
        """Zera o que conta por dia quando o dia muda."""
        m = self.memoria
        if m.valor("afeto_dia") != dia:
            m.definir("afeto_dia", dia)
            for chave in _POR_DIA:
                m.definir(chave, 0)

    def _somar(self, n: int, dia: int) -> int:
        """Soma até o teto do dia; devolve o quanto entrou."""
        self._virar_dia(dia)
        m = self.memoria
        n = min(n, TETO_DIA - m.valor("afeto_hoje"), 100 - self.afeto)
        if n <= 0:
            return 0
        m.definir("afeto", self.afeto + n)
        m.definir("afeto_hoje", m.valor("afeto_hoje") + n)
        return n

    def abrir_dia(self, dia: int) -> None:
        """Um dia de uso (idempotente no mesmo dia): o decaimento pelos dias fora e o ganho do dia."""
        m = self.memoria
        self._fixar()
        ultimo = m.valor("dia_ultimo_uso") if m.possui("dia_ultimo_uso") else None
        if ultimo == dia:
            return
        if ultimo is not None and dia > ultimo:
            perda = (dia - ultimo - 1) // DIAS_POR_PERDA
            if perda and self.afeto > PISO:
                m.definir("afeto", max(PISO, self.afeto - perda))
        m.definir("dia_ultimo_uso", dia)
        self._somar(GANHO_DIA, dia)

    def ganhar(self, motivo: str, dia: int) -> bool:
        """Um carinho, uma pausa junto, um item usado. True se contou."""
        if motivo not in GANHOS:
            return False
        ganho, chave, vezes = GANHOS[motivo]
        self._fixar()
        self._virar_dia(dia)
        m = self.memoria
        if m.valor(chave) >= vezes:
            return False
        if not self._somar(ganho, dia):
            return False
        m.definir(chave, m.valor(chave) + 1)
        return True

    # efeitos: só números que já existem, pela faixa
    @property
    def raio_atento(self) -> float:
        """Multiplica o raio em que ele presta atenção ao cursor."""
        return RAIO_ATENTO_FAIXA[self.faixa]

    @property
    def cara_reencontro(self) -> str:
        """A cara quando a pessoa volta (de uma pausa longa ou de dias fora)."""
        return CARA_REENCONTRO[self.faixa]

    @property
    def piscada_lenta(self) -> float:
        """Multiplica a chance da piscada lenta (a de quem está à vontade)."""
        return PISCADA_FAIXA[self.faixa]
