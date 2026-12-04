import hashlib
import io
import json

from blip_desktop import __version__
from blip_desktop.atualizacao import Release, ler_release, procurar, versao_tupla


def test_versao_do_pacote():
    assert versao_tupla(__version__) is not None


def test_versao_tupla():
    assert versao_tupla("1.2.3") == (1, 2, 3)
    assert versao_tupla("v10.0.1") == (10, 0, 1)
    for ruim in ("", "1.2", "1.2.3-beta", "x.y.z", None, 3):
        assert versao_tupla(ruim) is None


def _json(tag="v1.1.0", body="Coisas.\n\nsha256: " + "ab" * 32, assets=None):
    if assets is None:
        assets = [{"name": "BlipSetup-1.1.0.exe", "browser_download_url": "https://x/BlipSetup-1.1.0.exe",
                   "size": 123}]
    return {"tag_name": tag, "body": body, "assets": assets}


def test_ler_release_nova():
    r = ler_release(_json(), "1.0.0")
    assert r == Release("1.1.0", "https://x/BlipSetup-1.1.0.exe", 123, "ab" * 32)


def test_ler_release_sha_maiusculo_vira_minusculo():
    r = ler_release(_json(body="sha256: " + "AB" * 32), "1.0.0")
    assert r.sha256 == "ab" * 32


def test_ler_release_nao_maior_ou_incompleta():
    assert ler_release(_json(tag="v1.0.0"), "1.0.0") is None
    assert ler_release(_json(tag="v0.9.0"), "1.0.0") is None
    assert ler_release(_json(body="sem hash"), "1.0.0") is None
    assert ler_release(_json(body=None), "1.0.0") is None
    assert ler_release(_json(assets=[]), "1.0.0") is None
    assert ler_release(_json(assets=[{"name": "outra.zip", "browser_download_url": "u", "size": 1}]), "1.0.0") is None
    assert ler_release(_json(assets=[{"name": "BlipSetup-1.1.0.exe", "size": "x"}]), "1.0.0") is None
    assert ler_release(_json(tag="banana"), "1.0.0") is None
    assert ler_release([], "1.0.0") is None


def test_procurar_engole_erros():
    def explode(*a, **k):
        raise OSError("sem rede")
    assert procurar("1.0.0", abrir=explode) is None
    assert procurar("1.0.0", abrir=lambda req, timeout: io.BytesIO(b"<html>")) is None


def test_procurar_manda_user_agent_e_le_json():
    visto = {}

    def falso(req, timeout):
        visto["ua"], visto["t"] = req.get_header("User-agent"), timeout
        return io.BytesIO(json.dumps(_json()).encode())
    assert procurar("1.0.0", abrir=falso).versao == "1.1.0"
    assert visto == {"ua": "BlipDesktop/1.0.0", "t": 10}
