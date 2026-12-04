"""A cena da atualização: rodinha nos olhos, falas, subida pelo topo e a volta na caixa."""
import random

from blip_desktop.comportamento import Comportamento
from blip_desktop.config import Config, carregar_config, salvar_config
from blip_desktop.diretor import Evento
from blip_desktop.falas import Banco
from blip_desktop.rosto import Humor
from blip_desktop.tela_win import InfoJanela
from test_cenas import DT, ator, falas, rodar, rodar_tela, win  # noqa: F401  (falas é fixture)

GATILHOS = ("atualizacao_achou", "atualizando", "atualizacao_saindo", "atualizacao_subindo",
            "atualizou", "atualizacao_falhou", "atualizacao_nada")


def espiar_gatilhos(c):
    ditos = []
    original = c.dizer

    def dizer(g):
        ditos.append(g)
        return original(g)
    c.dizer = dizer
    return ditos


def centro_da_cabeca(c):
    x, y, w, h = c.cabeca()
    return x + w / 2, y + h / 2


def ate_pedir(c, s=40):
    for _ in range(round(s / DT)):
        c.tick(DT, None)
        if c.pedido_instalar:
            return True
    return False


def test_falas_de_atualizacao_existem(falas):
    for g in GATILHOS:
        assert len([f for f in falas if f.gatilho == g]) >= 6, g


def test_atualizacao_sequencia_completa(falas):
    c = ator(falas)
    ditos = espiar_gatilhos(c)
    c.definir_atualizacao("baixando", "1.1.0")
    rodar(c, 0.2)
    assert c.diretora.ativa == Evento.ATUALIZAR and c.atualizando
    assert c._reacao_humor == Humor.CARREGANDO
    assert ditos[0] == "atualizacao_achou"
    rodar(c, 25)
    assert c._reacao_humor == Humor.CARREGANDO               # a rodinha não para enquanto baixa
    assert ditos.count("atualizando") >= 2 and not c.pedido_instalar
    c.definir_atualizacao("pronto", "1.1.0")
    assert ate_pedir(c)
    assert c.mundo.fora_do_topo
    assert "atualizacao_saindo" in ditos and "atualizacao_subindo" in ditos
    rodar(c, 3)                                            # fica lá esperando o app fechar
    assert c.pedido_instalar and c.diretora.ativa == Evento.ATUALIZAR


def test_diretor_e_ocasioes_param(falas):
    c = ator(falas, quieto=False)
    chamadas = []
    c.diretor.tick = lambda agora, ctx: chamadas.append(agora) or None
    c.definir_atualizacao("baixando", "1.1.0")
    rodar(c, 20)
    assert chamadas == [] and c.diretora.ativa == Evento.ATUALIZAR


def test_clique_nao_cancela(falas):
    c = ator(falas)
    c.definir_atualizacao("baixando", "1.1.0")
    rodar(c, 0.5)
    gx, gy = centro_da_cabeca(c)
    for _ in range(4):
        c.apertar(gx, gy)
        c.soltar_botao(gx, gy)
        c.tick(DT, None)
    rodar(c, 0.5)
    assert c.diretora.ativa == Evento.ATUALIZAR
    c.menu_aberto()
    c.chamar()
    rodar(c, 0.2)
    assert c.diretora.ativa == Evento.ATUALIZAR


def test_nao_arrasta_depois_de_decolar(falas):
    c = ator(falas)
    c.definir_atualizacao("pronto", "1.1.0")
    for _ in range(round(20 / DT)):
        c.tick(DT, None)
        if c.mundo.estado == "helice":
            break
    assert c.mundo.estado == "helice"
    gx, gy = centro_da_cabeca(c)
    c.apertar(gx, gy)
    c.mover(gx + 80, gy + 80)
    assert c.mundo.estado == "helice"
    c.soltar_botao(gx + 80, gy + 80)
    assert ate_pedir(c)


def test_espera_tela_cheia(falas):
    c = ator(falas)
    cheia = InfoJanela(20, c.monitor, False, False, "UnityWndClass")
    rodar_tela(c, 2.0, cheia)
    c.definir_atualizacao("baixando", "1.1.0")
    rodar_tela(c, 3.0, cheia)
    assert c.diretora.ativa != Evento.ATUALIZAR
    rodar_tela(c, 6.0, win())
    assert c.diretora.ativa == Evento.ATUALIZAR


def test_tela_cheia_no_meio_retoma_depois(falas):
    c = ator(falas)
    c.definir_atualizacao("baixando", "1.1.0")
    rodar(c, 1)
    cheia = InfoJanela(20, c.monitor, False, False, "UnityWndClass")
    rodar_tela(c, 2.0, cheia)
    assert c.diretora.ativa is None and c.atualizando
    c.definir_atualizacao("pronto", "1.1.0")
    rodar_tela(c, 6.0, win())
    assert c.diretora.ativa == Evento.ATUALIZAR
    assert ate_pedir(c)


