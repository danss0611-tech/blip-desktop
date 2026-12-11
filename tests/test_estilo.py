"""Guia de estilo (docs/estilo-visual.md): contorno único, luz chapada, paleta-mãe.

A varredura do código-fonte segura as regras nos arquivos de desenho de chapéus,
arara e adereços: nada de degradê (fora das exceções nomeadas) e nenhuma largura
de caneta escrita como número solto.
"""
import itertools
import math
import os
import re

import pytest

from blip_desktop import estilo

RAIZ = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "blip_desktop")


# ------------------------------------------------------------------ constantes e paleta
def test_contorno_do_corpo_vem_do_estilo():
    from blip_desktop import corpo
    assert corpo.COR_CONTORNO == estilo.COR_CONTORNO
    assert corpo.CONTORNO_U == estilo.CONTORNO_U
    assert estilo.LINHA == estilo.CONTORNO_U


def test_duas_larguras_so():
    assert 0 < estilo.LINHA_DETALHE < estilo.LINHA


@pytest.mark.parametrize("nome", sorted(estilo.PALETA))
def test_sombra_mais_escura_e_dentro_da_faixa(nome):
    c = estilo.PALETA[nome]
    s = estilo.sombra(c)
    assert all(0 <= v <= 255 and isinstance(v, int) for v in s)
    assert sum(s) < sum(c)
    assert estilo.sombra(c) == s                       # um tom só, sempre o mesmo


def test_sombra_puxa_para_o_azul_escuro():
    """A sombra esfria (mais azul em proporção): o amarelo não vira marrom."""
    for c in estilo.PALETA.values():
        r, g, b = estilo.sombra(c)
        if c[2] < max(c[:2]):
            assert b / (r + g) > c[2] / (c[0] + c[1])


# distância simples em RGB; 45 separa o par mais perto de propósito (coral × rosa, ~52)
# e pega duas cores que só um olho treinado distingue a 64 px
DIST_MIN = 45


def test_paleta_sem_cores_quase_iguais():
    for (na, a), (nb, b) in itertools.combinations(estilo.PALETA.items(), 2):
        assert math.dist(a, b) >= DIST_MIN, f"{na} {a} e {nb} {b} quase iguais: junte as duas"


def test_paleta_tem_o_blip_e_os_acentos():
    for nome in ("ciano", "cinza_azulado", "coral", "amarelo", "azul", "verde", "roxo", "rosa",
                 "papelao", "madeira", "papel"):
        assert nome in estilo.PALETA


@pytest.mark.parametrize("u", [48 / 26, 64 / 26, 96 / 26])
def test_linha_nunca_abaixo_de_1_px(u):
    assert estilo.linha(estilo.LINHA, u) * u >= 1.0 - 1e-9
    assert estilo.linha(estilo.LINHA, 200 / 26) == estilo.LINHA      # grande: a largura do guia


# ------------------------------------------------------------------ varredura do código-fonte
DEGRADE = re.compile(r"\bQ(Linear|Radial|Conical)Gradient\b")
# (arquivo, função) onde um degradê é permitido de propósito
EXCECOES_DEGRADE: set[tuple[str, str]] = set()

# chamada -> posição do argumento da largura
CANETAS = {"QPen": 1, "_caneta": 1, "_contorno": 2, "_traco": 2, "setWidthF": 0}
NUMERO_SOLTO = re.compile(r"(?<![\w.])\d*\.\d+|(?<![\w.])\d+\.(?!\w)")   # 0.3, .5, 2. (int multiplica)


def _funcao_em(texto: str, pos: int) -> str:
    ultimo = "<módulo>"
    for m in re.finditer(r"^def (\w+)", texto, re.M):
        if m.start() > pos:
            break
        ultimo = m.group(1)
    return ultimo


def _argumentos(texto: str, abre: int) -> list[str]:
    """Os argumentos da chamada cujo '(' está em `abre` (respeita parênteses e colchetes)."""
    nivel, atual, args = 0, [], []
    for ch in texto[abre + 1:]:
        if ch in "([{":
            nivel += 1
        elif ch in ")]}":
            if nivel == 0:
                args.append("".join(atual).strip())
                return [a for a in args if a]
            nivel -= 1
        if ch == "," and nivel == 0:
            args.append("".join(atual).strip())
            atual = []
        else:
            atual.append(ch)
    return args


