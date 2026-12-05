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
    assert {"papo", "abrir", "insistente", "noite"} <= usados
    for g in usados:
        assert por(falas, g), g


def test_gatilhos_montados_no_codigo_tem_fala(falas):
    """Os que o código monta com f-string (o grep de cima não vê)."""
    from blip_desktop.chapeus import CHAPEUS
    from blip_desktop.datas import DATAS
    from blip_desktop.memoria import MARCOS
    gatilhos = ([f"chapeu_novo_{c.id}" for c in CHAPEUS] + [f"chapeu_data_{d.chapeu}" for d in DATAS]
                + [f"memoria_{n}" for n in MARCOS] + ["chapeu_troca"]
                + [f"pista_{c.id}" for c in CHAPEUS])
    for g in gatilhos:
        assert por(falas, g), g
    for n in MARCOS:
        assert all("{quantos}" in f.texto for f in por(falas, f"memoria_{n}")), n


def test_quantidades(falas):
    assert len(por(falas, "papo")) >= 30
    assert len(por(falas, "pensamento")) >= 12
    assert len(por(falas, "abrir")) >= 5 and len(por(falas, "noite")) >= 7   # 40% das sozinhas à noite
    assert len(por(falas, "sonho")) >= 6 and len(por(falas, "carinho")) >= 6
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
    assert [(f.gatilho, f.texto) for f in carregar_falas(str(md))] == [("papo", "Oi.")]


def test_bloco_sem_fechar_nao_engole_a_secao_seguinte(tmp_path):
    md = tmp_path / "f.md"                               # esqueceram a ``` do último bloco de papo
    md.write_text("## papo\n\n```text\nOi.\n\n## dormir\n\n```text\nZz.\n```\n", encoding="utf-8")
    assert [(f.gatilho, f.texto) for f in carregar_falas(str(md))] == [("papo", "Oi."), ("dormir", "Zz.")]
    md.write_text("## papo\n\n```text\nA\n\n```text\nB\n```\n\n### RARA\n\n```text\nC\n\n## oi\n", encoding="utf-8")
    assert [(f.gatilho, f.raridade, f.texto) for f in carregar_falas(str(md))] == [
        ("papo", "COMUM", "A"), ("papo", "COMUM", "B"), ("papo", "RARA", "C")]


def test_gatilho_com_maiuscula_vale(tmp_path):
    md = tmp_path / "f.md"
    md.write_text("## Papo\n\n```text\nOi.\n```\n\n## NOITE (22h)\n\n```text\nZz.\n```\n", encoding="utf-8")
    assert [(f.id, f.gatilho) for f in carregar_falas(str(md))] == [("papo-1", "papo"), ("noite-1", "noite")]


def test_todo_gatilho_tem_variedade(falas):
    """Cada gatilho tem pelo menos 6 falas (o insistente tem 4, ditas em ordem; o spotify é a
    fala única que foi pedida assim)."""
    for g in {f.gatilho for f in falas} - {"insistente", "spotify"}:
        assert len(por(falas, g)) >= 6, g


def test_numeros_do_banco_sao_validos(falas):
    for f in falas:
        for a, b in re.findall(r"\{(\d+)-(\d+)\}", f.texto):
            assert int(a) <= int(b), f.texto


def test_cabecalho_lista_as_caras_que_existem():
    from blip_desktop.reacoes import _TABELA
    cab = open(FALAS, encoding="utf-8").read().split("\n## ", 1)[0]
    m = re.search(r"Caras que existem[^:]*:(.*?)\n\n", cab, re.S)
    assert m, "o cabeçalho lista as caras"
    assert sorted(re.findall(r"`(\w+)`", m.group(1))) == sorted(_TABELA)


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


def test_arquivo_salvo_em_ansi_abre(tmp_path):
    md = tmp_path / "f.md"                               # Bloco de Notas, "Salvar como" ANSI
    md.write_bytes("## papo\n\n```text\nNão sou fofo.|\nÉ diferente.\n```\n".encode("cp1252"))
    assert [(f.gatilho, f.texto) for f in carregar_falas(str(md))] == [("papo", "Não sou fofo.|\nÉ diferente.")]
    md.write_bytes(b"## papo\n\n```text\nN\x81o \xe9 \x8d.\n```\n")       # nem cp1252: abre assim mesmo
    assert [f.gatilho for f in carregar_falas(str(md))] == ["papo"]


def test_arquivo_faltando_usa_embutidas():
    assert carregar_falas(os.path.join(RAIZ, "nao_existe.md")) == list(FALAS_EMBUTIDAS)


def test_numero_sorteado_a_cada_vez(tmp_path):
    md = tmp_path / "f.md"
    md.write_text("## jogado\n\n```text\nMuito bom.|\nNota {2-6}.\n```\n", encoding="utf-8")
    falas = carregar_falas(str(md))
    assert [f.texto for f in falas] == ["Muito bom.|\nNota {2-6}."]
    b = Banco(falas, random.Random(3), memoria=0)
    notas = {int(re.search(r"Nota (\d+)\.", b.sortear("jogado").texto).group(1)) for _ in range(60)}
    assert notas == {2, 3, 4, 5, 6}
    assert b.sortear("jogado").id == "jogado-1"


def test_numero_tambem_em_ordem():
    b = Banco([Fala("I-0", "insistente", "COMUM", "Clique {7-7}.")], random.Random(1))
    assert b.em_ordem("insistente", 0).texto == "Clique 7."


def test_chave_que_nao_e_numero_continua_ignorada(tmp_path):
    md = tmp_path / "f.md"
    md.write_text("## papo\n\n```text\nOi, {fulano}.\n```\n\n```text\nOi.\n```\n", encoding="utf-8")
    assert [f.texto for f in carregar_falas(str(md))] == ["Oi."]


def test_variaveis_de_rede_ficam_no_texto(tmp_path):
    md = tmp_path / "f.md"
    md.write_text("## rede\n\n```text\n{nome}, {nomes}, {quantos}, {eu}.\n```\n", encoding="utf-8")
    assert [f.texto for f in carregar_falas(str(md))] == ["{nome}, {nomes}, {quantos}, {eu}."]
