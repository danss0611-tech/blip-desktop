import random
from datetime import date

import pytest

from blip_desktop.ocasioes import (APPS, CAPS_S, ESPERA_APP_S, ROTINA, SINAIS, Ocasioes, categoria_app,
                                   dia_da_semana)

SEG = date(2026, 11, 30).toordinal()      # segunda-feira
SEX = date(2026, 12, 4).toordinal()
QUA = date(2026, 12, 2).toordinal()


def motor(seed=1):
    return Ocasioes(random.Random(seed))


def ver_app(o, t0, cat, segundos, hwnd=1, passo=0.1, agit="normal"):
    """Leitura da janela ativa a cada 100 ms durante `segundos`."""
    t = t0
    while t < t0 + segundos:
        o.app(t, cat, hwnd, agit)
        t += passo
    return t


def test_categorias_de_programa():
    assert categoria_app("Notepad.exe") == "editor"
    assert categoria_app("WINWORD.EXE") == "editor"
    assert categoria_app("chrome.exe") == "navegador"
    assert categoria_app("spotify.exe") == "musica"
    assert categoria_app("taskmgr.exe") == "gerenciador"
    assert categoria_app("code.exe") is None            # editor de código fica de fora
    assert categoria_app("") is None
    assert categoria_app("explorer.exe", "CabinetWClass") == "explorador"
    assert categoria_app("explorer.exe", "Progman") is None
    assert all(c in APPS for c in set(v for v in (categoria_app(e) for e in
               ("notepad.exe", "chrome.exe", "spotify.exe", "vlc.exe", "excel.exe", "powerpnt.exe",
                "cmd.exe", "discord.exe", "taskmgr.exe", "mspaint.exe"))))


def test_dia_da_semana():
    assert dia_da_semana(SEG) == 0 and dia_da_semana(QUA) == 2 and dia_da_semana(SEX) == 4


def test_app_so_depois_de_ficar_um_tempo():
    for seed in range(20):
        o = motor(seed)
        ver_app(o, 0, "navegador", 3.0)                   # passou rápido (Alt+Tab)
        assert o.tick(3.0, 15, 0) is None
    achou = 0
    for seed in range(20):
        o = motor(seed)
        t = ver_app(o, 0, "navegador", 8.0)
        oc = o.tick(t, 15, 0)
        achou += oc is not None
        assert oc is None or oc.gatilho == "app_navegador"
    assert 8 <= achou <= 20                               # ~70 %


def test_app_expira_se_trocou_de_programa():
    for seed in range(20):
        o = motor(seed)
        t = ver_app(o, 0, "navegador", 8.0)
        t = ver_app(o, t, "paint", 1.0)
        oc = o.tick(t, 15, 0)
        assert oc is None or oc.gatilho != "app_navegador"


def test_app_tem_folgas():
    o = Ocasioes(random.Random(1))
    o._rng.random = lambda: 0.0                           # sempre sorteia a favor
    t = ver_app(o, 0, "editor", 7.0)
    assert o.tick(t, 15, 0).roteiro == "lupa"
    t = ver_app(o, t, "navegador", 7.0)                   # outra categoria, mas cedo demais
    assert o.tick(t, 15, 0) is None
    t = 30 + ESPERA_APP_S + 1
    t = ver_app(o, t, "navegador", 7.0)
    assert o.tick(t, 15, 0).gatilho == "app_navegador"
    t = ver_app(o, t + 400, "editor", 7.0)                # a mesma categoria: 25 min
    assert o.tick(t, 15, 0) is None


def test_agitacao_muda_as_folgas():
    def reacoes(agit):
        o = Ocasioes(random.Random(1))
        o._rng.random = lambda: 0.0
        n, t = 0, 0.0
        for cat in list(APPS):
            t = ver_app(o, t, cat, 8.0, agit=agit)
            n += o.tick(t, 15, 0, agit) is not None
            t += 60
        return n
    assert reacoes("agitado") > reacoes("calmo")


# ------------------------------------------------------------------ rotina
def primeira(o, hora, dia, ate=600.0, passo=1.0, t=0.0):
    while t < ate:
        oc = o.tick(t, hora, dia)
        if oc is not None:
            return oc, t
        t += passo
    return None, t


def test_rotina_sem_calendario_nao_acontece():
    assert primeira(motor(), 12, 0)[0] is None


@pytest.mark.parametrize("hora,dia,gatilho", [
    (8, QUA, "rotina_manha"), (8, SEG, "rotina_segunda"), (13, QUA, "rotina_almoco"),
    (16, QUA, "rotina_tarde"), (18, QUA, "rotina_fim"), (18, SEX, "rotina_sexta"),
    (23, QUA, "rotina_noite"), (2, QUA, "rotina_madrugada")])
def test_rotina_por_faixa(hora, dia, gatilho):
    oc, t = primeira(motor(), hora, dia)
    assert oc.gatilho == gatilho
    assert 20 <= t <= 240                                  # hora sorteada dentro da faixa


