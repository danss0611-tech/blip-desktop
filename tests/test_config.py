import os
import json

from blip_desktop.config import Config, carregar_config, salvar_config


def test_config_roundtrip(tmp_path):
    caminho = str(tmp_path / "sub" / "config.json")
    salvar_config(caminho, Config(silenciado=True, frequencia="muito"))
    assert carregar_config(caminho) == Config(True, "muito")


def test_config_ausente_usa_padrao(tmp_path):
    assert carregar_config(str(tmp_path / "nada.json")) == Config()


def test_config_json_invalido_usa_padrao(tmp_path):
    p = tmp_path / "c.json"
    p.write_text("{quebrado", encoding="utf-8")
    assert carregar_config(str(p)) == Config()


def test_config_frequencia_desconhecida_vira_normal(tmp_path):
    p = tmp_path / "c.json"
    p.write_text('{"silenciado": false, "frequencia": "absurda"}', encoding="utf-8")
    assert carregar_config(str(p)).frequencia == "normal"


def test_config_antiga_ganha_padroes(tmp_path):
    p = tmp_path / "c.json"
    p.write_text('{"silenciado": true, "frequencia": "muito"}', encoding="utf-8")
    assert carregar_config(str(p)) == Config(True, "muito", "medio", "normal")


def test_config_lixo(tmp_path):
    p = tmp_path / "c.json"
    for lixo in ("[1, 2]", "42", "null", '"texto"',
                 '{"silenciado": "sim", "frequencia": 3, "tamanho": "gigante", "agitacao": null}'):
        p.write_text(lixo, encoding="utf-8")
        assert carregar_config(str(p)) == Config(), lixo


def test_config_campos_novos_roundtrip(tmp_path):
    caminho = str(tmp_path / "config.json")
    cfg = Config(silenciado=False, frequencia="pouco", tamanho="grande", agitacao="agitado")
    salvar_config(caminho, cfg)
    assert carregar_config(caminho) == cfg


def test_tamanhos_e_agitacoes():
    from blip_desktop.config import AGITACOES, TAMANHOS
    assert TAMANHOS == {"pequeno": 48, "medio": 64, "grande": 88}
    assert AGITACOES == ("calmo", "normal", "agitado")


def test_rotina_guarda_e_ignora_lixo(tmp_path):
    caminho = str(tmp_path / "c.json")
    salvar_config(caminho, Config(rotina={"rot_manha": 739000}))
    assert carregar_config(caminho).rotina == {"rot_manha": 739000}
    (tmp_path / "c.json").write_text('{"rotina": {"a": 1, "b": "x", "c": true, "d": null}}', encoding="utf-8")
    assert carregar_config(caminho).rotina == {"a": 1}
    (tmp_path / "c.json").write_text('{"rotina": [1, 2]}', encoding="utf-8")
    assert carregar_config(caminho).rotina == {}


def test_chapeus_roundtrip(tmp_path):
    caminho = str(tmp_path / "c.json")
    cfg = Config(memoria={"dias": 3}, chapeus=["touca", "cartola"], chapeu_dono="touca",
                 chapeu_cabeca="touca", chapeu_cabeca_dia=740000, pendentes=["coroa"])
    salvar_config(caminho, cfg)
    assert carregar_config(caminho) == cfg


def test_chapeus_lixo(tmp_path):
    p = tmp_path / "c.json"
    p.write_text('{"memoria": {"dias": "x", "arremessos": 2, "q": 1}, "chapeus": ["touca", 3, "Mau", "touca"],'
                 ' "chapeu_dono": "a-b", "chapeu_cabeca": 7, "chapeu_cabeca_dia": true, "pendentes": "coroa"}',
                 encoding="utf-8")
    c = carregar_config(str(p))
    assert c.memoria == {"arremessos": 2}
    assert c.chapeus == ["touca"]                 # sem lixo e sem repetido
    assert (c.chapeu_dono, c.chapeu_cabeca, c.chapeu_cabeca_dia, c.pendentes) == ("", "", 0, [])


def test_salvar_e_atomico_sem_tmp(tmp_path):
    caminho = str(tmp_path / "config.json")
    salvar_config(caminho, Config(chapeus=["touca"]))
    assert os.listdir(tmp_path) == ["config.json"]
    assert carregar_config(caminho).chapeus == ["touca"]


def test_salvar_que_falha_no_meio_deixa_o_antigo_intacto(tmp_path, monkeypatch):
    import json
    import pytest
    caminho = str(tmp_path / "config.json")
    salvar_config(caminho, Config(chapeus=["touca", "coroa"]))

    def quebra(obj, f, *a, **k):
        f.write('{"chapeus": ["to')                # escreveu metade e o PC desligou
        raise OSError("disco cheio")
    monkeypatch.setattr(json, "dump", quebra)
    with pytest.raises(OSError):
        salvar_config(caminho, Config(chapeus=[]))
    monkeypatch.undo()
    assert carregar_config(caminho).chapeus == ["touca", "coroa"]
    assert os.listdir(tmp_path) == ["config.json"]


