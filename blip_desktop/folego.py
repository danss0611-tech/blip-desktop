"""Fôlego: quanto o Blip fala por conta própria, para não sujar a tela de balão.

Fala que a pessoa provocou (clique, arrasto, inventário, carta, atualização, chapéu novo)
sai sempre. Fala que ele puxa sozinho (pensamento, sonho, comentário no meio de uma cena,
programa na frente, rotina do dia, vizinho da rede...) só sai se a última fala, de qualquer
tipo, foi há pelo menos `FOLGA_S` da frequência escolhida nas opções. Se não sai, a cena
segue sem balão (as cenas já sabem lidar com `dizer` devolvendo False).

Python puro: um sistema com `pode(gatilho, t)` e `falou(t)`.
"""
from __future__ import annotations

FOLGA_S = {"pouco": 600.0, "normal": 240.0, "muito": 75.0}

# gatilhos que ele diz sem ninguém pedir (ver a tabela em falas_desktop.md)
SOZINHO = frozenset({
    "papo_sozinho", "pensamento", "sonho", "noite", "spotify", "dormir", "voltou", "voo",
    "bola", "bola_chao", "cafe", "livro", "livro_cochilo", "vassoura", "lupa", "aviao_longe", "aviao_perto",
    "janela_sentou", "cursor_pegou", "cursor_escapou", "guarda_item", "chapeu_de_volta",
    "chapeu_troca", "pipa_puxao_blip", "pipa_recolhe", "volume_max", "troca_rapida",
    "caps_lock", "copiou_muito", "reuniao_fim", "atualizando",
    "reencontro", "voltou_almoco", "item_chegou", "apego",
})
PREFIXOS = ("app_", "rotina_", "rede_", "memoria_", "pista_", "chapeu_data_")


def sozinho(gatilho: str) -> bool:
    """A fala é dele, sem a pessoa ter feito nada agora."""
    return gatilho in SOZINHO or gatilho.startswith(PREFIXOS)


class Folego:
    def __init__(self, frequencia: str = "normal"):
        self.frequencia = frequencia
        self._ultima = float("-inf")

    @property
    def folga(self) -> float:
        return FOLGA_S.get(self.frequencia, FOLGA_S["normal"])

    def descansado(self, t: float) -> bool:
        return t - self._ultima >= self.folga

    def pode(self, gatilho: str, t: float) -> bool:
        return not sozinho(gatilho) or self.descansado(t)

    def falou(self, t: float) -> None:
        self._ultima = t
