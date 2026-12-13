import os
import sys

from blip_desktop import app as A


def _empacotado(monkeypatch, tmp_path):
    exe_dir = tmp_path / "Blip"
    interno = exe_dir / "_internal"
    interno.mkdir(parents=True)
    (interno / A.ARQUIVO_FALAS).write_text("## papo\n", encoding="utf-8")
    monkeypatch.setattr(sys, "frozen", True, raising=False)
    monkeypatch.setattr(sys, "executable", str(exe_dir / "Blip.exe"))
    monkeypatch.setattr(sys, "_MEIPASS", str(interno), raising=False)
    return exe_dir, interno


def test_falas_da_pasta_do_projeto_rodando_pelo_python():
    assert A.caminho_falas() == os.path.join(A.RAIZ, A.ARQUIVO_FALAS)


def test_empacotado_usa_as_falas_ao_lado_do_exe(monkeypatch, tmp_path):
    exe_dir, _ = _empacotado(monkeypatch, tmp_path)
    (exe_dir / A.ARQUIVO_FALAS).write_text("## papo\n", encoding="utf-8")
    assert A.caminho_falas() == str(exe_dir / A.ARQUIVO_FALAS)


def test_empacotado_sem_falas_ao_lado_usa_a_copia_embutida(monkeypatch, tmp_path):
    _, interno = _empacotado(monkeypatch, tmp_path)
    assert A.caminho_falas() == str(interno / A.ARQUIVO_FALAS)


# ------------------------------------------------------------------ atualização
def test_comando_instalar():
    assert A.comando_instalar(r"C:\T\BlipSetup-1.1.0.exe") == [
        r"C:\T\BlipSetup-1.1.0.exe", "/VERYSILENT", "/SUPPRESSMSGBOXES", "/NORESTART", "/SP-"]


def test_versao_na_abertura():
    from blip_desktop.config import Config
    assert A.versao_na_abertura(Config(atualizando_para="1.1.0"), "1.1.0") == ("1.1.0", False)
    assert A.versao_na_abertura(Config(atualizando_para="1.1.0"), "1.0.0") == (None, True)
    assert A.versao_na_abertura(Config(), "1.0.0") == (None, False)


def test_instancia_unica():
    import pytest
    if sys.platform != "win32":
        pytest.skip("mutex do Windows")
    nome = f"BlipTeste-{os.getpid()}"
    assert A.instancia_unica(nome) is True
    assert A.instancia_unica(nome) is False


def test_instalar_que_nao_abre_devolve_false(monkeypatch, tmp_path):
    from blip_desktop.config import Config
    def explode(*a, **k):
        raise OSError("sem permissão")
    monkeypatch.setattr(A.subprocess, "Popen", explode)
    saiu = []
    monkeypatch.setattr(A.QApplication, "quit", lambda: saiu.append(1))
    cfg = Config()
    assert A._instalar(cfg, str(tmp_path / "c.json"), "1.1.0", "s.exe") is False
    assert cfg.atualizando_para == "" and saiu == []


def test_instalar_grava_e_fecha(monkeypatch, tmp_path):
    from blip_desktop.config import Config, carregar_config
    rodou, saiu = [], []
    monkeypatch.setattr(A.subprocess, "Popen", lambda cmd, **k: rodou.append(cmd))
    monkeypatch.setattr(A.QApplication, "quit", lambda: saiu.append(1))
    cam = str(tmp_path / "c.json")
    assert A._instalar(Config(), cam, "1.1.0", "s.exe") is True
    assert rodou == [A.comando_instalar("s.exe")] and saiu == [1]
    assert carregar_config(cam).atualizando_para == "1.1.0"


def test_guardar_chapeus_salva_e_zera(tmp_path):
    from blip_desktop.app import _guardar_chapeus
    from blip_desktop.config import Config, carregar_config
    import random
    from blip_desktop.comportamento import Comportamento
    from blip_desktop.falas import Banco
    comp = Comportamento((0, 0, 1920, 1040), 64, Banco([]), random.Random(1))
    comp.memoria.contar("dias"); comp.colecao.ganhar("touca")
    cfg, caminho = Config(), str(tmp_path / "c.json")
    _guardar_chapeus(caminho, cfg, comp)
    c = carregar_config(caminho)
    assert c.memoria == {"dias": 1} and c.chapeus == ["touca"] and c.pendentes == ["touca"]
    assert not comp.memoria.mudou and not comp.colecao.mudou


