"""Canal com o Blip dispositivo (Wi-Fi/BLE). Vazio de propósito nesta etapa."""
from __future__ import annotations

from typing import Callable, Protocol


class Ponte(Protocol):
    def enviar(self, tipo: str, dados: dict) -> None: ...
    def ao_receber(self, callback: Callable[[str, dict], None]) -> None: ...


class PonteNula:
    def enviar(self, tipo: str, dados: dict) -> None:
        pass

    def ao_receber(self, callback: Callable[[str, dict], None]) -> None:
        pass
