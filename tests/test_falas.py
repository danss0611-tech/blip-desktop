import os
import random

import pytest

from blip_desktop.fala import preparar
from blip_desktop.falas import (
    FALAS_EMBUTIDAS, Banco, Fala, carregar_banco_aparelho, carregar_banco_desktop,
)

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
APARELHO = os.path.join(RAIZ, "blip_banco_de_falas.md")
DESKTOP = os.path.join(RAIZ, "falas_desktop.md")

GATILHOS_DESKTOP = (
    "abrir dormir arrastado jogado tonto pousou_longe hover janela_sentou janela_sumiu "
    "cursor_pegou cursor_escapou flagra chamado voltou bola cafe livro livro_cochilo "
    "vassoura lupa aviao_longe aviao_perto falso_erro glitch"
).split()


@pytest.fixture(scope="module")
def aparelho():
    return carregar_banco_aparelho(APARELHO)


def por(falas, g):
    return [f for f in falas if f.gatilho == g]


def test_banco_real_tem_gatilhos(aparelho):
    assert len(por(aparelho, "papo")) >= 10
    assert len(por(aparelho, "oi")) >= 4
    assert len(por(aparelho, "carinho")) == 3
    ins = por(aparelho, "insistente")
    assert len(ins) == 4 and ins[0].texto.startswith("Já ouvi.")
    assert len(por(aparelho, "easter")) == 1
    assert len(por(aparelho, "sonho")) >= 2
    assert len(por(aparelho, "acordou")) >= 1
    assert len(por(aparelho, "pensamento")) >= 8
    assert len(por(aparelho, "noite")) == 1
    assert len(por(aparelho, "hal")) == 1 and "[hal]" in por(aparelho, "hal")[0].texto
    assert len(por(aparelho, "glitch")) == 1
    assert por(aparelho, "falso_erro")[0].texto.startswith("Brincadeira.")


def test_bloqueadas_ficam_fora(aparelho):
    for f in aparelho:
        assert "BACK" not in f.texto and "bateria acabou" not in f.texto
        assert "{" not in f.texto


def test_texto_mantem_marcacoes(aparelho):
    assert any("|" in f.texto for f in por(aparelho, "papo"))
    assert any("~" in f.texto for f in aparelho)


def test_banco_desktop_real():
    falas = carregar_banco_desktop(DESKTOP)
    for g in GATILHOS_DESKTOP:
        assert len(por(falas, g)) >= 2, g
    for f in falas:
        assert "[" not in preparar(f.texto).letras, f.texto


def test_sortear_nao_repete_16():
    falas = [Fala(f"P-{i}", "papo", "COMUM", f"fala {i}") for i in range(20)]
    b = Banco(falas, random.Random(1))
    ids = [b.sortear("papo").id for _ in range(17)]
    assert len(set(ids[:16])) == 16


def test_rara_uma_vez():
    falas = [Fala("R", "papo", "RARA", "rara"), Fala("C", "papo", "COMUM", "comum")]
    b = Banco(falas, random.Random(1), memoria=0)
    ids = [b.sortear("papo").id for _ in range(30)]
    assert ids.count("R") <= 1


def test_unica_nao_sai_no_sorteio():
    b = Banco([Fala("U", "oi", "ÚNICA", "u"), Fala("C", "oi", "COMUM", "c")], random.Random(1))
    assert all(b.sortear("oi").id == "C" for _ in range(10))


def test_em_ordem():
    falas = [Fala(f"I-{i}", "insistente", "COMUM", str(i)) for i in range(4)]
    b = Banco(falas, random.Random(1))
    assert b.em_ordem("insistente", 2).texto == "2"
    assert b.em_ordem("insistente", 9) is None


def test_arquivo_faltando_usa_embutidas():
    falas = carregar_banco_aparelho(os.path.join(RAIZ, "nao_existe.md"))
    assert falas == list(FALAS_EMBUTIDAS)
    assert carregar_banco_desktop(os.path.join(RAIZ, "nao_existe.md")) == []