def test_guardar_chapeus_que_falha_deixa_para_tentar_de_novo(tmp_path, monkeypatch):
    from blip_desktop.config import Config, carregar_config
    import random
    from blip_desktop.comportamento import Comportamento
    from blip_desktop.falas import Banco
    comp = Comportamento((0, 0, 1920, 1040), 64, Banco([]), random.Random(1))
    comp.memoria.contar("dias"); comp.colecao.ganhar("touca")
    cfg, caminho = Config(), str(tmp_path / "c.json")

    def falha(caminho, cfg):
        raise OSError("sem permissão")
    monkeypatch.setattr(A, "salvar_config", falha)
    A._guardar_chapeus(caminho, cfg, comp)
    assert comp.memoria.mudou and comp.colecao.mudou       # o próximo quadro tenta de novo
    monkeypatch.undo()
    A._guardar_chapeus(caminho, cfg, comp)
    assert carregar_config(caminho).chapeus == ["touca"]
    assert not comp.memoria.mudou and not comp.colecao.mudou


def test_intervalo_do_relogio_na_bateria():
    from blip_desktop.app import (BATERIA_MS, BATERIA_REPOUSO_MS, ESCONDIDO_MS, QUADRO_MS, REPOUSO_MS,
                                  intervalo_relogio)
    assert intervalo_relogio(False, False, False) == QUADRO_MS
    assert intervalo_relogio(False, True, False) == REPOUSO_MS
    assert intervalo_relogio(False, False, False, bateria=True) == BATERIA_MS      # teto 20 q/s
    assert intervalo_relogio(False, True, False, bateria=True) == BATERIA_REPOUSO_MS
    assert intervalo_relogio(True, False, False, bateria=True) == ESCONDIDO_MS
    assert 1000 / BATERIA_MS <= 20


def test_projecao_animando_nao_deixa_o_relogio_descansar():
    """Ele parado e desligado é repouso, mas o painel da primeira vez abrindo não pode a 30 q/s."""
    from blip_desktop.app import BATERIA_MS, ESCONDIDO_MS, QUADRO_MS, intervalo_relogio
    assert intervalo_relogio(False, True, False, animando=True) == QUADRO_MS
    assert intervalo_relogio(False, True, False, bateria=True, animando=True) == BATERIA_MS
    assert intervalo_relogio(True, True, False, animando=True) == ESCONDIDO_MS     # tela cheia manda


class _Comp:
    lado = 64.0

    def __init__(self):
        from blip_desktop.recolhimento import Recolhimento
        self.recolhimento = Recolhimento()
        self.feito = []

    def silenciar(self, v):
        self.feito.append(("silenciar", v))

    def definir_frequencia(self, v):
        self.feito.append(("freq", v))

    def definir_agitacao(self, v):
        self.feito.append(("agit", v))

    def definir_lado(self, v):
        self.feito.append(("lado", v))


class _Motor:
    def __init__(self):
        self.sinais = type("S", (), {"ler_spotify": False})()
        self.tela = type("T", (), {"ler_programa": True})()
        self.economia = True
        self.tema = None
        self.procurar_versao = None

    def definir_tema_balao(self, v):
        self.tema = v


class _Atalho:
    def __init__(self):
        self.ligado = False

    def registrar(self, app):
        self.ligado = True

    def soltar(self):
        self.ligado = False


def _aplicador(tmp_path):
    from blip_desktop.config import Config
    redes = []
    cfg = Config()
    ap = A.Aplicador(cfg, str(tmp_path / "c.json"), _Comp(), _Motor(), redes.append, _Atalho(), None)
    return ap, cfg, redes


def test_aplicador_grava_e_aplica(tmp_path):
    from blip_desktop.config import carregar_config
    ap, cfg, redes = _aplicador(tmp_path)
    assert ap.mudar("rede_ligada", True) and redes == [True]
    assert ap.mudar("reuniao", False) and not ap.comp.recolhimento.ligado
    assert ap.mudar("ler_programa", False) and ap.motor.tela.ler_programa is False
    assert ap.mudar("economia", False) and ap.motor.economia is False
    assert ap.mudar("tamanho", "grande") and ("lado", 88) in ap.comp.feito
    assert not ap.mudar("tamanho", "gigante")
    assert ap.mudar("tema_balao", "claro") and ap.motor.tema == "claro"
    assert not ap.mudar("tema_balao", "roxo")
    assert ap.mudar("procurar_versao", False) and ap.motor.procurar_versao is False   # vem marcado
    c = carregar_config(str(tmp_path / "c.json"))
    assert c.rede_ligada and not c.reuniao and not c.ler_programa and c.tamanho == "grande"
    assert not c.procurar_versao


def test_aplicador_na_abertura_poe_tudo_em_vigor(tmp_path):
    ap, cfg, redes = _aplicador(tmp_path)
    ap.aplicar_tudo()
    assert redes == [False] and ap.atalho.ligado and ap.comp.recolhimento.ligado
    assert ("silenciar", False) in ap.comp.feito


