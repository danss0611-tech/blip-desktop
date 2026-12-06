"""Registro de erros em %APPDATA%/BlipDesktop/logs/blip.log.

Rodando sem console (o .exe, ou `pythonw`), uma exceção num quadro não aparece em lugar
nenhum. Aqui ela vai para um arquivo pequeno que gira sozinho (até ~3 × 256 KB), para dar
para responder um "ele travou". Só fica no PC: nada é enviado. Não anota título de janela,
nada digitado nem copiado: só versão, o erro e onde ele aconteceu.

Python puro. Se a pasta não abre, o Blip roda do mesmo jeito, sem log.
"""
from __future__ import annotations

import logging
import os
import platform
import sys
import threading
from logging.handlers import RotatingFileHandler

NOME = "blip"
ARQUIVO = "blip.log"
MAX_BYTES = 256 * 1024
COPIAS = 2

_anteriores: dict = {}


def pasta_padrao() -> str:
    base = os.environ.get("APPDATA") or os.path.expanduser("~")
    return os.path.join(base, "BlipDesktop", "logs")


class _ParaLog:
    """Um stderr de mentira: o que for escrito nele vira linha de log."""

    def __init__(self, log: logging.Logger):
        self._log, self._resto = log, ""

    def write(self, texto: str) -> int:
        self._resto += texto
        *linhas, self._resto = self._resto.split("\n")
        for linha in linhas:
            if linha.strip():
                self._log.warning(linha)
        return len(texto)

    def flush(self) -> None:
        if self._resto.strip():
            self._log.warning(self._resto)
        self._resto = ""


def iniciar(pasta: str, versao: str) -> logging.Logger | None:
    """Liga o log e prende as exceções sem tratamento (do quadro e das threads)."""
    try:
        os.makedirs(pasta, exist_ok=True)
        arquivo = RotatingFileHandler(os.path.join(pasta, ARQUIVO), maxBytes=MAX_BYTES,
                                      backupCount=COPIAS, encoding="utf-8", delay=False)
    except OSError:
        return None
    arquivo.setFormatter(logging.Formatter("%(asctime)s %(levelname)s %(message)s"))
    log = logging.getLogger(NOME)
    parar()
    log.setLevel(logging.INFO)
    log.propagate = False
    log.addHandler(arquivo)
    log.info("Blip %s abriu (Python %s, %s)", versao, platform.python_version(), platform.platform())

    _anteriores.update(excepthook=sys.excepthook, threading=threading.excepthook, stderr=sys.stderr)
    gancho_antigo = sys.excepthook

    def gancho(tipo, valor, tb):
        log.error("Erro sem tratamento", exc_info=(tipo, valor, tb))
        if sys.stderr is not None and not isinstance(sys.stderr, _ParaLog):
            gancho_antigo(tipo, valor, tb)

    def gancho_thread(args):
        if args.exc_type is SystemExit:
            return
        log.error("Erro sem tratamento na thread %s", getattr(args.thread, "name", "?"),
                  exc_info=(args.exc_type, args.exc_value, args.exc_traceback))

    sys.excepthook = gancho
    threading.excepthook = gancho_thread
    if sys.stderr is None:
        sys.stderr = _ParaLog(log)
    return log


def parar() -> None:
    """Fecha o arquivo e devolve os ganchos de antes (testes e saída do app)."""
    log = logging.getLogger(NOME)
    for h in list(log.handlers):
        log.removeHandler(h)
        h.close()
    if _anteriores:
        sys.excepthook = _anteriores.pop("excepthook")
        threading.excepthook = _anteriores.pop("threading")
        if isinstance(sys.stderr, _ParaLog):
            sys.stderr = _anteriores.get("stderr")
        _anteriores.clear()