def test_dormindo_acorda_para_atualizar(falas):
    c = ator(falas)
    c._sono = "dormindo"
    ditos = espiar_gatilhos(c)
    c.definir_atualizacao("baixando", "1.1.0")
    rodar(c, 0.5)
    assert c._sono == "acordado" and c.diretora.ativa == Evento.ATUALIZAR
    assert "acordou" not in ditos


def test_falha_volta_ao_normal(falas):
    c = ator(falas)
    ditos = espiar_gatilhos(c)
    c.definir_atualizacao("baixando", "1.1.0")
    rodar(c, 1)
    c.definir_atualizacao("falhou")
    rodar(c, 12)
    assert c.diretora.ativa is None and not c.pedido_instalar and not c.atualizando
    assert "atualizacao_falhou" in ditos
    rodar(c, 3)
    assert c._reacao_humor != Humor.CARREGANDO


def test_silenciado_ainda_sai(falas):
    c = ator(falas)
    c.silenciar(True)
    c.definir_atualizacao("baixando", "1.1.0")
    rodar(c, 1)
    assert c.diretora.ativa == Evento.ATUALIZAR and not c.locutor.ativo
    c.definir_atualizacao("pronto", "1.1.0")
    assert ate_pedir(c)


def test_volta_atualizado_e_falhou(falas):
    for args, gatilho in ((("1.1.0", False), "atualizou"), ((None, True), "atualizacao_falhou")):
        c = Comportamento((0, 0, 1920, 1040), 64, Banco(falas, random.Random(1)), random.Random(1))
        c.abrir_caixa()
        c.anunciar_versao(*args)
        ditos = espiar_gatilhos(c)
        rodar(c, 10)
        assert gatilho in ditos and "caixa" not in ditos and "abrir" not in ditos


def test_volta_normal_sem_anuncio(falas):
    c = Comportamento((0, 0, 1920, 1040), 64, Banco(falas, random.Random(1)), random.Random(1))
    c.abrir_caixa()
    c.anunciar_versao(None, False)
    ditos = espiar_gatilhos(c)
    rodar(c, 10)
    assert "caixa" in ditos or "abrir" in ditos


def test_dizer_nada_novo(falas):
    c = ator(falas)
    ditos = espiar_gatilhos(c)
    c.dizer_nada_novo()
    assert ditos == ["atualizacao_nada"]


def test_config_atualizando_para(tmp_path):
    cam = str(tmp_path / "c.json")
    salvar_config(cam, Config(atualizando_para="1.1.0"))
    assert carregar_config(cam).atualizando_para == "1.1.0"
    assert Config().atualizando_para == ""
    with open(cam, "w", encoding="utf-8") as f:
        f.write('{"atualizando_para": 5}')
    assert carregar_config(cam).atualizando_para == ""


def test_sai_mesmo_com_a_leitura_de_tela_sem_janela(falas):
    c = ator(falas)
    c.definir_atualizacao("pronto", "1.1.0")
    for i in range(round(40 / DT)):
        if i % 6 == 0:
            c.definir_janela_ativa(None)        # área de trabalho em foco: nada para sentar
        c.tick(DT, None)
        if c.pedido_instalar:
            break
    assert c.pedido_instalar and c.mundo.fora_do_topo


def test_janela_some_antes_de_decolar_ele_tenta_de_novo(falas):
    c = ator(falas)
    w = win()
    c.definir_janela_ativa(w)
    assert c.encenar(Evento.SENTAR_JANELA)
    for _ in range(round(20 / DT)):
        c.definir_janela_ativa(w)
        c.tick(DT, None)
        if c.mundo.estado == "janela" and c.diretora.ativa is None:
            break
    assert c.mundo.estado == "janela"
    c.silenciar(True)                           # sem fala de saída: a queda cai no pulinho de 0,3 s
    c.definir_atualizacao("pronto", "1.1.0")
    rodar_tela(c, 0.5, w)                       # começou a cena em cima da janela
    fechou = False
    for _ in range(round(40 / DT)):
        if c._preso_para_sair and not fechou:
            fechou = True
            c.definir_janela_ativa(None)        # a janela fechou na fala de saída: ele cai
        elif not fechou:
            c.definir_janela_ativa(w)
        c.tick(DT, None)
        if c.pedido_instalar:
            break
    assert fechou and c.pedido_instalar and c.mundo.fora_do_topo


def test_instalador_nao_abriu_ele_volta(falas):
    c = ator(falas)
    ditos = espiar_gatilhos(c)
    c.definir_atualizacao("pronto", "1.1.0")
    assert ate_pedir(c)
    c.definir_atualizacao("falhou")             # o app não conseguiu rodar o instalador
    rodar(c, 15)
    assert not c.pedido_instalar and not c.mundo.fora_do_topo
    assert c.diretora.ativa is None and not c.atualizando
    assert "atualizacao_falhou" in ditos
