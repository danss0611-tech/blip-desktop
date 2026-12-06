"""Arara de acessórios: a lista vertical que sai do cabide do inventário (Python puro).

No carrossel do inventário os acessórios (chapéus hoje; fones e fantasias depois) não
aparecem um a um: aparece o cabide. Clicar nele abre a arara, uma coluna no mesmo vidro do
balão, agrupada por categoria. Aqui fica o que não é desenho: as categorias, o
agrupamento e a física (abrir com mola que estica e assenta, itens em cascata, rolagem).

Para um tipo novo de acessório: uma entrada em CATEGORIAS, e os nomes do inventário com
o prefixo "<categoria>:" (como "chapeu:touca").
"""
from __future__ import annotations

from dataclasses import dataclass

from .mola import Mola, mola_parada, mola_passo
from .textos import t

CABIDE = "acessorios"                 # a entrada do cabide no carrossel do inventário
CATEGORIAS: tuple[tuple[str, str], ...] = (    # (categoria, chave do título na tabela de textos)
    ("chapeu", "arara.chapeu"),
    ("fone", "arara.fone"),
    ("fantasia", "arara.fantasia"),
)
_ROTULO = dict(CATEGORIAS)

ABRE_MOLA = (3.4, 0.5)                # (freq_hz, amort): estica, passa do ponto e assenta
FECHA_MOLA = (5.5, 1.0)               # recolhe sem quicar
ITEM_MOLA = (4.6, 0.55)
ITEM_ATRASO_S = 0.05                  # cada item entra esse tanto depois do anterior
ROLA_MOLA = (6.0, 0.9)


@dataclass(frozen=True)
class Linha:
    tipo: str                         # "titulo" | "item"
    nome: str                         # id da categoria (título) ou nome do inventário (item)
    rotulo: str


def categoria_de(nome: str) -> str | None:
    """A categoria de um nome do inventário ("chapeu:touca" -> "chapeu"), ou None se não
    for acessório."""
    if not isinstance(nome, str) or ":" not in nome:
        return None
    cat = nome.split(":", 1)[0]
    return cat if cat in _ROTULO else None


def agrupar(itens) -> list[Linha]:
    """(nome, rótulo) -> linhas da arara: um título por categoria (na ordem de CATEGORIAS),
    seguido dos itens dela na ordem em que vieram. O que não é acessório fica de fora."""
    linhas: list[Linha] = []
    for cat, chave in CATEGORIAS:
        dela = [(n, r) for n, r in itens if categoria_de(n) == cat]
        if dela:
            linhas.append(Linha("titulo", cat, t(chave)))
            linhas += [Linha("item", n, r) for n, r in dela]
    return linhas


def rolagem_max(conteudo: float, visivel: float) -> float:
    return max(0.0, conteudo - visivel)


class Arara:
    def __init__(self) -> None:
        self.aberta = False
        self._abre = Mola(0.0)
        self._itens: list[Mola] = []
        self._t = 0.0
        self._rola = Mola(0.0)
        self.rolagem_alvo = 0.0

    # ------------------------------------------------------------ comandos
    def abrir(self, n: int) -> None:
        if not self.aberta and self._abre.x <= 0.01:
            self._t = 0.0
            self._itens = [Mola(0.0) for _ in range(max(0, n))]
        elif len(self._itens) != n:
            self._itens = (self._itens + [Mola(0.0) for _ in range(n)])[:max(0, n)]
        self.aberta = True

    def fechar(self) -> None:
        self.aberta = False

    def alternar(self, n: int) -> None:
        if self.aberta:
            self.fechar()
        else:
            self.abrir(n)

    def sumir(self) -> None:
        """Fecha na hora (sem animação)."""
        self.aberta = False
        self._abre = Mola(0.0)
        self._rola = Mola(0.0)
        self.rolagem_alvo = 0.0

    def rolar(self, sentido: int, passo_px: float, maximo: float) -> None:
        self.rolagem_alvo = max(0.0, min(maximo, self.rolagem_alvo + sentido * passo_px))

    def limitar_rolagem(self, maximo: float) -> None:
        self.rolagem_alvo = max(0.0, min(maximo, self.rolagem_alvo))

    # ------------------------------------------------------------ estado
    @property
    def abertura(self) -> float:
        """0 fechada, 1 aberta; passa um pouco de 1 enquanto assenta."""
        return max(0.0, self._abre.x)

    @property
    def visivel(self) -> bool:
        return self.aberta or self._abre.x > 0.005

    @property
    def rolagem(self) -> float:
        return self._rola.x

    def item(self, i: int) -> float:
        """Quanto o item i já entrou (0..~1, com um quique)."""
        if not self.aberta:
            return min(1.0, max(0.0, self._abre.x))
        if 0 <= i < len(self._itens):
            return max(0.0, self._itens[i].x)
        return 1.0

    @property
    def animando(self) -> bool:
        alvo = 1.0 if self.aberta else 0.0
        if not mola_parada(self._abre, alvo) or not mola_parada(self._rola, self.rolagem_alvo):
            return True
        return self.aberta and any(not mola_parada(m, 1.0) for m in self._itens)

    def passo(self, dt: float) -> None:
        self._t += dt
        if self.aberta:
            mola_passo(self._abre, 1.0, dt, *ABRE_MOLA)
            for i, m in enumerate(self._itens):
                if self._t >= 0.06 + i * ITEM_ATRASO_S:
                    mola_passo(m, 1.0, dt, *ITEM_MOLA)
                    if mola_parada(m, 1.0):
                        m.x, m.v = 1.0, 0.0
            if mola_parada(self._abre, 1.0):
                self._abre.x, self._abre.v = 1.0, 0.0
        else:
            mola_passo(self._abre, 0.0, dt, *FECHA_MOLA)
            if self._abre.x <= 0.005:
                self._abre = Mola(0.0)
        mola_passo(self._rola, self.rolagem_alvo, dt, *ROLA_MOLA)
        if mola_parada(self._rola, self.rolagem_alvo):
            self._rola.x, self._rola.v = self.rolagem_alvo, 0.0
