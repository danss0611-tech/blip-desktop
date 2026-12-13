"""Configuração salva em %APPDATA%/BlipDesktop/config.json.

Cada campo é conferido sozinho: o que faltar ou vier estranho volta ao padrão
(config antiga, sem os campos novos, continua valendo)."""
from __future__ import annotations

import json
import os
import uuid
from dataclasses import asdict, dataclass, field

from .chapeus import conferir_id
from .entradas import normalizar as normalizar_entradas
from .memoria import Memoria

FREQUENCIAS = ("pouco", "normal", "muito")
TAMANHOS = {"pequeno": 48, "medio": 64, "grande": 88}
AGITACOES = ("calmo", "normal", "agitado")
TEMAS_BALAO = ("auto", "escuro", "claro")       # auto: segue o tema claro/escuro do Windows


@dataclass
class Config:
    silenciado: bool = False
    frequencia: str = "normal"
    tamanho: str = "medio"
    agitacao: str = "normal"
    rotina: dict = field(default_factory=dict)      # faixa do dia -> dia em que já aconteceu
    atualizando_para: str = ""                      # saiu para instalar esta versão ("" = não)
    nome: str = ""                                  # como os outros Blips da rede te chamam
    id_rede: str = ""                               # id aleatório deste Blip na rede
    memoria: dict = field(default_factory=dict)     # contadores e marcos (ver memoria.py)
    chapeus: list = field(default_factory=list)     # ids dos chapéus da coleção, na ordem
    chapeu_dono: str = ""                           # chapéu que o dono deu ao Blip
    chapeu_cabeca: str = ""                         # chapéu na cabeça hoje
    chapeu_cabeca_dia: int = 0                      # dia em que foi escolhido
    pendentes: list = field(default_factory=list)   # chapéus ganhos ainda sem cena
    rede_ligada: bool = False                       # achar outros Blips na rede (só se a pessoa ligar)
    ler_spotify: bool = False                       # olhar o título da janela do Spotify (só se ligar)
    bloqueados: list = field(default_factory=list)  # ids de Blips da rede que a pessoa bloqueou
    idioma: str = "pt-BR"                           # textos da interface (textos/<idioma>.json)
    reuniao: bool = True                            # fica quieto em reunião/apresentação
    atalho: bool = True                             # Ctrl+Alt+B esconde e traz de volta
    economia: bool = True                           # na bateria, relógio mais lento
    ler_programa: bool = True                       # olhar que tipo de programa está na frente
    primeira_vez_feita: bool = False                # já respondeu as perguntas da primeira abertura
    procurar_versao: bool = False                   # o instalado procura versão nova sozinho (só se ligar)
    tema_balao: str = "auto"                        # balão e inventário: auto, escuro ou claro
    entradas: dict = field(default_factory=dict)    # histórico das entradas (ver entradas.py)
    dia_instalado: int = 0                          # dia (ordinal) da primeira vez; 0 = sem a data


MAX_BLOQUEADOS = 200


def id_rede_valido(v) -> bool:
    return isinstance(v, str) and 8 <= len(v) <= 64 and v.isalnum()


def _ids_rede(v) -> list:
    if not isinstance(v, list):
        return []
    saida: list = []
    for x in v:
        if id_rede_valido(x) and x not in saida:
            saida.append(x)
    return saida[:MAX_BLOQUEADOS]


def _idioma(v) -> str:
    """"pt-BR", "en", "es"...: letras e hífen, curto (vira nome de arquivo)."""
    if isinstance(v, str) and 2 <= len(v) <= 10 and all(c.isalpha() or c == "-" for c in v):
        return v
    return "pt-BR"


def _entradas(v) -> dict:
    """Conferido pelo `entradas.normalizar`; sem nada que preste, vazio (como uma config nova)."""
    d = normalizar_entradas(v)
    return {} if d == normalizar_entradas({}) else d


def novo_id_rede() -> str:
    return uuid.uuid4().hex


def caminho_padrao() -> str:
    base = os.environ.get("APPDATA") or os.path.expanduser("~")
    return os.path.join(base, "BlipDesktop", "config.json")


def caminho_copia(caminho: str) -> str:
    """config.json -> config.bak.json (a gravação anterior, que estava boa)."""
    raiz, ext = os.path.splitext(caminho)
    return raiz + ".bak" + ext


