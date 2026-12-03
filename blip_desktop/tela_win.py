"""Leitura da tela do Windows: a janela em primeiro plano e o retângulo dela.

Só lê (nunca mexe em janela nem no cursor). As regras (`elegivel`,
`tela_cheia`) são Python puro; `TelaWin` usa ctypes e só existe no Windows;
`TelaFalsa` serve aos testes. Retângulos em pixel lógico (x, y, largura, altura).
"""
from __future__ import annotations

import os
import sys
from dataclasses import dataclass, field
from typing import Callable

from .mundo import MARGEM, Superficie

# área de trabalho e barra (spec) + camadas do shell do Windows 11 que cobrem o
# monitor sem estar maximizadas (Iniciar, busca, Visão de Tarefas, Alt+Tab, flyouts)
SHELL = frozenset({"Progman", "WorkerW", "Shell_TrayWnd", "Shell_SecondaryTrayWnd",
                   "XamlExplorerHostIslandWindow", "Windows.UI.Core.CoreWindow",
                   "MultitaskingViewFrame", "TaskSwitcherWnd", "ForegroundStaging",
                   "TopLevelWindowForOverflowXamlIsland", "NotifyIconOverflowWindow",
                   "Shell_InputSwitchTopLevelWindow"})
LARGURA_MIN = 300.0          # × k
FOLGA_TOPO = 8.0             # px abaixo de "topo da área + lado"
LONGE_DOS_BOTOES = 160.0     # × k: não senta em cima do fechar/maximizar
FOLGA_TELA_CHEIA = 2.0
DWMWA_EXTENDED_FRAME_BOUNDS = 9


@dataclass
class InfoJanela:
    hwnd: int
    rect: tuple[float, float, float, float]          # lógico: x, y, largura, altura
    maximizada: bool
    minimizada: bool
    classe: str
    propria: bool = False                             # é uma janela do Blip
    exe: str = ""                                     # nome do programa (minúsculo): só a categoria vale


def para_logico(ret_fisico, escala: float, origem=(0.0, 0.0)) -> tuple[float, float, float, float]:
    """RECT físico (esquerda, topo, direita, baixo) -> lógico (x, y, w, h) no
    monitor de origem `origem` (lógica = física no canto) e escala `escala`."""
    e = escala if escala > 0 else 1.0
    l, t, r, b = (float(v) for v in ret_fisico)
    ox, oy = origem
    return ox + (l - ox) / e, oy + (t - oy) / e, (r - l) / e, (b - t) / e


def _comum(info: InfoJanela | None) -> bool:
    return info is not None and not info.propria and info.classe not in SHELL


comum = _comum        # janela de programa de verdade (nem a do Blip, nem barra/menu/Alt+Tab)


def elegivel(info: InfoJanela | None, monitor, area, lado: float) -> Superficie | None:
    """O topo da janela ativa, se ele pode sentar ali (spec §12)."""
    if not _comum(info) or info.maximizada or info.minimizada:
        return None
    k = lado / 64.0
    x, y, w, h = info.rect
    ax, ay, aw, ah = area
    mx, my, mw, mh = monitor
    if w < LARGURA_MIN * k:
        return None
    if y < ay + lado + FOLGA_TOPO or y > ay + ah - lado or not (my <= y <= my + mh):
        return None
    x0 = max(x + 0.6 * lado, ax + MARGEM * lado)
    x1 = min(x + w - LONGE_DOS_BOTOES * k, ax + aw - MARGEM * lado)
    if x1 - x0 < 0.5 * lado:
        return None
    return Superficie(x0, x1, y, info.hwnd)


def tela_cheia(info: InfoJanela | None, monitor) -> bool:
    """A janela cobre o monitor inteiro (jogo, vídeo, apresentação). Maximizada não
    conta: com a barra em ocultar automaticamente, ela também cobre o monitor."""
    if not _comum(info) or info.minimizada or info.maximizada:
        return False
    x, y, w, h = info.rect
    mx, my, mw, mh = monitor
    f = FOLGA_TELA_CHEIA
    return x <= mx + f and y <= my + f and x + w >= mx + mw - f and y + h >= my + mh - f


