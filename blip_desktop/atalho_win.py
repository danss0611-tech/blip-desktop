"""Atalho global do Windows (Ctrl+Alt+B): esconde o Blip na hora e, de novo, traz de volta.

`RegisterHotKey` sem janela: o Windows manda WM_HOTKEY para a fila da thread do Qt, e um
filtro de eventos nativos pega. Não lê teclado nenhum: só recebe o aviso daquela combinação.
Se outro programa já usa a combinação, `registrar` devolve False e o Blip segue sem atalho.
"""
from __future__ import annotations

import sys

from PySide6.QtCore import QAbstractNativeEventFilter

WM_HOTKEY = 0x0312
MOD_ALT, MOD_CONTROL, MOD_NOREPEAT = 0x0001, 0x0002, 0x4000
TECLA_B = 0x42
ID_ATALHO = 0xB11B
TEXTO_ATALHO = "Ctrl+Alt+B"


class AtalhoWin(QAbstractNativeEventFilter):
    def __init__(self, ao_apertar, modificadores: int = MOD_CONTROL | MOD_ALT, tecla: int = TECLA_B):
        super().__init__()
        self._ao_apertar = ao_apertar
        self._mods, self._tecla = modificadores | MOD_NOREPEAT, tecla
        self.registrado = False
        self._filtro = False

    def registrar(self, app) -> bool:
        """Liga o atalho e o filtro (chamar na thread do Qt)."""
        if sys.platform != "win32":
            return False
        import ctypes
        if self.registrado:
            return True
        if not self._filtro:
            app.installNativeEventFilter(self)
            self._filtro = True
        self.registrado = bool(ctypes.windll.user32.RegisterHotKey(None, ID_ATALHO, self._mods, self._tecla))
        return self.registrado

    def soltar(self) -> None:
        if self.registrado and sys.platform == "win32":
            import ctypes
            ctypes.windll.user32.UnregisterHotKey(None, ID_ATALHO)
        self.registrado = False

    def nativeEventFilter(self, tipo, mensagem):
        if sys.platform == "win32" and bytes(tipo) in (b"windows_generic_MSG", b"windows_dispatcher_MSG"):
            from ctypes import wintypes
            msg = wintypes.MSG.from_address(int(mensagem))
            if msg.message == WM_HOTKEY and msg.wParam == ID_ATALHO:
                self._ao_apertar()
                return True, 0
        return False, 0
