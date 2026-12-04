"""Abrir o Blip junto com o Windows: o valor "Blip" na chave Run do usuário.

O mesmo valor que o instalador grava; a bandeja liga e desliga. Qualquer erro
(sem permissão, fora do Windows) vira False, nunca exceção."""
from __future__ import annotations

try:
    import winreg as _winreg
except ImportError:                       # fora do Windows (testes em outro sistema)
    _winreg = None

CHAVE = r"Software\Microsoft\Windows\CurrentVersion\Run"
NOME = "Blip"


def ligado(reg=_winreg) -> bool:
    if reg is None:
        return False
    try:
        with reg.OpenKey(reg.HKEY_CURRENT_USER, CHAVE, 0, reg.KEY_READ) as k:
            valor, _ = reg.QueryValueEx(k, NOME)
        return bool(valor)
    except OSError:
        return False


def ligar(exe: str, reg=_winreg) -> bool:
    if reg is None:
        return False
    try:
        with reg.OpenKey(reg.HKEY_CURRENT_USER, CHAVE, 0, reg.KEY_SET_VALUE) as k:
            reg.SetValueEx(k, NOME, 0, reg.REG_SZ, f'"{exe}"')
        return True
    except OSError:
        return False


def desligar(reg=_winreg) -> bool:
    if reg is None:
        return False
    try:
        with reg.OpenKey(reg.HKEY_CURRENT_USER, CHAVE, 0, reg.KEY_SET_VALUE) as k:
            try:
                reg.DeleteValue(k, NOME)
            except FileNotFoundError:
                pass                        # já estava desligado
        return True
    except OSError:
        return False
