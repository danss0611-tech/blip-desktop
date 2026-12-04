"""A grade de um rabisco: W × H pontos, cada um 0 (vazio) ou 1..N_CORES (as cores da tinta).

Python puro. Guardada (e mandada pela rede) como texto de W·H caracteres '0'..'5', linha por
linha. O que vem de fora passa por `conferir`: qualquer coisa estranha vira um rabisco em branco.
"""
from __future__ import annotations

W, H = 48, 32
N_CORES = 5
VAZIO = "0" * (W * H)
_VALIDOS = frozenset("0123456789"[:N_CORES + 1])


def conferir(p) -> str:
    """O rabisco se é bom; senão, em branco."""
    if isinstance(p, str) and len(p) == W * H and set(p) <= _VALIDOS:
        return p
    return VAZIO


def valor(pontos: str, x: int, y: int) -> int:
    if 0 <= x < W and 0 <= y < H:
        return ord(pontos[y * W + x]) - 48
    return 0


def vazio(pontos: str) -> bool:
    return pontos.count("0") == len(pontos)


def riscar(pontos: str, a: tuple[int, int], b: tuple[int, int], cor: int) -> str:
    """Linha de `a` a `b` (inclusive) na cor `cor` (0 apaga), cortada na grade. Liga pontos
    distantes, para o traço não ter buracos quando o mouse anda rápido."""
    if not isinstance(cor, int) or not 0 <= cor <= N_CORES:
        return pontos
    c = chr(48 + cor)
    grade = list(pontos)
    x0, y0 = int(a[0]), int(a[1])
    x1, y1 = int(b[0]), int(b[1])
    dx, dy = abs(x1 - x0), -abs(y1 - y0)
    sx, sy = (1 if x0 < x1 else -1), (1 if y0 < y1 else -1)
    erro = dx + dy
    while True:
        if 0 <= x0 < W and 0 <= y0 < H:
            grade[y0 * W + x0] = c
        if x0 == x1 and y0 == y1:
            break
        e2 = 2 * erro
        if e2 >= dy:
            erro += dy
            x0 += sx
        if e2 <= dx:
            erro += dx
            y0 += sy
    return "".join(grade)
