"""Blips na rede: acha os outros PCs da rede local com o Blip aberto e troca cartas com eles.

- **Quem está aí**: cada Blip grita um "estou aqui" (UDP broadcast) a cada ANUNCIO_S com o id
  dele, o nome que a pessoa escolheu, o nome do computador e o estado do bichinho (uma palavra
  de ESTADOS: "dormindo", "dancando"...; só o humor dele, nada do PC). Quem não grita há VIVO_S sai
  da lista; ao fechar, ele grita "tchau".
- **Cartas** (e caixas e aviõezinhos, o "tipo" do envio): vão por TCP direto ao PC do destinatário (a porta vem no anúncio). Só aceita
  carta de quem está na lista (mesmo IP do anúncio), pequena e conferida por `correio`.

O que vai pela rede é só isso: id aleatório do Blip, nome escolhido, nome do computador, o
estado do bichinho e o que está dentro da carta. Nada de usuário do Windows, arquivos, senhas ou o que está na tela.
O IP de cada um fica só aqui dentro (para mandar a carta), nunca vai para o balão.

Tudo roda em threads de fundo; o app lê `pares()` e `eventos()` no relógio dele. Se a rede
não abrir (porta ocupada, sem rede), `iniciar` devolve False e o Blip só fica sozinho.
"""
from __future__ import annotations

import json
import socket
import threading
import time
from collections import deque
from dataclasses import dataclass

from .chapeus import conferir_id
from .correio import MAX_NOME, conferir_carta, conferir_presente, conferir_tipo, limpar_nome, para_envio

PORTA = 47231
MARCA = "blip-desktop"
ANUNCIO_S = 4.0
VIVO_S = 14.0
MAX_ANUNCIO = 1024              # bytes
MAX_CARTA = 32 * 1024
CONECTAR_S = 4.0
CARTA_GAP_S = 3.0               # de um mesmo Blip, uma carta a cada tanto (o resto é recusado)
MAX_PARES = 64
# o que o Blip está fazendo, como vai no anúncio (outra palavra que chegar vira "")
ESTADOS = ("dormindo", "dancando", "skate", "voando", "lendo", "pipa", "cafe", "bola")


@dataclass
class Par:
    id: str
    nome: str                   # o que a pessoa escolheu ("" se não disse)
    pc: str                     # nome do computador
    ip: str
    porta: int
    visto: float
    estado: str = ""
    chapeu: str = ""

    @property
    def rotulo(self) -> str:
        """Como ele aparece para os outros: o nome escolhido, senão o nome do computador."""
        return self.nome or self.pc or "Blip"


def conferir_estado(e) -> str:
    return e if isinstance(e, str) and e in ESTADOS else ""


def montar_anuncio(meu_id: str, nome: str, pc: str, porta: int, sai: bool = False,
                   estado: str = "", chapeu: str = "") -> bytes:
    d = {"m": MARCA, "v": 1, "id": meu_id, "nome": limpar_nome(nome), "pc": limpar_nome(pc),
         "porta": int(porta)}
    if conferir_estado(estado):
        d["estado"] = estado
    if conferir_id(chapeu):
        d["chapeu"] = chapeu
    if sai:
        d["sai"] = True
    return json.dumps(d, ensure_ascii=False).encode("utf-8")


def ler_anuncio(dados: bytes) -> dict | None:
    """O anúncio de outro Blip, conferido; None se não é um."""
    if len(dados) > MAX_ANUNCIO:
        return None
    try:
        d = json.loads(dados.decode("utf-8"))
    except (UnicodeDecodeError, ValueError):
        return None
    if not isinstance(d, dict) or d.get("m") != MARCA:
        return None
    ident, porta = d.get("id"), d.get("porta")
    if not isinstance(ident, str) or not (8 <= len(ident) <= 64) or not ident.isalnum():
        return None
    if not isinstance(porta, int) or isinstance(porta, bool) or not (0 < porta < 65536):
        return None
    return {"id": ident, "nome": limpar_nome(d.get("nome")), "pc": limpar_nome(d.get("pc")),
            "porta": porta, "sai": d.get("sai") is True, "estado": conferir_estado(d.get("estado")),
            "chapeu": conferir_id(d.get("chapeu"))}


