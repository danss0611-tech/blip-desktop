from blip_desktop.recolhimento import MIN_REUNIAO_S, SAIDA_S, Recolhimento


def rodar(r, segundos, passo=0.5):
    avisos = []
    t = 0.0
    while t < segundos:
        a = r.passo(passo)
        if a:
            avisos.append(a)
        t += passo
    return avisos


def test_comeca_livre():
    r = Recolhimento()
    assert not r.quieto and r.motivo is None
    assert rodar(r, 5) == []


def test_microfone_em_uso_recolhe_na_hora():
    r = Recolhimento()
    r.definir_sinais(microfone=True)
    assert r.passo(0.1) == "entrou"
    assert r.quieto and r.motivo == "microfone"


def test_camera_apresentacao_e_nao_incomodar_tambem():
    for kw, motivo in ((dict(camera=True), "camera"), (dict(aviso="apresentacao"), "apresentacao"),
                       (dict(aviso="nao_incomodar"), "nao_incomodar")):
        r = Recolhimento()
        r.definir_sinais(**kw)
        r.passo(0.1)
        assert r.quieto and r.motivo == motivo


def test_app_de_reuniao_na_frente_recolhe():
    r = Recolhimento()
    r.definir_app("reuniao")
    r.passo(0.1)
    assert r.quieto and r.motivo == "reuniao"
    r.definir_app("editor")
    assert rodar(r, SAIDA_S + 1) == ["saiu"]


def test_outros_avisos_do_windows_nao_recolhem():
    r = Recolhimento()
    for aviso in ("livre", "tela_cheia", "ausente", None):
        r.definir_sinais(aviso=aviso)
        assert rodar(r, 2) == [] and not r.quieto


def test_microfone_piscando_entre_falas_nao_solta():
    r = Recolhimento()
    r.definir_sinais(microfone=True)
    r.passo(0.1)
    r.definir_sinais(microfone=False)
    assert rodar(r, SAIDA_S - 2) == []
    assert r.quieto
    r.definir_sinais(microfone=True)
    rodar(r, 1)
    r.definir_sinais(microfone=False)
    assert rodar(r, SAIDA_S - 2) == [] and r.quieto
    assert rodar(r, 3) == ["saiu"] and not r.quieto


def test_reuniao_longa_avisa_que_acabou_a_reuniao():
    r = Recolhimento()
    r.definir_sinais(microfone=True)
    rodar(r, MIN_REUNIAO_S + 1)
    r.definir_sinais(microfone=False)
    assert rodar(r, SAIDA_S + 1) == ["saiu_reuniao"]


def test_nao_incomodar_longo_nao_vira_reuniao():
    r = Recolhimento()
    r.definir_sinais(aviso="nao_incomodar")
    rodar(r, MIN_REUNIAO_S + 1)
    r.definir_sinais(aviso="livre")
    assert rodar(r, SAIDA_S + 1) == ["saiu"]


def test_desligado_nunca_recolhe():
    r = Recolhimento()
    r.ligado = False
    r.definir_sinais(microfone=True, camera=True)
    assert rodar(r, 5) == [] and not r.quieto


def test_desligar_no_meio_solta_na_hora():
    r = Recolhimento()
    r.definir_sinais(microfone=True)
    r.passo(0.1)
    r.ligado = False
    assert r.passo(0.1) == "saiu" and not r.quieto


def test_leitura_que_falhou_nao_muda_nada():
    r = Recolhimento()
    r.definir_sinais(microfone=True)
    r.passo(0.1)
    r.definir_sinais(microfone=None, camera=None, aviso=None)   # não deu para ler: mantém
    assert rodar(r, SAIDA_S + 1) == [] and r.quieto
