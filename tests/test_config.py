import os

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
