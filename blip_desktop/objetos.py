"""Os objetos soltos na tela: o registro, o arrasto do mouse, o que ficou esquecido no chão
e o que do inventário está fora dele.

Python puro (sem Qt). O `Comportamento` guarda um `Objetos` e anda pelo registro dele no
passo dos adereços (física, falas, correio, susto e sumiço ficam lá). O que vem de fora
(área, lado, linha da pipa, posição dele, ocioso) chega por parâmetro.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Callable

from . import chapeus as _chapeus
from . import correio
from .aderecos import BombaTinta, CaixaPapelao, Carta, Chapeu


@dataclass
class Solto:
    obj: object                              # um _Pegavel (aderecos)
    alfa: float = 1.0
    sumindo: bool = False
    do_menu: bool = False                    # veio do inventário: o dono pega, arrasta e guarda
    passou: bool = False                     # skate cruzando o Blip: já levou o susto desta passagem
    parado_s: float = 0.0                    # há quanto tempo está esquecido no chão
    ja_andou: bool = False                   # skate: já deu a volta antes de ser guardado
    fica: bool = False                       # não é do inventário, mas o dono arrasta (a pista)
    sem_carta_ate: float = 0.0               # acabou de sair de uma carta: não volta para dentro já
    do_chapeu: bool = False                  # o chapéu que estava na cabeça dele: vai buscar logo


def nome_menu(obj) -> str:
    """Nome do objeto no inventário (o chapéu é "chapeu:<id>")."""
    return _chapeus.menu_de(obj.modelo) if isinstance(obj, Chapeu) else obj.nome


@dataclass
class Arrasto:
    ident: int
    x0: float
    y0: float
    arrastando: bool


class Objetos:
    def __init__(self) -> None:
        self.soltos: dict[int, Solto] = {}
        self.ultimo_id = 0
        self.arrasto: Arrasto | None = None          # o solto na mão do mouse (ou só apertado)
        self.reservados: set[str] = set()            # itens do menu fora da tela, mas em uso (skate nos pés)

    # ------------------------------------------------------------ registro
    def soltar(self, obj) -> int:
        self.ultimo_id += 1
        self.soltos[self.ultimo_id] = Solto(obj)
        return self.ultimo_id

    def solto(self, ident: int):
        s = self.soltos.get(ident)
        return None if s is None else s.obj

    def recolher(self, ident: int) -> None:
        self.soltos.pop(ident, None)

    def sumir(self, ident: int) -> None:
        s = self.soltos.get(ident)
        if s is not None:
            s.sumindo = True

    def tirar(self, ident: int) -> Solto | None:
        """Tira o solto do registro; se era o do arrasto, o arrasto acaba junto."""
        s = self.soltos.pop(ident, None)
        self.soltar_arrasto(ident)
        return s

    def soltar_arrasto(self, ident: int) -> None:
        """O arrasto acaba se era deste solto."""
        if self.arrasto is not None and self.arrasto.ident == ident:
            self.arrasto = None

    # ------------------------------------------------------------ inventário
    def nomes_fora(self) -> set[str]:
        """Objetos do inventário fora dele: na tela, reservados (em uso fora da tela) e dentro
        de uma carta ou caixa na tela. O chapéu na cabeça dele o `Comportamento` junta."""
        fora = {nome_menu(s.obj) for s in self.soltos.values() if s.do_menu and not s.sumindo}
        fora |= self.reservados
        for s in self.soltos.values():
            if isinstance(s.obj, (Carta, CaixaPapelao)) and not s.sumindo:
                fora |= correio.menus_dentro(s.obj.conteudo)
        return fora

    # ------------------------------------------------------------ esquecidos
    @staticmethod
    def esquecido(ident: int, s: Solto, chao: float, preso: Callable[[int], bool]) -> bool:
        """Conta para o recolhimento: do inventário, parado no chão (abaixo de `chao`), sem
        ninguém usando (`preso`: linha da pipa, pipa dele) e sem nada que a pessoa fez
        (guardar recria o item vazio)."""
        o = s.obj
        return (s.do_menu and not s.sumindo and not o.pego and o.em_repouso and not o.guarda_algo
                and not isinstance(o, BombaTinta) and not preso(ident) and o.y >= chao)

    def contar_esquecidos(self, dt: float, chao: float, preso: Callable[[int], bool]) -> None:
        for ident, s in self.soltos.items():
            s.parado_s = s.parado_s + dt if self.esquecido(ident, s, chao, preso) else 0.0

    def item_esquecido(self, minimo_s: float, x: float, perto: float, ausente: bool) -> int | None:
        """O item há mais tempo esquecido, se já passou de `minimo_s`. O que está a até `perto`
        de `x` só conta com a pessoa `ausente`."""
        cands = [(s.parado_s, i) for i, s in self.soltos.items()
                 if s.parado_s >= minimo_s and (ausente or abs(s.obj.x - x) > perto)]
        return max(cands)[1] if cands else None

    def ainda_esquecido(self, ident: int) -> bool:
        s = self.soltos.get(ident)
        return s is not None and s.parado_s > 0.0

    def zerar_esquecido(self, ident: int) -> None:
        s = self.soltos.get(ident)
        if s is not None:
            s.parado_s = 0.0