def montar_carta(meu_id: str, objetos: list[dict], tipo: str = "carta", presente: int | None = None) -> bytes:
    return json.dumps({"m": MARCA, "de": meu_id, **para_envio(objetos, tipo, presente)},
                      ensure_ascii=False).encode("utf-8")


def ler_carta(dados: bytes) -> tuple[str, list[dict], str, int | None] | None:
    """(id de quem mandou, itens, tipo do envio, estampa do presente ou None) de uma carta
    recebida; None se não é boa."""
    if len(dados) > MAX_CARTA:
        return None
    try:
        d = json.loads(dados.decode("utf-8"))
    except (UnicodeDecodeError, ValueError):
        return None
    if not isinstance(d, dict) or d.get("m") != MARCA or not isinstance(d.get("de"), str):
        return None
    itens = conferir_carta(d)
    return None if itens is None else (d["de"], itens, conferir_tipo(d), conferir_presente(d))


def nome_do_pc() -> str:
    try:
        return limpar_nome(socket.gethostname(), MAX_NOME)
    except OSError:
        return ""


def _destinos_broadcast() -> list[str]:
    """O broadcast geral e o de cada rede /24 deste PC (com mais de uma placa, o geral pode
    sair só por uma)."""
    alvos = ["255.255.255.255"]
    try:
        ips = socket.gethostbyname_ex(socket.gethostname())[2]
    except OSError:
        ips = []
    for ip in ips:
        partes = ip.split(".")
        if len(partes) == 4 and not ip.startswith("127."):
            b = ".".join(partes[:3] + ["255"])
            if b not in alvos:
                alvos.append(b)
    return alvos


