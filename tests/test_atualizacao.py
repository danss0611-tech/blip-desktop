import hashlib
import io
import json

from blip_desktop import __version__
from blip_desktop.atualizacao import Atualizador, Release, baixar, ler_release, procurar, versao_tupla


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


# ------------------------------------------------------------------ download e agenda
def test_baixar_confere_hash(tmp_path):
    dados = b"x" * 200_000
    rel = Release("1.1.0", "https://x/s.exe", len(dados), hashlib.sha256(dados).hexdigest())
    fr = []
    cam = baixar(rel, str(tmp_path / "up"), abrir=lambda req, timeout: io.BytesIO(dados), progresso=fr.append)
    assert cam == str(tmp_path / "up" / "BlipSetup-1.1.0.exe")
    assert open(cam, "rb").read() == dados
    assert fr[-1] == 1.0 and all(0.0 <= f <= 1.0 for f in fr)


def test_baixar_hash_errado_apaga(tmp_path):
    rel = Release("1.1.0", "https://x/s.exe", 3, "00" * 32)
    assert baixar(rel, str(tmp_path), abrir=lambda req, timeout: io.BytesIO(b"abc")) is None
    assert not list(tmp_path.iterdir())


def test_baixar_tamanho_errado_apaga(tmp_path):
    rel = Release("1.1.0", "https://x/s.exe", 4, hashlib.sha256(b"abc").hexdigest())
    assert baixar(rel, str(tmp_path), abrir=lambda req, timeout: io.BytesIO(b"abc")) is None
    assert not list(tmp_path.iterdir())


def test_baixar_rede_cai_apaga(tmp_path):
    class Quebra(io.BytesIO):
        def read(self, n=-1):
            if self.tell() > 0:
                raise OSError("caiu")
            return super().read(n)
    rel = Release("1.1.0", "https://x/s.exe", 200_000, "00" * 32)
    assert baixar(rel, str(tmp_path), abrir=lambda req, timeout: Quebra(b"x" * 200_000)) is None
    assert not list(tmp_path.iterdir())


def test_agenda_60s_e_4h():
    chamadas = []
    a = Atualizador("1.0.0", "p", procurar=lambda v: chamadas.append(v) or None, iniciar_thread=False)
    a.tick(0.0)
    a.tick(59.0)
    assert chamadas == []
    a.tick(60.0)
    a.tick(61.0)
    assert len(chamadas) == 1
    a.tick(60.0 + 14399)
    assert len(chamadas) == 1
    a.tick(60.0 + 14400)
    assert len(chamadas) == 2


def test_achou_baixa_e_fica_pronto():
    rel = Release("1.1.0", "https://x/s.exe", 1, "x")
    a = Atualizador("1.0.0", "p", procurar=lambda v: rel, baixar=lambda r, p, progresso: "p/s.exe",
                    iniciar_thread=False)
    a.tick(0.0)
    a.tick(60.0)
    assert (a.fase, a.versao, a.caminho) == ("pronto", "1.1.0", "p/s.exe")
    a.tick(60.0 + 14400)                      # pronto: não procura de novo
    assert a.fase == "pronto"


def test_falha_no_download():
    a = Atualizador("1.0.0", "p", procurar=lambda v: Release("1.1.0", "https://x/s.exe", 1, "x"),
                    baixar=lambda r, p, progresso: None, iniciar_thread=False)
    a.tick(0.0)
    a.tick(60.0)
    assert a.consumir_fim() == "falhou" and a.fase == "ociosa" and a.consumir_fim() is None


def test_nada_so_na_procura_manual():
    a = Atualizador("1.0.0", "p", procurar=lambda v: None, iniciar_thread=False)
    a.tick(0.0)
    a.tick(60.0)
    assert a.consumir_fim() is None
    a.procurar_agora()
    assert a.consumir_fim() == "nada"


def test_procura_manual_nao_duplica_quando_ocupado():
    rel = Release("1.1.0", "https://x/s.exe", 1, "x")
    chamadas = []
    a = Atualizador("1.0.0", "p", procurar=lambda v: chamadas.append(v) or rel,
                    baixar=lambda r, p, progresso: "s.exe", iniciar_thread=False)
    a.procurar_agora()
    assert a.fase == "pronto"
    a.procurar_agora()
    assert len(chamadas) == 1


def test_com_thread_termina_pronto():
    import time
    rel = Release("1.1.0", "https://x/s.exe", 1, "x")
    a = Atualizador("1.0.0", "p", procurar=lambda v: rel, baixar=lambda r, p, progresso: "s.exe")
    a.procurar_agora()
    for _ in range(200):
        if a.fase == "pronto":
            break
        time.sleep(0.01)
    assert a.fase == "pronto"


def test_reiniciar_depois_de_pronto_volta_a_procurar():
    rel = Release("1.1.0", "https://x/s.exe", 1, "x")
    chamadas = []
    a = Atualizador("1.0.0", "p", procurar=lambda v: chamadas.append(v) or rel,
                    baixar=lambda r, p, progresso: "s.exe", iniciar_thread=False)
    a.procurar_agora()
    assert a.fase == "pronto"
    a.reiniciar()
    assert a.fase == "ociosa" and a.caminho is None and a.consumir_fim() == "falhou"
    a.procurar_agora()
    assert len(chamadas) == 2


def test_procura_manual_sem_rede_fica_quieta():
    def sem_rede(v):
        raise OSError("sem rede")
    a = Atualizador("1.0.0", "p", procurar=sem_rede, iniciar_thread=False)
    a.procurar_agora()
    assert a.consumir_fim() is None and a.fase == "ociosa"


def test_consultar_distingue_erro_de_nada():
    from blip_desktop.atualizacao import consultar
    import pytest
    with pytest.raises(OSError):
        consultar("1.0.0", abrir=lambda req, timeout: (_ for _ in ()).throw(OSError("x")))
    assert consultar("1.0.0", abrir=lambda req, timeout: io.BytesIO(json.dumps(_json(tag="v1.0.0")).encode())) is None


def test_baixar_apaga_instaladores_velhos(tmp_path):
    (tmp_path / "BlipSetup-1.0.5.exe").write_bytes(b"velho")
    (tmp_path / "outra.txt").write_bytes(b"fica")
    dados = b"novo"
    rel = Release("1.1.0", "https://x/s.exe", len(dados), hashlib.sha256(dados).hexdigest())
    baixar(rel, str(tmp_path), abrir=lambda req, timeout: io.BytesIO(dados))
    assert sorted(p.name for p in tmp_path.iterdir()) == ["BlipSetup-1.1.0.exe", "outra.txt"]
