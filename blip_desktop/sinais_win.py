"""Leitura de sinais do Windows para as ocasiões: volume mestre, Caps Lock e número de
sequência da área de transferência.

Só lê, e só o mínimo: o volume é o nível (0..1) do dispositivo de saída padrão; o Caps Lock é
o estado da luz; da área de transferência vem só um contador que sobe a cada cópia (o
conteúdo nunca é aberto). Sem dependências além do ctypes (a API de áudio é chamada pela
tabela de métodos do COM). Tudo que falhar vira None: o Blip só não reage àquilo.
"""
from __future__ import annotations

import sys
from dataclasses import dataclass

VK_CAPITAL = 0x14
CLSCTX_ALL = 23
E_RENDER, E_CONSOLE = 0, 0
# índices na tabela de métodos (IUnknown ocupa 0..2)
ENUM_GET_DEFAULT, DEVICE_ACTIVATE, VOL_GET_SCALAR = 4, 3, 9


@dataclass
class Leitura:
    volume: float | None
    caps: bool | None
    copias: int | None


class SinaisWin:
    def __init__(self):
        if sys.platform != "win32":
            raise OSError("SinaisWin só existe no Windows")
        import ctypes
        from ctypes import wintypes
        self._ct, self._wt = ctypes, wintypes
        self._u32 = ctypes.windll.user32
        self._u32.GetKeyState.restype = ctypes.c_short
        self._u32.GetClipboardSequenceNumber.restype = wintypes.DWORD
        self._ole = ctypes.windll.ole32
        self._ole.CoInitializeEx(None, 0x2)             # já iniciado pelo Qt é só um aviso

    # ------------------------------------------------------------ simples
    def caps_lock(self) -> bool | None:
        try:
            return bool(self._u32.GetKeyState(VK_CAPITAL) & 1)
        except OSError:
            return None

    def copias(self) -> int | None:
        try:
            return int(self._u32.GetClipboardSequenceNumber())
        except OSError:
            return None

    # ------------------------------------------------------------ volume (Core Audio via COM)
    def _guid(self, texto: str):
        ct = self._ct

        class GUID(ct.Structure):
            _fields_ = [("a", ct.c_uint32), ("b", ct.c_uint16), ("c", ct.c_uint16), ("d", ct.c_ubyte * 8)]
        g = GUID()
        ct.windll.ole32.CLSIDFromString(texto, ct.byref(g))
        return g

    def _metodo(self, ptr, indice: int, *tipos):
        """Método `indice` do objeto COM `ptr` (ponteiro para a tabela de métodos)."""
        ct = self._ct
        tabela = ct.cast(ptr, ct.POINTER(ct.POINTER(ct.c_void_p)))[0]
        proto = ct.WINFUNCTYPE(ct.c_long, ct.c_void_p, *tipos)
        return proto(tabela[indice])

    def _soltar(self, ptr) -> None:
        if ptr:
            self._metodo(ptr, 2)(ptr)

    def volume(self) -> float | None:
        """Volume mestre do dispositivo de saída padrão, de 0 a 1."""
        ct = self._ct
        enumerador = ct.c_void_p()
        dispositivo = ct.c_void_p()
        ponto = ct.c_void_p()
        try:
            clsid = self._guid("{BCDE0395-E52F-467C-8E3D-C4579291692E}")
            iid_enum = self._guid("{A95664D2-9614-4F35-A746-DE8DB63617E6}")
            iid_vol = self._guid("{5CDF2C82-841E-4546-9722-0CF74078229A}")
            if self._ole.CoCreateInstance(ct.byref(clsid), None, CLSCTX_ALL, ct.byref(iid_enum),
                                          ct.byref(enumerador)) != 0:
                return None
            if self._metodo(enumerador, ENUM_GET_DEFAULT, ct.c_int, ct.c_int, ct.POINTER(ct.c_void_p))(
                    enumerador, E_RENDER, E_CONSOLE, ct.byref(dispositivo)) != 0:
                return None
            if self._metodo(dispositivo, DEVICE_ACTIVATE, ct.c_void_p, ct.c_uint32, ct.c_void_p,
                            ct.POINTER(ct.c_void_p))(dispositivo, ct.byref(iid_vol), CLSCTX_ALL, None,
                                                     ct.byref(ponto)) != 0:
                return None
            nivel = ct.c_float()
            if self._metodo(ponto, VOL_GET_SCALAR, ct.POINTER(ct.c_float))(ponto, ct.byref(nivel)) != 0:
                return None
            return max(0.0, min(1.0, float(nivel.value)))
        except (OSError, ValueError, AttributeError):
            return None
        finally:
            for p in (ponto, dispositivo, enumerador):
                try:
                    self._soltar(p)
                except OSError:
                    pass

    def ler(self) -> Leitura:
        return Leitura(self.volume(), self.caps_lock(), self.copias())
