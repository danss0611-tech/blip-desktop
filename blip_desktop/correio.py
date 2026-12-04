"""Correio entre Blips: o que cabe numa carta e como cada coisa vira texto (JSON) e volta.

Python puro. Uma carta leva uma lista de objetos, cada um um dicionário com "tipo" (o nome
do adereço) e os dados dele. Para pôr um objeto novo na carta, basta registrar o tipo em
OBJETOS: como tirar os dados do adereço (`salvar`), como conferir o que chegou pela rede
(`conferir`, que descarta o que vier estranho) e como montar o adereço de novo (`criar`).
O que chega de outro PC passa sempre por `conferir` antes de virar qualquer coisa.

Chaves que começam com "_" (ex.: "_menu", veio do inventário daqui) são só locais: não
viajam.
"""
from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Callable

VERSAO = 1
MAX_OBJETOS = 6                 # numa carta
MAX_TEXTO = 400                 # letras num papel
MAX_NOME = 24
N_CORES_TINTA = 5
_MARCAS = re.compile(r"[\[\]|~{}<>\x00-\x1f\x7f]")


def limpar_nome(texto, maximo: int = MAX_NOME) -> str:
    """Nome que veio de fora (ou digitado) seguro para o balão: sem as marcações das falas
    nem caracteres de controle, espaços juntados, cortado no tamanho."""
    if not isinstance(texto, str):
        return ""
    t = " ".join(_MARCAS.sub(" ", texto).split())
    return t[:maximo].strip()


def limpar_texto(texto, maximo: int = MAX_TEXTO) -> str:
    """Texto de um papel: guarda as quebras de linha, tira os outros controles."""
    if not isinstance(texto, str):
        return ""
    t = texto.replace("\r\n", "\n").replace("\r", "\n")
    t = "".join(c for c in t if c == "\n" or (c >= " " and c != "\x7f"))
    return t[:maximo]


@dataclass(frozen=True)
class TipoObjeto:
    salvar: Callable[[object], dict]                 # adereço -> dados (sem "tipo")
    conferir: Callable[[dict], dict | None]          # dados de fora -> dados bons, ou None
    criar: Callable[[dict, float, float, float, float, tuple], object]   # dados, x, y, u, k, área


def _papel_salvar(o) -> dict:
    return {"texto": limpar_texto(getattr(o, "texto", ""))}


def _papel_conferir(d: dict) -> dict | None:
    return {"texto": limpar_texto(d.get("texto", ""))}


def _papel_criar(d: dict, x, y, u, k, area):
    from .aderecos import Papel
    p = Papel(x, y, u, k)
    p.texto = d.get("texto", "")
    p.de = d.get("_de", "")
    return p


def _tinta_salvar(o) -> dict:
    return {"cor": int(getattr(o, "cor", 0)) % N_CORES_TINTA}


def _tinta_conferir(d: dict) -> dict | None:
    c = d.get("cor", 0)
    if not isinstance(c, int) or isinstance(c, bool):
        return None
    return {"cor": c % N_CORES_TINTA}


def _tinta_criar(d: dict, x, y, u, k, area):
    from .aderecos import BombaTinta
    return BombaTinta(x, y, u, k, cor=d.get("cor", 0))


# o que cabe numa carta (por enquanto); para pôr mais, registre aqui
OBJETOS: dict[str, TipoObjeto] = {
    "papel": TipoObjeto(_papel_salvar, _papel_conferir, _papel_criar),
    "tinta": TipoObjeto(_tinta_salvar, _tinta_conferir, _tinta_criar),
}


def cabe(nome: str) -> bool:
    return nome in OBJETOS


def do_objeto(obj) -> dict | None:
    """O adereço como item de carta ({"tipo": ..., dados}); None se não cabe numa carta."""
    t = OBJETOS.get(getattr(obj, "nome", ""))
    if t is None:
        return None
    return {"tipo": obj.nome, **t.salvar(obj)}


def criar(item: dict, x: float, y: float, u: float, k: float, area):
    """O adereço de volta, a partir de um item de carta (já conferido)."""
    t = OBJETOS.get(item.get("tipo", ""))
    return None if t is None else t.criar(item, x, y, u, k, area)


def conferir_item(d) -> dict | None:
    """Um item vindo de fora: tipo conhecido e dados bons, ou None (tipo novo de uma versão
    mais nova do Blip é só ignorado)."""
    if not isinstance(d, dict):
        return None
    t = OBJETOS.get(d.get("tipo"))
    if t is None:
        return None
    dados = t.conferir(d)
    return None if dados is None else {"tipo": d["tipo"], **dados}


def para_envio(objetos: list[dict]) -> dict:
    """O corpo da carta que vai pela rede (sem as chaves locais)."""
    limpos = [{k: v for k, v in o.items() if not k.startswith("_")} for o in objetos[:MAX_OBJETOS]]
    return {"v": VERSAO, "objetos": limpos}


def conferir_carta(d) -> list[dict] | None:
    """O corpo de uma carta que chegou: a lista de itens bons (pode ser vazia, carta vazia
    também se manda), ou None se nem é uma carta."""
    if not isinstance(d, dict) or not isinstance(d.get("objetos"), list):
        return None
    itens = (conferir_item(o) for o in d["objetos"][:MAX_OBJETOS])
    return [i for i in itens if i is not None]
