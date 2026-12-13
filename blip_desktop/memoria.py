"""Memória do Blip: contadores que sobrevivem entre execuções.

Sem Qt e sem relógio: o dia (ordinal de data) sempre chega de fora."""
from __future__ import annotations

CONTADORES = ("arremessos", "cutucadas", "carinhos", "manobras", "dias", "cartas",
              "sono_seguido_s", "dias_sono_longo")
DIAS_MARCADOS = ("ultimo_dia", "ultimo_dia_sono_longo", "dia_sorteio_coroa", "dia_cena_data",
                 "afeto_dia", "dia_ultimo_uso")
VINCULO = ("afeto", "afeto_hoje", "afeto_carinho", "afeto_item", "afeto_pausa")   # vinculo.py
PROGRESSAO = ("progressao_dia", "progressao_migrada")                              # progressao.py
MARCOS: dict[str, tuple[int, ...]] = {
    "arremessos": (10, 50, 100, 500),
    "dias": (7, 30, 100, 365),
    "cutucadas": (50, 200, 1000),
    "carinhos": (10, 50, 200),
}
SONO_LONGO_S = 1800


def _inteiro_valido(v) -> bool:
    return isinstance(v, int) and not isinstance(v, bool) and v >= 0


class Memoria:
    def __init__(self, dados: dict | None = None):
        permitidas = set(CONTADORES) | set(DIAS_MARCADOS) | set(VINCULO) | set(PROGRESSAO) | {f"marco:{c}" for c in MARCOS}
        self._d: dict[str, int] = {}
        if isinstance(dados, dict):
            for k, v in dados.items():
                if k in permitidas and _inteiro_valido(v):
                    self._d[k] = v
        self.mudou = False

    def valor(self, nome: str) -> int:
        return self._d.get(nome, 0)

    def possui(self, nome: str) -> bool:
        return nome in self._d

    def definir(self, nome: str, v: int) -> None:
        """Põe um valor numa chave conhecida (inteiro >= 0); o resto é ignorado."""
        if nome in VINCULO or nome in PROGRESSAO or nome in DIAS_MARCADOS:
            if _inteiro_valido(v):
                self._por(nome, v)

    def _por(self, nome: str, v: int) -> None:
        if self._d.get(nome) != v:
            self._d[nome] = v
            self.mudou = True

    def contar(self, nome: str, n: int = 1) -> None:
        self._por(nome, self.valor(nome) + n)

    def abrir_dia(self, dia: int) -> None:
        """Conta um dia novo de convivência (idempotente no mesmo dia)."""
        if dia != self._d.get("ultimo_dia"):
            self.contar("dias")
            self._por("ultimo_dia", dia)

    def dormiu(self, segundos: float, dia: int) -> None:
        """Registra um sono seguido; sono longo conta uma vez por dia."""
        self._por("sono_seguido_s", max(self.valor("sono_seguido_s"), int(segundos)))
        if segundos >= SONO_LONGO_S and dia != self._d.get("ultimo_dia_sono_longo"):
            self.contar("dias_sono_longo")
            self._por("ultimo_dia_sono_longo", dia)

    def primeira_vez_hoje(self, chave: str, dia: int) -> bool:
        """True (e marca) se a chave ainda não estava marcada com este dia."""
        if chave not in DIAS_MARCADOS or self._d.get(chave) == dia:
            return False
        self._por(chave, dia)
        return True

    def marco_pendente(self) -> tuple[str, int] | None:
        """Maior marco alcançado e ainda não comentado, do primeiro contador que tiver um."""
        for nome, marcos in MARCOS.items():
            visto = self.valor(f"marco:{nome}")
            novos = [m for m in marcos if visto < m <= self.valor(nome)]
            if novos:
                return nome, max(novos)
        return None

    def marco_comentado(self, nome: str, marco: int) -> None:
        if nome in MARCOS:
            self._por(f"marco:{nome}", max(marco, self.valor(f"marco:{nome}")))

    def para_salvar(self) -> dict[str, int]:
        return dict(self._d)