def _ler_json(caminho: str) -> dict | None:
    try:
        with open(caminho, encoding="utf-8") as f:
            d = json.load(f)
    except (OSError, ValueError):
        return None
    return d if isinstance(d, dict) else None


def carregar_config(caminho: str) -> Config:
    """Estragado ou sumido, tenta a cópia da gravação anterior antes de voltar ao padrão
    (senão a próxima gravação apagaria a coleção)."""
    d = _ler_json(caminho)
    if d is None:
        d = _ler_json(caminho_copia(caminho))
    if d is None:
        return Config()
    padrao = Config()

    def escolha(nome: str, validos) -> str:
        v = d.get(nome)
        return v if isinstance(v, str) and v in validos else getattr(padrao, nome)

    rotina = d.get("rotina")
    if not isinstance(rotina, dict):
        rotina = {}
    rotina = {k: v for k, v in rotina.items()
              if isinstance(k, str) and isinstance(v, int) and not isinstance(v, bool)}
    sil = d.get("silenciado")
    para = d.get("atualizando_para")
    nome = d.get("nome")
    ident = d.get("id_rede")
    def lista_de_ids(nome: str) -> list:
        v = d.get(nome)
        if not isinstance(v, list):
            return []
        saida: list = []
        for x in v:
            i = conferir_id(x)
            if i and i not in saida:
                saida.append(i)
        return saida

    dia_cabeca = d.get("chapeu_cabeca_dia")

    def sim_nao(nome: str) -> bool:
        v = d.get(nome)
        return v if isinstance(v, bool) else getattr(padrao, nome)
    return Config(
        silenciado=sil if isinstance(sil, bool) else padrao.silenciado,
        frequencia=escolha("frequencia", FREQUENCIAS),
        tamanho=escolha("tamanho", TAMANHOS),
        agitacao=escolha("agitacao", AGITACOES),
        rotina=rotina,
        atualizando_para=para if isinstance(para, str) else padrao.atualizando_para,
        nome=nome[:24] if isinstance(nome, str) else padrao.nome,
        id_rede=ident if id_rede_valido(ident) else "",
        memoria=Memoria(d.get("memoria")).para_salvar(),
        chapeus=lista_de_ids("chapeus"),
        chapeu_dono=conferir_id(d.get("chapeu_dono")),
        chapeu_cabeca=conferir_id(d.get("chapeu_cabeca")),
        chapeu_cabeca_dia=(dia_cabeca if isinstance(dia_cabeca, int) and not isinstance(dia_cabeca, bool)
                           and dia_cabeca >= 0 else 0),
        pendentes=lista_de_ids("pendentes"),
        rede_ligada=d.get("rede_ligada") is True,
        ler_spotify=d.get("ler_spotify") is True,
        bloqueados=_ids_rede(d.get("bloqueados")),
        idioma=_idioma(d.get("idioma")),
        reuniao=sim_nao("reuniao"),
        atalho=sim_nao("atalho"),
        economia=sim_nao("economia"),
        ler_programa=sim_nao("ler_programa"),
        primeira_vez_feita=sim_nao("primeira_vez_feita"),
        # quem já usava (sem o campo, primeira vez feita) continua procurando: ninguém perde versão
        procurar_versao=(d["procurar_versao"] if isinstance(d.get("procurar_versao"), bool)
                         else d.get("primeira_vez_feita") is True),
        tema_balao=escolha("tema_balao", TEMAS_BALAO),
        entradas=_entradas(d.get("entradas")),
        dia_instalado=(d["dia_instalado"] if isinstance(d.get("dia_instalado"), int)
                       and not isinstance(d.get("dia_instalado"), bool) and d["dia_instalado"] > 0 else 0),
    )


def salvar_config(caminho: str, cfg: Config) -> None:
    """Grava num arquivo ao lado e só então troca pelo de verdade: se o PC desliga no
    meio, o config.json antigo continua inteiro (a coleção de chapéus não se perde).
    O anterior, se estava bom, vira config.bak.json; estragado, a cópia velha fica."""
    os.makedirs(os.path.dirname(caminho), exist_ok=True)
    tmp = caminho + ".tmp"
    try:
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(asdict(cfg), f)
            f.flush()
            os.fsync(f.fileno())
        if _ler_json(caminho) is not None:
            os.replace(caminho, caminho_copia(caminho))
        os.replace(tmp, caminho)
    except BaseException:
        try:
            os.remove(tmp)
        except OSError:
            pass
        raise