# ------------------------------------------------------------------ entrada do dia
def _comp():
    import random
    from blip_desktop.comportamento import Comportamento
    from blip_desktop.falas import Banco
    return Comportamento((0, 0, 1920, 1040), 64, Banco([], random.Random(1)), random.Random(1))


def test_abrir_do_dia_escolhe_abre_e_salva(tmp_path):
    from datetime import datetime
    from blip_desktop.config import Config, carregar_config
    from blip_desktop.entradas import TABELA
    caminho = str(tmp_path / "c.json")
    cfg = Config(primeira_vez_feita=True)
    comp = _comp()
    ident = A.abrir_do_dia(comp, cfg, caminho, datetime(2026, 12, 14, 9, 5), 1, versao_nova=False,
                           quieto=False, agora_s=2_000_000_000.0)
    assert ident in {e.id for e in TABELA if e.tipo != "ocasiao"}   # sorteada (normal ou especial)
    assert comp.caixa is None                              # a caixa não é mais a entrada do dia
    assert carregar_config(caminho).entradas["hist"][-1][0] == ident
    # reabriu 5 min depois: rápida, e o histórico segue
    comp2 = _comp()
    cfg2 = carregar_config(caminho)
    assert A.abrir_do_dia(comp2, cfg2, caminho, datetime(2026, 12, 14, 9, 10), 1, versao_nova=False,
                          quieto=False, agora_s=2_000_000_300.0) == "rapida"


def test_abrir_do_dia_com_versao_nova_e_a_caixa(tmp_path):
    from datetime import datetime
    from blip_desktop.config import Config
    comp = _comp()
    assert A.abrir_do_dia(comp, Config(), str(tmp_path / "c.json"), datetime(2026, 12, 14, 9),
                          1, versao_nova=True, quieto=False, agora_s=1e9) == "caixa_versao"
    assert comp.caixa is not None


def test_contexto_da_entrada():
    from datetime import datetime
    from blip_desktop.config import Config
    from blip_desktop.entradas import liberados
    c = A.contexto_entrada(Config(agitacao="calmo"), datetime(2026, 12, 14, 21, 30), 2,
                           versao_nova=False, quieto=True, agora_s=5.0)
    assert (c.hora, c.dia, c.agitacao, c.quieto, c.monitores, c.agora) == (
        21, datetime(2026, 12, 14).toordinal(), "calmo", True, 2, 5.0)
    assert c.liberados == liberados()


def test_quieto_na_abertura():
    from blip_desktop.tela_win import InfoJanela
    comp = _comp()
    assert not A.quieto_agora(comp)
    comp.silenciar(True)
    assert A.quieto_agora(comp)
    comp = _comp()
    comp.definir_sinais(microfone=True)                    # reunião: o motivo já basta
    assert A.quieto_agora(comp)
    comp = _comp()
    comp.sossego.ligar(comp.agora)
    assert A.quieto_agora(comp)
    comp = _comp()
    comp.definir_janela_ativa(InfoJanela(9, tuple(float(v) for v in comp.monitor), False, False, "J"))
    assert A.quieto_agora(comp)


def test_abertura_espera_a_primeira_leitura_de_tela_e_sinais():
    import time
    from blip_desktop.balao import JanelaBalao
    from blip_desktop.janela import JanelaBlip
    from blip_desktop.sinais_win import Leitura
    from blip_desktop.tela_win import TelaFalsa

    class Sinais:
        def ler(self):
            return Leitura(volume=None, caps=None, copias=None)

    comp = _comp()
    comp.esperar_abertura()
    motor = A.Motor(comp, JanelaBlip(comp), JanelaBalao())
    motor.tela, motor.sinais = TelaFalsa(), Sinais()
    chamadas = []
    motor.abrir_quando_ler(lambda: chamadas.append(1))
    motor.quadro()
    assert chamadas == [] and comp.mundo.sumido           # escondido, esperando
    motor.ler_tela()
    motor.quadro()
    assert chamadas == []
    motor.ler_sinais()
    motor.quadro()
    assert chamadas == [1]
    motor.quadro()
    assert chamadas == [1]                                 # uma vez só
    # sem leitura nenhuma: no máximo 1,5 s
    motor.abrir_quando_ler(lambda: chamadas.append(2))
    motor._abertura_t0 = time.monotonic() - A.ESPERA_ABERTURA_S - 0.01
    motor.quadro()
    assert chamadas == [1, 2]


def test_esperando_a_abertura_ele_nao_sobe_sozinho():
    comp = _comp()
    comp.esperar_abertura()
    for _ in range(300):
        comp.tick(1 / 60, None)
    assert comp.mundo.sumido and comp.ultima_fala is None