@dataclass
class TelaFalsa:
    """Para os testes: a janela ativa e as janelas que "existem"."""
    ativa: InfoJanela | None = None
    janelas: dict = field(default_factory=dict)

    def janela_ativa(self, escala: float = 1.0, origem=(0.0, 0.0)) -> InfoJanela | None:
        return self.ativa

    def janela(self, hwnd: int, escala: float = 1.0, origem=(0.0, 0.0)) -> InfoJanela | None:
        return self.janelas.get(hwnd)


class TelaWin:
    """Lê a janela em primeiro plano pelo Win32 (ctypes)."""

    def __init__(self, proprias: Callable[[], set[int]]):
        if sys.platform != "win32":
            raise OSError("TelaWin só existe no Windows")
        import ctypes
        from ctypes import wintypes
        self._ct, self._wt = ctypes, wintypes
        self._u32 = ctypes.windll.user32
        self._dwm = ctypes.windll.dwmapi
        self._u32.GetForegroundWindow.restype = wintypes.HWND
        self._k32 = ctypes.windll.kernel32
        self._k32.OpenProcess.restype = wintypes.HANDLE
        self._k32.OpenProcess.argtypes = (wintypes.DWORD, wintypes.BOOL, wintypes.DWORD)
        self._k32.CloseHandle.argtypes = (wintypes.HANDLE,)
        self._k32.QueryFullProcessImageNameW.argtypes = (
            wintypes.HANDLE, wintypes.DWORD, wintypes.LPWSTR, ctypes.POINTER(wintypes.DWORD))
        self._proprias = proprias
        self._exes: dict[int, str] = {}          # pid -> nome do programa

    def janela_ativa(self, escala: float = 1.0, origem=(0.0, 0.0)) -> InfoJanela | None:
        hwnd = self._u32.GetForegroundWindow()
        return self.janela(int(hwnd), escala, origem) if hwnd else None

    def janela(self, hwnd: int, escala: float = 1.0, origem=(0.0, 0.0)) -> InfoJanela | None:
        ct, wt, u32 = self._ct, self._wt, self._u32
        h = wt.HWND(hwnd)
        if not hwnd or not u32.IsWindow(h) or not u32.IsWindowVisible(h):
            return None
        buf = ct.create_unicode_buffer(256)
        u32.GetClassNameW(h, buf, 256)
        r = wt.RECT()
        if self._dwm.DwmGetWindowAttribute(h, DWMWA_EXTENDED_FRAME_BOUNDS, ct.byref(r), ct.sizeof(r)) != 0:
            if not u32.GetWindowRect(h, ct.byref(r)):
                return None
        try:
            proprias = self._proprias()
        except Exception:
            proprias = set()
        return InfoJanela(hwnd, para_logico((r.left, r.top, r.right, r.bottom), escala, origem),
                          bool(u32.IsZoomed(h)), bool(u32.IsIconic(h)), buf.value, hwnd in proprias,
                          self._exe(h))

    def _exe(self, h) -> str:
        """Nome do programa dono da janela ("notepad.exe"); vazio se o Windows não deixa ler.
        Só o nome do arquivo: nunca o título da janela nem o que está nela."""
        ct, wt = self._ct, self._wt
        pid = wt.DWORD(0)
        self._u32.GetWindowThreadProcessId(h, ct.byref(pid))
        if pid.value in self._exes:
            return self._exes[pid.value]
        nome = ""
        ph = self._k32.OpenProcess(0x1000, False, pid.value)      # PROCESS_QUERY_LIMITED_INFORMATION
        if ph:
            try:
                buf, n = ct.create_unicode_buffer(520), wt.DWORD(520)
                if self._k32.QueryFullProcessImageNameW(ph, 0, buf, ct.byref(n)):
                    nome = os.path.basename(buf.value).lower()
            finally:
                self._k32.CloseHandle(ph)
        if len(self._exes) > 64:
            self._exes.clear()
        self._exes[pid.value] = nome
        return nome
