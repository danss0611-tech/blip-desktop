import os
import random

from blip_desktop.falas import FALAS_EMBUTIDAS, Fala, Sorteador, carregar_falas, _parse

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BANCO = os.path.join(RAIZ, "blip_banco_de_falas.md")


def md(*blocos):
    return "\n".join(f"### {id_} — {rar}\n\n```text\n{texto}\n```\n" for id_, rar, texto in blocos)


def test_remove_tags_e_pausas():
    f = _parse(md(("PAPO-01", "COMUM", "Oi.|\n[feliz]Tudo bem?\n[som:bip]")))
    assert f[0].linhas == ["Oi.", "Tudo bem?"]


def test_pensamento_perde_til_e_fica_em_linha_propria():
    f = _parse(md(("PAPO-01", "COMUM", "Certo. ~assim~")))
    assert f[0].linhas == ["Certo.", "assim"]


def test_descarta_placeholders():
    f = _parse(md(("PAPO-01", "COMUM", "Você tem {n} coisas."), ("PAPO-02", "COMUM", "Oi.")))
    assert [x.id for x in f] == ["PAPO-02"]


def test_so_le_papo_e_oi():
    f = _parse(md(("SUB-01", "COMUM", "x"), ("OI-02", "COMUM", "a"), ("PAPO-03", "RARA", "b")))
    assert [x.id for x in f] == ["OI-02", "PAPO-03"]
    assert f[1].raridade == "RARA"


def test_arquivo_ausente_usa_embutidas():
    assert carregar_falas("nao_existe.md") == FALAS_EMBUTIDAS
    assert carregar_falas(None) == FALAS_EMBUTIDAS


def test_banco_real_carrega():
    falas = carregar_falas(BANCO)
    assert len(falas) >= 10
    for f in falas:
        for linha in f.linhas:
            assert not any(c in linha for c in "[{|~")


def test_sorteador_so_usa_comum():
    falas = [Fala("A", "COMUM", ["a"]), Fala("B", "RARA", ["b"]), Fala("C", "ÚNICA", ["c"])]
    s = Sorteador(falas, rng=random.Random(1))
    assert {s.proxima().id for _ in range(20)} == {"A"}


def test_sorteador_nao_repete_nas_ultimas_n():
    falas = [Fala(str(i), "COMUM", ["x"]) for i in range(4)]
    s = Sorteador(falas, memoria=3, rng=random.Random(2))
    ids = [s.proxima().id for _ in range(20)]
    for i in range(3, len(ids)):
        assert ids[i] not in ids[i - 3:i]


def test_sorteador_lista_vazia_devolve_none():
    assert Sorteador([]).proxima() is None
