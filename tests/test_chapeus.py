from blip_desktop.chapeus import CHAPEUS, conferir_id, conhecido, id_do_menu, menu_de


def test_primeiro_lote():
    assert [c.id for c in CHAPEUS] == ["gorro_natal", "cone_ano_novo", "bone_cutuque", "touca", "coroa"]


def test_conferir_id():
    assert conferir_id("cartola") == "cartola"          # desconhecido mas bem formado
    for lixo in ("", "Gorro", "a" * 25, "x-y", None, 3, "chapéu"):
        assert conferir_id(lixo) == ""
    assert conhecido("touca") and not conhecido("cartola")


def test_nome_no_menu():
    assert menu_de("touca") == "chapeu:touca"
    assert id_do_menu("chapeu:touca") == "touca"
    assert id_do_menu("bola") is None
