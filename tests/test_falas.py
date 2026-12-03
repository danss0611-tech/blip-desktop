import glob
import os
import random
import re

import pytest

from blip_desktop.fala import preparar
from blip_desktop.falas import FALAS_EMBUTIDAS, Banco, Fala, carregar_falas

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FALAS = os.path.join(RAIZ, "falas_desktop.md")

PALAVRAS_DE_APARELHO = ("bateria", "bolso", "aparelh", "módulo", "apert", "liguei", "back")


@pytest.fixture(scope="module")
def falas():
    return carregar_falas(FALAS)


def por(falas, g):
    return [f for f in falas if f.gatilho == g]


def test_nenhuma_fala_de_aparelho(falas):
    for f in falas:
        for p in PALAVRAS_DE_APARELHO:
            assert p not in f.texto.lower(), (p, f.texto)


def test_todo_gatilho_do_codigo_tem_fala(falas):
    fonte = "".join(open(c, encoding="utf-8").read() for c in glob.glob(os.path.join(RAIZ, "blip_desktop", "*.py")))
    usados = set(re.findall(r'(?:dizer|em_ordem|tem)\("(\w+)"', fonte))
    for args in re.findall(r'_talvez_falar\(\w+, ([^\n]+?), \w+\)', fonte):
        usados |= set(re.findall(r'"(\w+)"', args))       # pega os dois de "a" if x else "b"
    assert {"papo", "abrir", "insistente"} <= usados     # o Task 4 acrescenta "noite"
    for g in usados:
        assert por(falas, g), g


def test_quantidades(falas):
    assert len(por(falas, "papo")) >= 30
    assert len(por(falas, "pensamento")) >= 12
    assert len(por(falas, "abrir")) >= 5 and len(por(falas, "noite")) >= 3
    assert len(por(falas, "sonho")) >= 3 and len(por(falas, "carinho")) == 3
    ins = por(falas, "insistente")
    assert len(ins) == 4 and ins[0].texto.startswith("Já ouvi.")
    assert "[hal]" in por(falas, "hal")[0].texto


def test_raridade_pelo_subtitulo(tmp_path):
    md = tmp_path / "f.md"
    md.write_text("## papo\n\n```text\na\n```\n\n### RARA\n\n```text\nb\n```\n\n## oi\n\n```text\nc\n```\n", encoding="utf-8")
    assert [(f.id, f.raridade) for f in carregar_falas(str(md))] == [("papo-1", "COMUM"), ("papo-2", "RARA"), ("oi-1", "COMUM")]


def test_bloco_sem_fechar_nao_derruba(tmp_path):
    md = tmp_path / "f.md"
    md.write_text("## papo\n\n```text\nOi.\n\n## dormir\n", encoding="utf-8")
    assert carregar_falas(str(md))                       # abre; a fala sai torta, nada quebra


def test_texto_mantem_marcacoes(falas):
    assert any("|" in f.texto for f in por(falas, "papo"))
    assert any("~" in f.texto for f in falas)
    for f in falas:                                      # toda [cara] existe (senão fica no texto)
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
    assert carregar_falas(os.path.join(RAIZ, "nao_existe.md")) == list(FALAS_EMBUTIDAS)