def test_sem_procurar_versao_o_atualizador_nao_procura_sozinho():
    from blip_desktop.atualizacao import Atualizador
    from blip_desktop.balao import JanelaBalao
    from blip_desktop.janela import JanelaBlip
    procuras = []
    at = Atualizador("1.0.0", ".", procurar=lambda v: procuras.append(v), iniciar_thread=False)
    comp = _comp()
    motor = A.Motor(comp, JanelaBlip(comp), JanelaBalao())
    motor.atualizador = at
    motor.procurar_versao = False
    at._proxima = 0.0
    at._inicio = 0.0
    motor._passo_atualizacao()
    assert procuras == [] and at.fase == "ociosa"
    at.procurar_agora()                                   # pela bandeja: sempre vale
    assert procuras == ["1.0.0"]
    motor.procurar_versao = True
    motor._passo_atualizacao()
    assert procuras == ["1.0.0", "1.0.0"]


def test_primeira_vez_grava_so_no_fim_e_amanha_nao_e_acordar(tmp_path):
    from datetime import datetime, timedelta
    from blip_desktop.config import Config, carregar_config
    caminho = str(tmp_path / "c.json")
    for semente in range(1, 9):
        cfg = Config()
        comp = _comp()
        comp.rng.seed(semente)
        dia = datetime(2026, 12, 14, 9, 0)
        A.terminar_primeira_vez(comp, cfg, caminho, dia, 1)
        c = carregar_config(caminho)
        assert c.primeira_vez_feita and c.entradas["hist"][-1][0] == "primeira_vez"
        ident = A.abrir_do_dia(comp, cfg, caminho, dia + timedelta(days=1), 1, versao_nova=False, quieto=False)
        assert ident != "acordar"


# ------------------------------------------------------------------ a caixa só em ocasião (Task 13)
def test_primeira_vez_grava_o_dia_instalado(tmp_path):
    from datetime import datetime
    from blip_desktop.config import Config, carregar_config
    caminho = str(tmp_path / "c.json")
    A.terminar_primeira_vez(_comp(), Config(), caminho, datetime(2026, 12, 14, 9), 1)
    assert carregar_config(caminho).dia_instalado == datetime(2026, 12, 14).toordinal()


def test_quinze_dias_fora_abre_na_caixa_do_correio_e_cinco_nao(tmp_path):
    from datetime import datetime
    from blip_desktop.config import Config
    hoje = datetime(2026, 12, 14, 9)
    comp = _comp()
    assert A.abrir_do_dia(comp, Config(primeira_vez_feita=True), str(tmp_path / "a.json"), hoje, 1,
                          versao_nova=False, quieto=False, agora_s=2e9,
                          ultimo_dia=hoje.toordinal() - 15) == "caixa_correio"
    assert comp.caixa is not None
    comp = _comp()
    ident = A.abrir_do_dia(comp, Config(primeira_vez_feita=True), str(tmp_path / "b.json"), hoje, 1,
                           versao_nova=False, quieto=False, agora_s=2e9, ultimo_dia=hoje.toordinal() - 5)
    assert not ident.startswith("caixa") and comp.caixa is None


def test_aniversario_abre_na_caixa(tmp_path):
    from datetime import datetime
    from blip_desktop.config import Config
    cfg = Config(primeira_vez_feita=True, dia_instalado=datetime(2025, 12, 14).toordinal())
    comp = _comp()
    assert A.abrir_do_dia(comp, cfg, str(tmp_path / "c.json"), datetime(2026, 12, 14, 9), 1,
                          versao_nova=False, quieto=False, agora_s=2e9,
                          ultimo_dia=datetime(2026, 12, 13).toordinal()) == "caixa_aniversario"


def test_dia_instalado_de_quem_ja_usava():
    from blip_desktop.config import Config
    cfg = Config(primeira_vez_feita=True)
    A.aproximar_dia_instalado(cfg, hoje=1000, dias=30, ultimo_dia=999)
    assert cfg.dia_instalado == 970                     # 30 dias antes de hoje (hoje ainda não contou)
    cfg = Config(primeira_vez_feita=True)
    A.aproximar_dia_instalado(cfg, hoje=1000, dias=30, ultimo_dia=1000)
    assert cfg.dia_instalado == 971                     # hoje já contou
    cfg = Config(primeira_vez_feita=True, dia_instalado=500)
    A.aproximar_dia_instalado(cfg, hoje=1000, dias=30, ultimo_dia=999)
    assert cfg.dia_instalado == 500                     # já tinha: não mexe
    cfg = Config()                                      # ainda na primeira vez: grava no fim dela
    A.aproximar_dia_instalado(cfg, hoje=1000, dias=0, ultimo_dia=0)
    assert cfg.dia_instalado == 0
