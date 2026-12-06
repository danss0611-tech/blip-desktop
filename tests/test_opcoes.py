from blip_desktop import opcoes
from blip_desktop.config import Config, carregar_config, salvar_config


def test_toda_opcao_e_campo_da_config():
    campos = set(Config.__dataclass_fields__)
    assert {o.campo for o in opcoes.OPCOES} <= campos


def test_mudar_valido_e_invalido():
    cfg = Config()
    assert opcoes.mudar(cfg, "frequencia", "muito") and cfg.frequencia == "muito"
    assert not opcoes.mudar(cfg, "frequencia", "muito")             # já era
    assert not opcoes.mudar(cfg, "frequencia", "berrando") and cfg.frequencia == "muito"
    assert not opcoes.mudar(cfg, "rede_ligada", "sim") and cfg.rede_ligada is False
    assert opcoes.mudar(cfg, "rede_ligada", True) and cfg.rede_ligada is True
    assert not opcoes.mudar(cfg, "nao_existe", 1)


def test_padroes_do_escritorio():
    cfg = Config()
    assert cfg.reuniao and cfg.atalho and cfg.economia and cfg.ler_programa
    assert not cfg.rede_ligada and not cfg.ler_spotify and not cfg.primeira_vez_feita
    assert cfg.idioma == "pt-BR"


def test_campos_novos_guardam_e_conferem(tmp_path):
    caminho = str(tmp_path / "c.json")
    salvar_config(caminho, Config(reuniao=False, atalho=False, economia=False, ler_programa=False,
                                  primeira_vez_feita=True, idioma="en"))
    c = carregar_config(caminho)
    assert (c.reuniao, c.atalho, c.economia, c.ler_programa, c.primeira_vez_feita, c.idioma) == \
        (False, False, False, False, True, "en")
    with open(caminho, "w", encoding="utf-8") as f:
        f.write('{"reuniao": 0, "idioma": "../x"}')
    c = carregar_config(caminho)
    assert c.reuniao is True and c.idioma == "pt-BR"


def test_secoes_na_ordem():
    assert [s for s, _ in opcoes.secoes()] == ["geral", "escritorio", "privacidade"]
