import sys
import time

import pytest
from PySide6.QtWidgets import QApplication

from blip_desktop import atalho_win as A

_app = QApplication.instance() or QApplication([])

pytestmark = pytest.mark.skipif(sys.platform != "win32", reason="só no Windows")


def test_aviso_do_windows_chama_quem_pediu():
    import ctypes
    apertos = []
    at = A.AtalhoWin(lambda: apertos.append(1))
    at.registrar(_app)                  # pode falhar se a combinação já está em uso; o filtro vale
    try:
        tid = ctypes.windll.kernel32.GetCurrentThreadId()
        ctypes.windll.user32.PostThreadMessageW(tid, A.WM_HOTKEY, A.ID_ATALHO, 0)
        fim = time.monotonic() + 2
        while not apertos and time.monotonic() < fim:
            _app.processEvents()
        assert apertos == [1]
    finally:
        at.soltar()
        _app.removeNativeEventFilter(at)


def test_outro_atalho_nao_chama():
    import ctypes
    apertos = []
    at = A.AtalhoWin(lambda: apertos.append(1))
    _app.installNativeEventFilter(at)
    try:
        tid = ctypes.windll.kernel32.GetCurrentThreadId()
        ctypes.windll.user32.PostThreadMessageW(tid, A.WM_HOTKEY, 7, 0)
        for _ in range(20):
            _app.processEvents()
        assert apertos == []
    finally:
        _app.removeNativeEventFilter(at)