def test_salvar_guarda_copia_do_anterior(tmp_path):
    caminho = str(tmp_path / "config.json")
    salvar_config(caminho, Config(chapeus=["touca"]))
    salvar_config(caminho, Config(chapeus=["touca", "coroa"]))
    assert sorted(os.listdir(tmp_path)) == ["config.bak.json", "config.json"]
    assert carregar_config(str(tmp_path / "config.bak.json")).chapeus == ["touca"]


def test_config_corrompida_volta_pela_copia(tmp_path):
    caminho = str(tmp_path / "config.json")
    salvar_config(caminho, Config(chapeus=["touca"]))
    salvar_config(caminho, Config(chapeus=["touca", "coroa"]))
    with open(caminho, "w", encoding="utf-8") as f:
        f.write('{"chapeus": ["to')                     # corrompeu
    assert carregar_config(caminho).chapeus == ["touca"]


def test_config_corrompida_nao_apaga_a_copia_boa(tmp_path):
    caminho = str(tmp_path / "config.json")
    salvar_config(caminho, Config(chapeus=["touca"]))
    salvar_config(caminho, Config(chapeus=["coroa"]))
    with open(caminho, "w", encoding="utf-8") as f:
        f.write("lixo")
    salvar_config(caminho, Config(chapeus=["coroa"]))   # gravou por cima do estragado
    assert carregar_config(str(tmp_path / "config.bak.json")).chapeus == ["touca"]


def test_sem_config_nem_copia_usa_padrao(tmp_path):
    assert carregar_config(str(tmp_path / "config.json")) == Config()


def test_rede_vem_desligada_e_guarda_a_escolha(tmp_path):
    caminho = str(tmp_path / "config.json")
    assert Config().rede_ligada is False
    salvar_config(caminho, Config(rede_ligada=True))
    assert carregar_config(caminho).rede_ligada is True
    with open(caminho, "w", encoding="utf-8") as f:
        f.write('{"rede_ligada": "sim"}')
    assert carregar_config(caminho).rede_ligada is False


def test_ler_spotify_vem_desligado(tmp_path):
    caminho = str(tmp_path / "config.json")
    assert Config().ler_spotify is False
    salvar_config(caminho, Config(ler_spotify=True))
    assert carregar_config(caminho).ler_spotify is True


def test_bloqueados_guarda_ids_validos(tmp_path):
    caminho = str(tmp_path / "config.json")
    assert Config().bloqueados == []
    with open(caminho, "w", encoding="utf-8") as f:
        f.write('{"bloqueados": ["abcdef1234", "abcdef1234", "x", 5, "../../etc"]}')
    assert carregar_config(caminho).bloqueados == ["abcdef1234"]


def test_tema_do_balao_vem_automatico_e_confere(tmp_path):
    assert Config().tema_balao == "auto"
    p = tmp_path / "c.json"
    salvar_config(str(p), Config(tema_balao="claro"))
    assert carregar_config(str(p)).tema_balao == "claro"
    p.write_text('{"tema_balao": "roxo"}', encoding="utf-8")
    assert carregar_config(str(p)).tema_balao == "auto"


def test_entradas_guarda_e_ignora_lixo(tmp_path):
    """O histórico das entradas (entradas.py) vai e volta; lixo vira o padrão."""
    from blip_desktop.entradas import normalizar
    caminho = str(tmp_path / "c.json")
    d = normalizar({"hist": [["subir", 739000], ["fininho", 739001]], "ultima": 12.5,
                    "vistas": {"fininho": 739001}, "hoje": [739001, 1], "especiais": ["fininho"]})
    salvar_config(caminho, Config(entradas=d))
    assert carregar_config(caminho).entradas == d
    (tmp_path / "c.json").write_text('{"entradas": [1, 2]}', encoding="utf-8")
    assert carregar_config(caminho).entradas == {}
    (tmp_path / "c.json").write_text('{"entradas": {"hist": [["x", "y"]], "ultima": -3}}',
                                     encoding="utf-8")
    assert carregar_config(caminho).entradas == {}
    assert Config().entradas == {}                   # config nova: o Entradas começa do zero


def test_procurar_versao_desligado_para_quem_instala_e_ligado_para_quem_ja_usa(tmp_path):
    novo = carregar_config(str(tmp_path / "nada.json"))
    assert novo.procurar_versao is False
    antigo = tmp_path / "antigo.json"
    antigo.write_text(json.dumps({"primeira_vez_feita": True}), encoding="utf-8")
    assert carregar_config(str(antigo)).procurar_versao is True
    meio = tmp_path / "meio.json"
    meio.write_text(json.dumps({"primeira_vez_feita": False}), encoding="utf-8")
    assert carregar_config(str(meio)).procurar_versao is False
    escolhido = tmp_path / "esc.json"
    escolhido.write_text(json.dumps({"primeira_vez_feita": True, "procurar_versao": False}), encoding="utf-8")
    assert carregar_config(str(escolhido)).procurar_versao is False


def test_dia_instalado(tmp_path):
    from blip_desktop.config import carregar_config
    for valor, esperado in ((739000, 739000), (-3, 0), ("x", 0), (True, 0), (None, 0)):
        p = tmp_path / f"c{esperado}{type(valor).__name__}.json"
        p.write_text(json.dumps({"dia_instalado": valor}), encoding="utf-8")
        assert carregar_config(str(p)).dia_instalado == esperado
