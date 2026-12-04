"""Correio entre Blips: o que cabe numa carta ou numa caixa e como cada coisa vira texto
(JSON) e volta.

Python puro. Um envio é de um TIPO ("carta", "caixa" ou "aviao", o aviãozinho de papel) e
leva uma lista de objetos, cada um um dicionário com "tipo" (o nome do adereço) e os dados
dele. A carta só leva papel e rabisco; a caixa leva qualquer objeto do inventário (até uma carta, com os
papéis dela), menos outra caixa; o avião leva o papel em que foi dobrado. Para pôr um objeto
novo na caixa, basta registrar o tipo em OBJETOS: como tirar os dados do adereço (`salvar`), como conferir o que chegou pela rede
(`conferir`, que descarta o que vier estranho) e como montar o adereço de novo (`criar`).
O que chega de outro PC passa sempre por `conferir` antes de virar qualquer coisa.

Chaves que começam com "_" (ex.: "_menu", veio do inventário daqui) são só locais: não
viajam.
"""
from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Callable

from . import rabisco

VERSAO = 1
MAX_OBJETOS = 6                 # numa carta ou caixa
ENVIOS = ("carta", "caixa", "aviao")
MAX_TEXTO = 400                 # letras num papel
MAX_NOME = 24
N_CORES_TINTA = 5
N_ESTAMPAS = 4                  # papel de presente: listras, bolinhas, estrelas, xadrez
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


def _rabisco_salvar(o) -> dict:
    return {"pontos": rabisco.conferir(getattr(o, "pontos", ""))}


def _rabisco_conferir(d: dict) -> dict | None:
    return {"pontos": rabisco.conferir(d.get("pontos"))}


def _rabisco_criar(d: dict, x, y, u, k, area):
    from .aderecos import Rabisco
    r = Rabisco(x, y, u, k)
    r.pontos = rabisco.conferir(d.get("pontos"))
    r.de = d.get("_de", "")
    return r


def _carta_salvar(o) -> dict:
    return {"objetos": [dict(i) for i in getattr(o, "conteudo", []) if i.get("tipo") in NA_CARTA]}


def _carta_conferir(d: dict) -> dict | None:
    objs = d.get("objetos", [])
    if not isinstance(objs, list):
        return None
    itens = (conferir_item(i) for i in objs[:MAX_OBJETOS] if isinstance(i, dict) and i.get("tipo") in NA_CARTA)
    return {"objetos": [i for i in itens if i is not None]}


def _carta_criar(d: dict, x, y, u, k, area):
    from .aderecos import Carta
    c = Carta(x, y, u, k)
    c.conteudo = [dict(i) for i in d.get("objetos", [])]
    c.de = d.get("_de", "")
    return c


def _sem_dados(nome: str) -> TipoObjeto:
    """Objeto que viaja só pelo nome (bola, livro...): nasce de novo pela fábrica do inventário."""
    def criar(_d, x, y, u, k, area):
        from .aderecos import FABRICAS
        return FABRICAS[nome][1](x, y, u, k, area)
    return TipoObjeto(lambda _o: {}, lambda _d: {}, criar)


# o que cabe numa caixa; para pôr mais, registre aqui
OBJETOS: dict[str, TipoObjeto] = {
    "papel": TipoObjeto(_papel_salvar, _papel_conferir, _papel_criar),
    "rabisco": TipoObjeto(_rabisco_salvar, _rabisco_conferir, _rabisco_criar),
    "tinta": TipoObjeto(_tinta_salvar, _tinta_conferir, _tinta_criar),
    "carta": TipoObjeto(_carta_salvar, _carta_conferir, _carta_criar),
    **{n: _sem_dados(n) for n in ("bola", "livro", "aviao", "balao", "skate", "pipa")},
}
NA_CARTA = frozenset({"papel", "rabisco"})     # a carta só leva papel e rabisco


def cabe(nome: str) -> bool:
    """Viaja pelo correio (cabe numa caixa)."""
    return nome in OBJETOS


def cabe_em(recipiente: str, nome: str) -> bool:
    """O objeto `nome` entra no recipiente ("carta" ou "caixa")?"""
    if recipiente == "carta":
        return nome in NA_CARTA
    return recipiente == "caixa" and nome in OBJETOS


def menus_dentro(itens: list[dict]) -> set[str]:
    """Os objetos do inventário daqui ("_menu") dentro destes itens, inclusive numa carta
    dentro de uma caixa."""
    nomes = set()
    for i in itens:
        if i.get("_menu"):
            nomes.add(i.get("tipo", ""))
        if isinstance(i.get("objetos"), list):
            nomes |= menus_dentro(i["objetos"])
    return nomes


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


def _limpo(o: dict) -> dict:
    return {k: ([_limpo(i) for i in v] if k == "objetos" and isinstance(v, list) else v)
            for k, v in o.items() if not k.startswith("_")}


def para_envio(objetos: list[dict], tipo: str = "carta", presente: int | None = None) -> dict:
    """O corpo do envio que vai pela rede (sem as chaves locais). Caixa embrulhada leva
    "presente" (a estampa); Blip antigo ignora a chave e recebe uma caixa comum."""
    corpo = {"v": VERSAO, "tipo": tipo if tipo in ENVIOS else "carta",
             "objetos": [_limpo(o) for o in objetos[:MAX_OBJETOS]]}
    if corpo["tipo"] == "caixa" and presente is not None:
        corpo["presente"] = {"estampa": int(presente) % N_ESTAMPAS}
    return corpo


def conferir_presente(d) -> int | None:
    """A estampa do papel de presente de uma caixa que chegou; None se não veio embrulhada
    (ou veio estranho)."""
    if not isinstance(d, dict) or d.get("tipo") != "caixa":
        return None
    p = d.get("presente")
    e = p.get("estampa") if isinstance(p, dict) else None
    if not isinstance(e, int) or isinstance(e, bool):
        return None
    return e % N_ESTAMPAS


def conferir_tipo(d) -> str:
    """O tipo de um envio que chegou ("carta" se não disser: versão antiga do Blip)."""
    t = d.get("tipo") if isinstance(d, dict) else None
    return t if t in ENVIOS else "carta"


def conferir_carta(d) -> list[dict] | None:
    """O corpo de uma carta que chegou: a lista de itens bons (pode ser vazia, carta vazia
    também se manda), ou None se nem é uma carta."""
    if not isinstance(d, dict) or not isinstance(d.get("objetos"), list):
        return None
    itens = (conferir_item(o) for o in d["objetos"][:MAX_OBJETOS])
    return [i for i in itens if i is not None]
