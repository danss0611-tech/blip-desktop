"""As opções que a pessoa escolhe: de onde vêm (campo da `Config`), em que seção da janela
de opções aparecem, que texto têm (chave de `textos`) e que valores valem.

A janela de opções e a bandeja usam esta tabela; quem aplica o efeito (calar, ligar a rede...)
é o app. Python puro.
"""
from __future__ import annotations

from dataclasses import dataclass

from .config import AGITACOES, FREQUENCIAS, TAMANHOS, TEMAS_BALAO, Config


@dataclass(frozen=True)
class Opcao:
    campo: str
    secao: str
    texto: str                          # chave em textos/pt-BR.json
    escolhas: tuple = ()                # vazio = sim/não; senão, os valores (texto: "<texto>.<valor>")
    dica: str = ""                      # chave do texto explicativo embaixo (opcional)


SECOES = ("geral", "escritorio", "privacidade")
OPCOES: tuple[Opcao, ...] = (
    Opcao("idioma", "geral", "opcoes.idioma", ("pt-BR",)),
    Opcao("tamanho", "geral", "opcoes.tamanho", tuple(TAMANHOS)),
    Opcao("frequencia", "geral", "opcoes.fala", FREQUENCIAS),
    Opcao("agitacao", "geral", "opcoes.agitacao", AGITACOES),
    Opcao("tema_balao", "geral", "opcoes.tema_balao", TEMAS_BALAO),
    Opcao("silenciado", "geral", "opcoes.silenciar"),
    Opcao("reuniao", "escritorio", "opcoes.reuniao", dica="opcoes.reuniao_dica"),
    Opcao("atalho", "escritorio", "opcoes.atalho"),
    Opcao("economia", "escritorio", "opcoes.economia"),
    Opcao("ler_programa", "privacidade", "opcoes.ler_programa", dica="opcoes.ler_programa_dica"),
    Opcao("ler_spotify", "privacidade", "opcoes.spotify"),
    Opcao("rede_ligada", "privacidade", "opcoes.rede", dica="opcoes.rede_dica"),
    Opcao("procurar_versao", "privacidade", "opcoes.procurar_versao", dica="opcoes.procurar_versao_dica"),
)
_POR_CAMPO = {o.campo: o for o in OPCOES}


def secoes() -> list[tuple[str, list[Opcao]]]:
    return [(s, [o for o in OPCOES if o.secao == s]) for s in SECOES]


def valida(campo: str, valor) -> bool:
    o = _POR_CAMPO.get(campo)
    if o is None:
        return False
    if o.campo == "idioma":
        return isinstance(valor, str) and bool(valor)
    if o.escolhas:
        return valor in o.escolhas
    return isinstance(valor, bool)


def tema_balao(opcao: str, windows_claro: bool | None) -> str:
    """O tema que o balão usa: "claro" ou "escuro" forçam; "auto" (ou qualquer outra coisa)
    segue o Windows, e sem leitura do Windows fica o escuro."""
    if opcao in ("claro", "escuro"):
        return opcao
    return "claro" if windows_claro else "escuro"


def mudar(cfg: Config, campo: str, valor) -> bool:
    """Põe o valor na config se vale e é diferente. True = mudou (o app aplica e grava)."""
    if not valida(campo, valor) or getattr(cfg, campo) == valor:
        return False
    setattr(cfg, campo, valor)
    return True
