import sys

import pytest

from blip_desktop import sinais_win as S


def test_em_uso_so_quem_comecou_e_nao_terminou():
    assert not S.em_uso([])
    assert not S.em_uso([(0, 0), (100, 200)])          # nunca usou / já terminou
    assert S.em_uso([(100, 200), (300, 0)])            # um usando agora


def test_estado_de_avisos_do_windows():
    assert S.aviso_do_estado(4) == "apresentacao"
    assert S.aviso_do_estado(6) == "nao_incomodar"
    assert S.aviso_do_estado(5) == "livre"
    assert S.aviso_do_estado(99) is None


class RegFalso:
    """winreg de mentira: chaves são dicts; valores, tuplas (início, fim)."""
    HKEY_CURRENT_USER = "HKCU"

    def __init__(self, arvore):
        self.arvore = arvore

    def _no(self, caminho):
        no = self.arvore
        for parte in caminho.split("\\"):
            no = no[parte]
        return no

    def OpenKey(self, raiz, caminho):
        no = self._no(caminho)
        rf = self

        class Chave:
            def __enter__(self):
                return no

            def __exit__(self, *a):
                return False
        if not isinstance(no, (dict, tuple)):
            raise OSError
        return Chave()

    def QueryInfoKey(self, no):
        return (len(no) if isinstance(no, dict) else 0,)

    def EnumKey(self, no, i):
        return list(no)[i]

    def QueryValueEx(self, no, nome):
        if not isinstance(no, tuple):
            raise OSError
        return (no[0] if nome == "LastUsedTimeStart" else no[1], 4)


def test_horarios_entra_em_nonpackaged_e_pula_chave_sem_valor():
    reg = RegFalso({"mic": {"App1": (10, 20), "Sem": {}, "NonPackaged": {"C:#x.exe": (30, 0)}}})
    tudo = lambda caminho: True
    assert sorted(S._horarios(reg, reg.HKEY_CURRENT_USER, "mic", tudo)) == [(10, 20), (30, 0)]
    assert S.em_uso(S._horarios(reg, reg.HKEY_CURRENT_USER, "mic", tudo))


def test_programa_que_nao_existe_mais_nao_conta_como_usando():
    """O Discord se atualiza para outra pasta e o Windows deixa a versão velha "usando" o
    microfone para sempre: o Blip ficava em reunião o tempo todo e não fazia mais nada."""
    reg = RegFalso({"mic": {"NonPackaged": {"C:#velho#app.exe": (30, 0), "C:#novo#app.exe": (40, 50)}}})
    existe = lambda caminho: caminho == "C:\\novo\\app.exe"
    assert sorted(S._horarios(reg, reg.HKEY_CURRENT_USER, "mic", existe)) == [(40, 50)]


def test_uso_sem_fim_de_muito_tempo_atras_e_registro_velho():
    hora = 3600 * 10**7                                  # FILETIME: 100 ns
    agora = 1000 * hora
    assert S.em_uso([(agora - 2 * hora, 0)], agora)      # chamada de 2 h: ainda é reunião
    assert not S.em_uso([(agora - 30 * hora, 0)], agora)  # "começou" ontem e nunca parou: lixo


@pytest.mark.skipif(sys.platform != "win32", reason="só no Windows")
def test_leitura_de_verdade_nao_quebra():
    l = S.SinaisWin().ler()
    assert l.microfone in (True, False, None) and l.camera in (True, False, None)
    assert l.aviso in (None, *S.AVISOS.values())
    assert l.ocioso is None or 0 <= l.ocioso < 10 ** 7


@pytest.mark.skipif(sys.platform != "win32", reason="só no Windows")
def test_spotify_desligado_nem_olha_os_titulos(monkeypatch):
    s = S.SinaisWin()
    olhou = []
    monkeypatch.setattr(s, "spotify_tocando", lambda: olhou.append(1) or True)
    assert s.ler().spotify is None and olhou == []
    s.ler_spotify = True
    assert s.ler().spotify is True
