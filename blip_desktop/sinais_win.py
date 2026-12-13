"""Leitura de sinais do Windows para as ocasiões: volume mestre, Caps Lock, número de
sequência da área de transferência e se o Spotify está tocando.

Só lê, e só o mínimo: o volume é o nível (0..1) do dispositivo de saída padrão; o Caps Lock é
o estado da luz; da área de transferência vem só um contador que sobe a cada cópia (o
conteúdo nunca é aberto); do Spotify, só se a janela dele tem " - " no título (é assim que
ele mostra a música tocando; o título é comparado e esquecido na hora). Sem dependências além do ctypes (a API de áudio é chamada pela
tabela de métodos do COM). Tudo que falhar vira None: o Blip só não reage àquilo.

Para o recolhimento (reunião): se **algum** programa usa o microfone ou a câmera agora (o
registro de "quem usou" do próprio Windows: só os horários de início e fim, nada é gravado
nem escutado; o nome do programa é passado e esquecido) e o estado de avisos do Windows
(apresentação, "Não incomodar"/horário silencioso).

Para o balão: se o Windows está no tema claro de aplicativos (um valor do registro, lido
devagar pelo app, nunca por quadro).
"""
from __future__ import annotations

import os
import sys
import time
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
    spotify: bool | None = None          # o Spotify está tocando (None = não deu para ler)
    microfone: bool | None = None        # algum programa usando o microfone agora
    camera: bool | None = None           # algum programa usando a câmera agora
    aviso: str | None = None             # estado de avisos do Windows (ver AVISOS)
    ocioso: float | None = None          # segundos desde a última tecla/mouse (nunca qual tecla)
    bateria: bool | None = None          # notebook fora da tomada


CONSENTIMENTO = r"Software\Microsoft\Windows\CurrentVersion\CapabilityAccessManager\ConsentStore"
# SHQueryUserNotificationState -> nome que o recolhimento entende
AVISOS = {1: "ausente", 2: "tela_cheia", 3: "tela_cheia", 4: "apresentacao", 5: "livre",
          6: "nao_incomodar", 7: "livre"}


def aviso_do_estado(estado: int) -> str | None:
    return AVISOS.get(estado)


PERSONALIZE = r"Software\Microsoft\Windows\CurrentVersion\Themes\Personalize"


def ler_tema_claro(winreg) -> bool | None:
    """AppsUseLightTheme (1 = claro), e só esse valor. Falhou ou estranho: None."""
    try:
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, PERSONALIZE) as k:
            v = winreg.QueryValueEx(k, "AppsUseLightTheme")[0]
    except OSError:
        return None
    return bool(v) if isinstance(v, int) and v in (0, 1) else None


USO_MAX = 12 * 3600 * 10**7     # FILETIME (100 ns): "usando" há mais de 12 h é registro velho
FILETIME_1970 = 116444736000000000


def agora_filetime() -> int:
    return FILETIME_1970 + int(time.time() * 10**7)


def em_uso(horarios, agora: int | None = None) -> bool:
    """(início, fim) de cada programa no registro: está usando agora quem começou e ainda
    não terminou (fim 0). Com `agora`, quem "começou" há mais de 12 h e nunca terminou é
    lixo do Windows (o programa fechou sem avisar), não reunião."""
    return any(ini and not fim and (agora is None or agora - ini < USO_MAX)
               for ini, fim in horarios)


def _horarios(winreg, raiz, caminho: str, existe=os.path.exists, solto: bool = False):
    """Os (LastUsedTimeStart, LastUsedTimeStop) das subchaves, entrando em NonPackaged. Lá
    o nome da chave é o caminho do programa (com # no lugar de \\): programa que não existe
    mais (versão velha que se atualizou para outra pasta) fica de fora."""
    with winreg.OpenKey(raiz, caminho) as k:
        n = winreg.QueryInfoKey(k)[0]
        for i in range(n):
            nome = winreg.EnumKey(k, i)
            sub = caminho + "\\" + nome
            if nome == "NonPackaged":
                yield from _horarios(winreg, raiz, sub, existe, True)
                continue
            try:
                with winreg.OpenKey(raiz, sub) as s:
                    ini = winreg.QueryValueEx(s, "LastUsedTimeStart")[0]
                    fim = winreg.QueryValueEx(s, "LastUsedTimeStop")[0]
            except OSError:
                continue
            if ini and not fim and solto and not existe(nome.replace("#", "\\")):
                continue                                 # só olha o disco de quem diz que está usando
            yield ini, fim