def test_rotina_fora_das_faixas_nada():
    for hora in (4, 5, 11, 14, 20, 21):
        assert primeira(motor(), hora, QUA)[0] is None, hora


def test_rotina_uma_vez_por_dia_e_volta_no_outro():
    o = motor()
    assert primeira(o, 13, QUA)[0].gatilho == "rotina_almoco"
    assert primeira(o, 13, QUA, t=1000.0, ate=5000.0)[0] is None
    assert primeira(o, 13, QUA + 1, t=6000.0, ate=7000.0)[0].gatilho == "rotina_almoco"


def test_rotina_segunda_substitui_a_manha():
    o = motor()
    assert primeira(o, 8, SEG)[0].gatilho == "rotina_segunda"
    assert primeira(o, 8, SEG, t=1000.0, ate=3000.0)[0] is None


def test_sexta_substitui_o_fim_do_expediente():
    o = motor()
    assert primeira(o, 18, SEX)[0].gatilho == "rotina_sexta"
    assert primeira(o, 18, SEX, t=1000.0, ate=3000.0)[0] is None
    assert primeira(o, 21, SEX, t=3000.0, ate=4000.0)[0] is None      # só a sexta, uma vez


def test_madrugada_repete_a_cada_45_min_e_nao_e_guardada():
    o = motor()
    marcou = []
    o.ao_marcar = lambda: marcou.append(1)
    t = primeira(o, 2, QUA)[1]
    assert primeira(o, 2, QUA, t=t + 1, ate=t + 2000)[0] is None
    assert primeira(o, 2, QUA, t=t + 2701, ate=t + 3200)[0].gatilho == "rotina_madrugada"
    assert marcou == [] and o.feitos == {}


def test_rotina_guarda_e_carrega():
    o = motor()
    marcou = []
    o.ao_marcar = lambda: marcou.append(dict(o.feitos))
    primeira(o, 8, SEG)
    assert marcou and marcou[-1] == {"rot_segunda": SEG, "rot_manha": SEG}
    novo = motor(2)
    novo.carregar(marcou[-1])
    assert primeira(novo, 8, SEG)[0] is None                 # reabriu no mesmo dia: não repete
    novo.carregar({"rot_manha": "ontem", "lixo": 3, "rot_noite": True})
    assert novo.feitos == {}


# ------------------------------------------------------------------ sinais
def test_volume_so_na_subida_ao_maximo():
    o = motor()
    o.volume(0, 1.0)                                         # já abriu no máximo: não reage
    assert o.tick(1, 15, 0) is None
    o.volume(2, 0.5)
    o.volume(3, 0.7)
    assert o.tick(4, 15, 0) is None
    o.volume(5, 1.0)
    oc = o.tick(6, 15, 0)
    assert oc.gatilho == "volume_max" and oc.roteiro == "tampar_ouvidos"
    o.volume(7, 0.4)
    o.volume(8, 1.0)                                         # de novo logo: espera 10 min
    assert o.tick(9, 15, 0) is None
    o.volume(700, 0.4)
    o.volume(701, 1.0)
    assert o.tick(702, 15, 0).gatilho == "volume_max"


def test_sinal_vence_a_rotina_e_expira():
    o = motor()
    o.sinal(0, "volume_max")
    assert o.tick(1, 13, QUA).gatilho == "volume_max"
    o2 = motor()
    o2.sinal(0, "volume_max")
    assert o2.tick(40, 15, 0) is None                        # ninguém estava livre a tempo


def test_troca_rapida_de_janelas():
    o = motor()
    for i in range(6):
        o.app(i * 1.0, None, 100 + i)
    assert o.tick(5.5, 15, 0) is None                         # 5 trocas
    o.app(6.0, None, 106)
    assert o.tick(6.5, 15, 0).gatilho == "troca_rapida"


def test_troca_lenta_nao_conta_e_janela_da_barra_tambem_nao():
    o = motor()
    for i in range(10):
        o.app(i * 5.0, None, 100 + i)
    assert o.tick(60.0, 15, 0) is None
    p = motor()
    for i in range(30):
        p.app(i * 0.2, None, None)
    assert p.tick(10.0, 15, 0) is None


def test_caps_lock_esquecido():
    o = motor()
    o.caps(0, True)
    o.caps(CAPS_S - 1, True)
    assert o.tick(CAPS_S, 15, 0) is None
    o.caps(CAPS_S + 1, True)
    assert o.tick(CAPS_S + 2, 15, 0).gatilho == "caps_lock"
    o.caps(CAPS_S + 3, True)
    assert o.tick(CAPS_S + 40, 15, 0) is None                # uma vez por ligada
    o.caps(CAPS_S + 50, False)
    o.caps(CAPS_S + 51, True)
    o.caps(CAPS_S + 100, True)                               # (a espera de 20 min vale)
    assert o.tick(CAPS_S + 101, 15, 0) is None


def test_caps_curto_nao_conta():
    o = motor()
    o.caps(0, True)
    o.caps(5, False)
    o.caps(6, True)
    o.caps(20, True)
    assert o.tick(21, 15, 0) is None