def _ler(arquivo: str) -> str:
    return open(os.path.join(RAIZ, arquivo), encoding="utf-8").read()


def _larguras_soltas(arquivo: str, texto: str | None = None) -> list[str]:
    texto = _ler(arquivo) if texto is None else texto
    ruins = []
    for nome, i in CANETAS.items():
        for m in re.finditer(r"(?<![\w.])" + re.escape(nome) + r"\(", texto):
            if texto[:m.start()].rstrip().endswith("def"):
                continue
            args = _argumentos(texto, m.end() - 1)
            nomeados = [a.split("=", 1)[1] for a in args if re.match(r"(largura|width)\s*=[^=]", a)]
            posicionais = [a for a in args if not re.match(r"\w+\s*=[^=]", a)]
            larg = nomeados or posicionais[i:i + 1]
            for arg in larg:
                if NUMERO_SOLTO.search(arg):
                    linha = texto.count("\n", 0, m.start()) + 1
                    ruins.append(f"{arquivo}:{linha} {_funcao_em(texto, m.start())}: {nome}(... {arg} ...)")
    return ruins


IMPORTS = re.compile(r"^(from\s+\S+\s+)?import\s+(\([^)]*\)|[^\n]*)", re.M)


def _sem_imports(texto: str) -> str:
    """Troca os imports (também os de várias linhas) por linhas em branco: mesma numeração."""
    return IMPORTS.sub(lambda m: "\n" * m.group(0).count("\n"), texto)


def _degrades(arquivo: str, texto: str | None = None) -> list[str]:
    texto = _sem_imports(_ler(arquivo) if texto is None else texto)
    ruins = []
    for m in DEGRADE.finditer(texto):
        func = _funcao_em(texto, m.start())
        if (arquivo, func) not in EXCECOES_DEGRADE:
            linha = texto.count("\n", 0, m.start()) + 1
            ruins.append(f"{arquivo}:{linha} {func}: {m.group(0)}")
    return ruins


CHAPEUS = pytest.mark.xfail(strict=True, reason="chapéus e arara: Task 2")
ADERECOS = pytest.mark.xfail(strict=True, reason="adereços: Task 3")
ARQUIVOS = [pytest.param("desenho_chapeus.py", marks=CHAPEUS),
            pytest.param("desenho_arara.py", marks=CHAPEUS),
            pytest.param("desenho_aderecos.py", marks=ADERECOS)]
# os adereços já não têm degradê: só as larguras esperam a Task 3
ARQUIVOS_DEGRADE = ARQUIVOS[:2] + ["desenho_aderecos.py"]


@pytest.mark.parametrize("arquivo", ARQUIVOS_DEGRADE)
def test_sem_degrade(arquivo):
    ruins = _degrades(arquivo)
    assert not ruins, "degradê fora do guia (luz chapada + um tom de sombra):\n" + "\n".join(ruins)


@pytest.mark.parametrize("arquivo", ARQUIVOS)
def test_so_linha_e_linha_detalhe(arquivo):
    ruins = _larguras_soltas(arquivo)
    assert not ruins, ("largura de caneta solta (use LINHA, LINHA_DETALHE ou uma constante "
                       "nomeada para traço que é a própria forma):\n" + "\n".join(ruins))


def test_varredura_acha_o_que_deve():
    """A régua não pode passar por não enxergar."""
    falso = ("from PySide6.QtGui import (QColor,\n    QLinearGradient)\n\n"
             "def _x(p):\n"
             "    g = QLinearGradient(QPointF(0, 0), QPointF(0, 1))\n"
             "    p.setPen(QPen(_cor(c), 0.35, Qt.PenStyle.SolidLine))\n"
             "    _contorno(p, COR, .2)\n"
             "    _contorno(p, COR, LINHA_DETALHE)\n"
             "    p.setPen(QPen(_cor(c), 2 * LINHA + FIO_L))\n"
             "    p.setPen(QPen(_cor(c), largura))\n"
             "    p.setPen(QPen(QColor(1, 2, 3)))\n"
             "    _caneta(COR, largura=0.6, alfa=0.5)\n"
             "    _caneta(alfa=0.5)\n")
    assert _degrades("falso.py", falso) == ["falso.py:5 _x: QLinearGradient"]
    ruins = _larguras_soltas("falso.py", falso)
    assert len(ruins) == 3 and "0.35" in ruins[0] and "0.6" in ruins[1] and ".2" in ruins[2], ruins