class SinaisWin:
    ler_spotify = False             # título de janela é dado pessoal: só com a opção ligada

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

    # ------------------------------------------------------------ Spotify
    def spotify_tocando(self) -> bool | None:
        """True se alguma janela do spotify.exe mostra música ("Artista - Música"); parado, o
        título é só "Spotify"/"Spotify Premium". Sem Spotify aberto: False."""
        ct, wt, u32 = self._ct, self._wt, self._u32
        k32 = ct.windll.kernel32
        achou = [False]
        pids: dict[int, bool] = {}

        def eh_spotify(pid: int) -> bool:
            if pid not in pids:
                nome = ""
                ph = k32.OpenProcess(0x1000, False, pid)        # PROCESS_QUERY_LIMITED_INFORMATION
                if ph:
                    try:
                        buf, n = ct.create_unicode_buffer(520), wt.DWORD(520)
                        if k32.QueryFullProcessImageNameW(ph, 0, buf, ct.byref(n)):
                            nome = buf.value.replace("/", "\\").rsplit("\\", 1)[-1].lower()
                    finally:
                        k32.CloseHandle(ph)
                pids[pid] = nome == "spotify.exe"
            return pids[pid]

        def cada(h, _):
            if not u32.IsWindowVisible(h):
                return True
            n = u32.GetWindowTextLengthW(h)
            if n < 4:
                return True
            buf = ct.create_unicode_buffer(n + 1)
            u32.GetWindowTextW(h, buf, n + 1)
            if " - " not in buf.value:
                return True
            pid = wt.DWORD(0)
            u32.GetWindowThreadProcessId(h, ct.byref(pid))
            if eh_spotify(pid.value):
                achou[0] = True
                return False
            return True

        try:
            proto = ct.WINFUNCTYPE(wt.BOOL, wt.HWND, wt.LPARAM)
            k32.OpenProcess.restype = wt.HANDLE
            k32.OpenProcess.argtypes = (wt.DWORD, wt.BOOL, wt.DWORD)
            k32.CloseHandle.argtypes = (wt.HANDLE,)
            k32.QueryFullProcessImageNameW.argtypes = (wt.HANDLE, wt.DWORD, wt.LPWSTR,
                                                       ct.POINTER(wt.DWORD))
            u32.EnumWindows(proto(cada), 0)
        except (OSError, ValueError, AttributeError):
            return None
        return achou[0]

    # ------------------------------------------------------------ reunião
    def usando(self, recurso: str) -> bool | None:
        """`recurso`: "microphone" ou "webcam"."""
        import winreg
        try:
            return em_uso(_horarios(winreg, winreg.HKEY_CURRENT_USER, CONSENTIMENTO + "\\" + recurso),
                          agora_filetime())
        except OSError:
            return None

    def tema_claro(self) -> bool | None:
        import winreg
        return ler_tema_claro(winreg)

    def aviso(self) -> str | None:
        try:
            estado = self._ct.c_int(0)
            if self._ct.windll.shell32.SHQueryUserNotificationState(self._ct.byref(estado)) != 0:
                return None
            return aviso_do_estado(estado.value)
        except (OSError, AttributeError):
            return None

    def ocioso(self) -> float | None:
        """GetLastInputInfo: só o horário da última entrada, comparado com o relógio."""
        ct, wt = self._ct, self._wt

        class LASTINPUTINFO(ct.Structure):
            _fields_ = [("cbSize", wt.UINT), ("dwTime", wt.DWORD)]
        try:
            info = LASTINPUTINFO(ct.sizeof(LASTINPUTINFO), 0)
            if not self._u32.GetLastInputInfo(ct.byref(info)):
                return None
            agora = ct.windll.kernel32.GetTickCount() & 0xFFFFFFFF
            return ((agora - info.dwTime) & 0xFFFFFFFF) / 1000.0
        except (OSError, AttributeError):
            return None

    def na_bateria(self) -> bool | None:
        ct = self._ct

        class SYSTEM_POWER_STATUS(ct.Structure):
            _fields_ = [("ACLineStatus", ct.c_ubyte), ("BatteryFlag", ct.c_ubyte),
                        ("BatteryLifePercent", ct.c_ubyte), ("SystemStatusFlag", ct.c_ubyte),
                        ("BatteryLifeTime", ct.c_ulong), ("BatteryFullLifeTime", ct.c_ulong)]
        try:
            st = SYSTEM_POWER_STATUS()
            if not ct.windll.kernel32.GetSystemPowerStatus(ct.byref(st)):
                return None
            return st.ACLineStatus == 0             # 1 = na tomada, 255 = não sabe (desktop)
        except (OSError, AttributeError):
            return None

    def ler(self) -> Leitura:
        spotify = self.spotify_tocando() if self.ler_spotify else None
        return Leitura(self.volume(), self.caps_lock(), self.copias(), spotify,
                       self.usando("microphone"), self.usando("webcam"), self.aviso(), self.ocioso(),
                       self.na_bateria())