def test_copiar_e_colar_em_excesso():
    o = motor()
    o.copias(0, 100)
    for i in range(1, 8):
        o.copias(i * 3.0, 100 + i)
    assert o.tick(25, 15, 0) is None
    o.copias(26, 108)
    assert o.tick(27, 15, 0).gatilho == "copiou_muito"


def test_copias_espalhadas_nao_contam():
    o = motor()
    o.copias(0, 1)
    for i in range(1, 12):
        o.copias(i * 20.0, 1 + i)
    assert o.tick(300, 15, 0) is None


def test_cada_ocasiao_tem_roteiro_e_fala_conhecidos():
    from blip_desktop.cenas import ROTEIROS
    todas = [a for a in APPS.values()] + [s.ocasiao for s in SINAIS.values()] + [f.ocasiao for f in ROTINA]
    assert len({o.chave for o in todas}) == len(todas)
    for o in todas:
        assert o.roteiro in ROTEIROS, o
        if o.roteiro == "comentar":
            from blip_desktop.reacoes import conhecida
            assert conhecida(o.cara), o


def test_programas_de_reuniao_nao_sao_chat():
    for exe in ("Teams.exe", "ms-teams.exe", "Zoom.exe", "webexmta.exe"):
        assert categoria_app(exe) == "reuniao"
    assert categoria_app("discord.exe") == "chat"
    assert "reuniao" not in APPS                    # na frente de uma reunião ele não comenta


def test_reuniao_na_frente_nao_rende_ocasiao():
    o = motor()
    ver_app(o, 0.0, "reuniao", 400)
    assert o.tick(400.0, 10, QUA) is None


# ------------------------------------------------------------------ foco: programa e rotina esperam a pausa
def test_programa_novo_em_foco_espera_a_pausa(monkeypatch):
    from blip_desktop import ocasioes
    monkeypatch.setattr(ocasioes, "CHANCE_APP", 2.0)
    o = motor()
    t = ver_app(o, 0, "editor", 8.0)
    while t < 300.0:                                        # 5 min digitando
        o.app(t, "editor", 1)
        assert o.tick(t, 15, 0, em_foco=True) is None, t
        t += 0.5
    oc = o.tick(t, 15, 0, em_foco=False)                    # a primeira pausa
    assert oc is not None and oc.gatilho == "app_editor"


def test_programa_espera_a_pausa_ate_a_validade():
    from blip_desktop.ocasioes import VALIDADE_APP_S
    assert VALIDADE_APP_S == 600.0


def test_rotina_em_foco_espera_e_sai_na_pausa_uma_vez():
    o = motor()
    t = 0.0
    while t < 600.0:                                        # passou da hora sorteada, digitando
        assert o.tick(t, 13, QUA, em_foco=True) is None, t
        t += 1.0
    oc = o.tick(t, 13, QUA, em_foco=False)
    assert oc is not None and oc.gatilho == "rotina_almoco"
    assert primeira(o, 13, QUA, t=t + 1, ate=t + 3000)[0] is None    # uma vez por dia


def test_sinais_saem_mesmo_em_foco():
    """Volume no máximo, Caps Lock, troca rápida e cópias reagem ao que acabou de acontecer."""
    for chave in SINAIS:
        if SINAIS[chave].so_na_pausa:
            continue
        o = motor()
        o.sinal(0, chave)
        oc = o.tick(1, 15, QUA, em_foco=True)
        assert oc is not None and oc is SINAIS[chave].ocasiao, chave


def test_sinal_so_na_pausa_espera_o_foco_acabar():
    """O espreguiçar junto (ritmo.py) fica na fila em foco e sai na pausa."""
    o = motor()
    o.sinal(0, "muito_foco")
    assert o.tick(1, 15, QUA, em_foco=True) is None
    assert o.tick(2, 15, QUA, em_foco=False) is SINAIS["muito_foco"].ocasiao


def test_programas_novos_pdf_email_e_edicao():
    for exe, cat in (("AcroRd32.exe", "pdf"), ("SumatraPDF.exe", "pdf"), ("Acrobat.exe", "pdf"),
                     ("OUTLOOK.EXE", "email"), ("olk.exe", "email"), ("thunderbird.exe", "email"),
                     ("Photoshop.exe", "edicao"), ("gimp-2.10.exe", "edicao"), ("krita.exe", "edicao"),
                     ("Resolve.exe", "edicao"), ("Adobe Premiere Pro.exe", "edicao")):
        assert categoria_app(exe) == cat, exe
        assert cat in APPS
    assert APPS["pdf"].roteiro == "ler_junto"
    assert categoria_app("setup.exe") is None            # instalador: fica de fora (ver o plano)


def test_programas_novos_tem_falas():
    import os
    from blip_desktop.falas import carregar_falas
    raiz = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    falas = carregar_falas(os.path.join(raiz, "falas_desktop.md"))
    for cat in ("pdf", "email", "edicao"):
        assert len([f for f in falas if f.gatilho == APPS[cat].gatilho]) >= 6, cat