class Rede:
    def __init__(self, meu_id: str, pc: str = "", nome: str = "", porta_udp: int = PORTA):
        self.meu_id = meu_id
        self.pc = pc
        self._nome = limpar_nome(nome)
        self._estado = ""
        self._chapeu = ""
        self._porta_udp = porta_udp
        self._porta_tcp = 0
        self._lock = threading.Lock()
        self._pares: dict[str, Par] = {}
        self._eventos: deque = deque(maxlen=32)
        self._ultima_carta: dict[str, float] = {}
        self._bloqueados: frozenset[str] = frozenset()
        self._parar = threading.Event()
        self._udp: socket.socket | None = None
        self._tcp: socket.socket | None = None
        self.ativa = False

    # ------------------------------------------------------------ app
    def iniciar(self) -> bool:
        try:
            tcp = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            tcp.bind(("0.0.0.0", 0))
            tcp.listen(4)
            tcp.settimeout(1.0)
            udp = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            udp.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            udp.setsockopt(socket.SOL_SOCKET, socket.SO_BROADCAST, 1)
            udp.bind(("", self._porta_udp))
            udp.settimeout(1.0)
        except OSError:
            return False
        self._tcp, self._udp = tcp, udp
        self._porta_tcp = tcp.getsockname()[1]
        self.ativa = True
        for alvo in (self._escutar, self._anunciar, self._aceitar):
            threading.Thread(target=alvo, daemon=True, name="blip-rede").start()
        return True

    def parar(self) -> None:
        if not self.ativa:
            return
        self._parar.set()
        self._gritar(sai=True)
        self.ativa = False

    def definir_nome(self, nome: str) -> None:
        self._nome = limpar_nome(nome)
        if self.ativa:
            self._gritar()

    def definir_estado(self, estado: str) -> None:
        """O que o Blip está fazendo agora; mudou, grita na hora (os outros comentam)."""
        estado = conferir_estado(estado)
        if estado != self._estado:
            self._estado = estado
            if self.ativa:
                self._gritar()

    def definir_chapeu(self, id: str) -> None:
        """O chapéu que ele está usando agora ("" = nenhum); mudou, grita na hora."""
        id = conferir_id(id)
        if id != self._chapeu:
            self._chapeu = id
            if self.ativa:
                self._gritar()

    def definir_bloqueados(self, ids) -> None:
        """Blips que a pessoa bloqueou: somem da lista e o que eles mandam não entra."""
        with self._lock:
            self._bloqueados = frozenset(ids)

    def pares(self) -> list[Par]:
        """Os Blips vivos na rede (menos os bloqueados), em ordem de nome."""
        agora = time.monotonic()
        with self._lock:
            for i in [i for i, p in self._pares.items() if agora - p.visto > VIVO_S]:
                del self._pares[i]
            return sorted((p for p in self._pares.values() if p.id not in self._bloqueados),
                          key=lambda p: p.rotulo.lower())

    def eventos(self) -> list[tuple]:
        """("chegou", rótulo de quem mandou, itens, tipo, presente) / ("enviada", rótulo, tipo) /
        ("falhou", rótulo, tipo)."""
        with self._lock:
            ev = list(self._eventos)
            self._eventos.clear()
        return ev

    def enviar(self, par_id: str, objetos: list[dict], tipo: str = "carta", presente: int | None = None) -> bool:
        """Manda a carta (ou caixa, ou avião) em segundo plano; o resultado vem em `eventos`.
        False se o par sumiu."""
        with self._lock:
            par = self._pares.get(par_id)
        if par is None or not self.ativa:
            return False
        dados = montar_carta(self.meu_id, objetos, tipo, presente)
        threading.Thread(target=self._mandar, args=(par, dados, tipo), daemon=True, name="blip-carta").start()
        return True

    # ------------------------------------------------------------ threads
    def _evento(self, *ev) -> None:
        with self._lock:
            self._eventos.append(ev)

    def _gritar(self, sai: bool = False) -> None:
        udp = self._udp
        if udp is None:
            return
        dados = montar_anuncio(self.meu_id, self._nome, self.pc, self._porta_tcp, sai, self._estado, self._chapeu)
        for alvo in _destinos_broadcast():
            try:
                udp.sendto(dados, (alvo, self._porta_udp))
            except OSError:
                pass

    def _anunciar(self) -> None:
        while not self._parar.is_set():
            self._gritar()
            self._parar.wait(ANUNCIO_S)

    def _escutar(self) -> None:
        udp = self._udp
        while not self._parar.is_set():
            try:
                dados, (ip, _) = udp.recvfrom(MAX_ANUNCIO + 1)
            except socket.timeout:
                continue
            except OSError:
                if self._parar.is_set():
                    return
                time.sleep(1.0)
                continue
            a = ler_anuncio(dados)
            if a is None or a["id"] == self.meu_id:
                continue
            with self._lock:
                if a["sai"]:
                    self._pares.pop(a["id"], None)
                elif a["id"] in self._pares or len(self._pares) < MAX_PARES:
                    self._pares[a["id"]] = Par(a["id"], a["nome"], a["pc"], ip, a["porta"],
                                               time.monotonic(), a["estado"], a["chapeu"])

    def _aceitar(self) -> None:
        tcp = self._tcp
        while not self._parar.is_set():
            try:
                conn, (ip, _) = tcp.accept()
            except socket.timeout:
                continue
            except OSError:
                if self._parar.is_set():
                    return
                time.sleep(1.0)
                continue
            threading.Thread(target=self._receber, args=(conn, ip), daemon=True,
                             name="blip-recebe").start()

    def _receber(self, conn: socket.socket, ip: str) -> None:
        with conn:
            conn.settimeout(CONECTAR_S)
            partes, total = [], 0
            try:
                while total <= MAX_CARTA:
                    b = conn.recv(4096)
                    if not b:
                        break
                    partes.append(b)
                    total += len(b)
            except OSError:
                return
            carta = ler_carta(b"".join(partes))
            if carta is None:
                return
            de_id, itens, tipo, presente = carta
            agora = time.monotonic()
            with self._lock:
                par = self._pares.get(de_id)
                if par is None or par.ip != ip or de_id in self._bloqueados:   # só de quem está na lista
                    return
                if agora - self._ultima_carta.get(de_id, -1e9) < CARTA_GAP_S:
                    return
                self._ultima_carta[de_id] = agora
                self._eventos.append(("chegou", par.rotulo, itens, tipo, presente))
            try:
                conn.sendall(b"ok")
            except OSError:
                pass

    def _mandar(self, par: Par, dados: bytes, tipo: str = "carta") -> None:
        try:
            with socket.create_connection((par.ip, par.porta), timeout=CONECTAR_S) as s:
                s.sendall(dados)
                s.shutdown(socket.SHUT_WR)
                resposta = s.recv(16)
            ok = resposta == b"ok"
        except OSError:
            ok = False
        self._evento("enviada" if ok else "falhou", par.rotulo, tipo)
