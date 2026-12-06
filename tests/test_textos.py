import glob
import json
import os
import re

import pytest

from blip_desktop import textos

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


@pytest.fixture(autouse=True)
def _pt():
    textos.definir_idioma("pt-BR")
    yield
    textos.definir_idioma("pt-BR")


def test_texto_simples_e_com_valor():
    assert textos.t("bandeja.sair") == "Sair"
    assert "Ana" in textos.t("form.papel_de", nome="Ana")


def test_chave_que_falta_aparece_como_chave():
    assert textos.t("nao.existe") == "nao.existe"


def test_valor_que_falta_nao_quebra():
    assert "{nome}" in textos.t("form.papel_de")


def test_idioma_desconhecido_cai_no_portugues():
    textos.definir_idioma("xx")
    assert textos.t("bandeja.sair") == "Sair"


def test_idioma_parcial_completa_com_portugues(tmp_path, monkeypatch):
    (tmp_path / "pt-BR.json").write_text(json.dumps({"a": "um", "b": "dois"}), encoding="utf-8")
    (tmp_path / "en.json").write_text(json.dumps({"a": "one"}), encoding="utf-8")
    monkeypatch.setattr(textos, "PASTA", str(tmp_path))
    textos.definir_idioma("en")
    assert (textos.t("a"), textos.t("b")) == ("one", "dois")
    assert textos.idiomas() == ["en", "pt-BR"]


def test_toda_chave_usada_no_codigo_existe():
    tabela = json.load(open(os.path.join(textos.PASTA, "pt-BR.json"), encoding="utf-8"))
    usadas = set()
    for p in glob.glob(os.path.join(RAIZ, "blip_desktop", "*.py")):
        usadas |= set(re.findall(r'\bt\("([a-z_.0-9]+)"', open(p, encoding="utf-8").read()))
    assert usadas, "nenhum t(...) encontrado"
    assert sorted(usadas - set(tabela)) == []


def _chaves_montadas():
    """Chaves que o código monta a partir da tabela de opções (texto.valor, secao, idioma)."""
    from blip_desktop import opcoes
    ks = {f"opcoes.secao.{s}" for s in opcoes.SECOES} | {f"idioma.{i}" for i in textos.idiomas()}
    for o in opcoes.OPCOES:
        if o.escolhas and o.campo != "idioma":
            ks |= {f"{o.texto}.{v}" for v in o.escolhas}
    return ks


def test_chaves_montadas_existem():
    tabela = json.load(open(os.path.join(textos.PASTA, "pt-BR.json"), encoding="utf-8"))
    assert sorted(_chaves_montadas() - set(tabela)) == []


def test_tabela_sem_chave_sobrando():
    tabela = json.load(open(os.path.join(textos.PASTA, "pt-BR.json"), encoding="utf-8"))
    codigo = "".join(open(p, encoding="utf-8").read()
                     for p in glob.glob(os.path.join(RAIZ, "blip_desktop", "*.py")))
    montadas = _chaves_montadas()
    assert sorted(k for k in tabela if f'"{k}"' not in codigo and not k.startswith("_")
                  and k not in montadas) == []
