"""A mão segura de verdade (V6): no quadro do meio de cada cena com adereço na mão, a mão
encosta no adereço (ponto de pega) e o adereço continua à vista.

Régua, não juiz: a conferência é a folha das cenas (`ferramentas/folha.py cena ...`).
"""
import os
import random

import pytest
from PySide6.QtGui import QGuiApplication, QImage, QPainter

from blip_desktop.comportamento import Comportamento
from blip_desktop.desenho_aderecos import desenhar_na_mao
from blip_desktop.diretor import Evento
from blip_desktop.falas import Banco, carregar_falas
from blip_desktop.rosto import MAO_R

_app = QGuiApplication.instance() or QGuiApplication([])
RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LADO = 64
ESC = 4                          # mede a 4x para a máscara não depender do serrilhado

CENAS = {"cafe": "CAFE", "lanche": "OCASIAO:rot_almoco", "livro": "LIVRO", "lupa": "LUPA",
         "vassoura": "VASSOURA", "aviao": "AVIAO", "bola": "BOLA", "celular": "PISTA"}


def _segurando(nome, semente=1):
    """(quadro, mão, qual) no quadro do meio em que `nome` está inteiro na mão."""
    evento = CENAS[nome]
    falas = carregar_falas(os.path.join(RAIZ, "falas_desktop.md"))
    comp = Comportamento((0, 0, 1920, 1040), LADO, Banco(falas, random.Random(semente)), random.Random(semente))
    comp.diretor.tick = lambda agora, ctx: None
    for _ in range(600):
        comp.tick(1 / 60, None)
    comp.locutor.calar()
    if evento.startswith("OCASIAO:"):
        from blip_desktop.ocasioes import ROTINA
        comp.ocasiao = next(f.ocasiao for f in ROTINA if f.ocasiao.chave == evento.split(":", 1)[1])
        evento = "OCASIAO"
    assert comp.encenar(Evento[evento])
    vistos = []
    for _ in range(60 * 40):
        comp.animador.no_chao = comp.mundo.estado in ("chao", "janela")
        s = comp.tick(1 / 60, None)
        m = s.mao
        if m is not None and m[0] == nome and m[1].get("escala", 1.0) >= 0.999 and not comp._mao.sumindo:
            vistos.append((s.quadro, (m[0], dict(m[1]), m[2]), comp._mao.qual))
        if comp.diretora.ativa is None:
            break
    assert vistos, nome
    return vistos[len(vistos) // 2]


@pytest.fixture(scope="module")
def quadros():
    return {nome: _segurando(nome) for nome in CENAS}


def _medir(q, mao, qual):
    """(fração de cada mão que o adereço cobre, fração do adereço fora das mãos)."""
    lado = LADO * ESC
    u = lado / 26
    m0, w = lado, 3 * lado
    img = QImage(w, w, QImage.Format.Format_ARGB32)
    img.fill(0)
    p = QPainter(img)
    p.setRenderHint(QPainter.RenderHint.Antialiasing)
    p.translate(m0, m0)
    p.scale(u, u)
    p.translate(0, q.bob)
    desenhar_na_mao(p, *mao)
    p.end()
    maos = {"dir": [q.maos[1]], "esq": [q.maos[0]], "ambas": list(q.maos)}[qual]
    discos = [(m0 + mx * u, m0 + (my + q.bob) * u, MAO_R * u) for mx, my in maos]
    cobre = []
    for cx, cy, r in discos:
        dentro = sob = 0
        for x in range(int(cx - r), int(cx + r) + 1):
            for y in range(int(cy - r), int(cy + r) + 1):
                if (x - cx) ** 2 + (y - cy) ** 2 <= r * r:
                    dentro += 1
                    sob += img.pixelColor(x, y).alpha() > 40
        cobre.append(sob / dentro)
    total = fora = 0
    for x in range(w):
        for y in range(w):
            if img.pixelColor(x, y).alpha() > 40:
                total += 1
                fora += all((x - cx) ** 2 + (y - cy) ** 2 > r * r for cx, cy, r in discos)
    return cobre, fora / max(1, total)


@pytest.mark.parametrize("nome", list(CENAS))
def test_mao_encosta_no_adereco(quadros, nome):
    cobre, _ = _medir(*quadros[nome])
    assert all(c >= 0.30 for c in cobre), (nome, cobre)


@pytest.mark.parametrize("nome", list(CENAS))
def test_adereco_continua_a_vista(quadros, nome):
    """A mão vai por cima do que segura, mas cobre no máximo 40% dele (a bola, pequena, virava
    um anel em volta da mão)."""
    _, fora = _medir(*quadros[nome])
    assert fora >= 0.6, (nome, fora)
