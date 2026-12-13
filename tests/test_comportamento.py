import random
from datetime import datetime

import pytest

from blip_desktop.comportamento import CUTUCADA_SEGUIDA_S, Comportamento
from blip_desktop.folego import sozinho
from blip_desktop.falas import Banco, Fala
from blip_desktop.rosto import Efeito, Humor

AREA = (0, 0, 1920, 1040)
DT = 1 / 60
LONGE = (100.0, 100.0)
GATILHOS = ("easter carinho arrastado jogado tonto pousou_longe dormir sonho acordou "
            "abrir chamado hover noite freio reuniao_fim").split()


def banco():
    falas = [Fala(f"P-{i}", "papo", "COMUM", f"papo {i}") for i in range(1, 4)]
    falas += [Fala(f"INS-{i}", "insistente", "COMUM", f"ins {i}") for i in range(1, 5)]
    falas += [Fala(g.upper(), g, "COMUM", g) for g in GATILHOS]
    falas.append(Fala("T", "teste", "COMUM", "Não.[recusando] Nunca."))
    return Banco(falas, random.Random(2))


def criar():
    c = Comportamento(AREA, 64, banco(), random.Random(1))
    c.diretor.tick = lambda agora, ctx: None      # reações isoladas (diretor tem testes próprios)
    return c


def rodar(c, segundos, mouse=LONGE):
    s = None
    for _ in range(round(segundos / DT)):
        s = c.tick(DT, mouse)
    return s


def novo():
    c = criar()
    rodar(c, 12)        # abertura: sobe, pula, diz oi (gatilho abrir) e a fala some
    return c


def centro(c):
    x, y, w, h = c.cabeca()
    return x + w / 2, y + h / 2


def tocar(c, mouse=LONGE):
    x, y = centro(c)
    c.apertar(x, y)
    c.tick(DT, mouse)
    c.tick(DT, mouse)
    c.soltar_botao(x, y)


def texto(balao):
    return "".join(t for t, _ in balao.trechos)


def falas_novas(c, segundos, mexer_a_cada=30.0, dt=0.05):
    """Mouse longe, mexendo um pouco a cada `mexer_a_cada` s (a partir de 10 s).
    Devolve [(t, gatilho)] de cada fala nova. Passo maior: simula horas rápido."""
    eventos, ultimo = [], None
    for i in range(round(segundos / dt)):
        t = i * dt
        passo = int((t - 10) // mexer_a_cada) + 1 if t >= 10 else 0
        s = c.tick(dt, (100.0 + (passo % 2) * 20, 100.0))
        if s.balao is not None and s.balao.id != ultimo:
            ultimo = s.balao.id
            eventos.append((t, c.ultima_fala.gatilho))
    return eventos


def test_acerta_so_na_cabeca():
    c = novo()
    x, y = centro(c)
    assert c.acerta(x, y)
    assert not c.acerta(x + 200, y)
    assert not c.acerta(x, y - 120)


def test_atento_perto_sem_surpresa():
    c = novo()
    x, y = centro(c)
    humores = set()
    for _ in range(round(2 / DT)):
        s = c.tick(DT, (x + 100, y))
        humores.add(s.quadro.humor)
    assert s.quadro.humor == Humor.ATENTO
    assert Humor.SURPRESO not in humores
    s = rodar(c, 0.5)
    assert s.quadro.humor == Humor.ATENTO          # 1 s de folga
    s = rodar(c, 1.5)
    assert s.quadro.humor == Humor.NORMAL


def test_susto_quando_chega_rapido():
    c = novo()
    x, y = centro(c)

    def chegar():
        c.tick(DT, (x + 600, y))
        vistos = set()
        for _ in range(round(0.5 / DT)):
            c.tick(DT, (x + 50, y))
            vistos.add(c.animador.humor_alvo)
            vistos.add(c.animador.efeito_ativo)
        return vistos

    assert {Humor.SURPRESO, Efeito.SUSTO} & chegar()
    rodar(c, 2.5, (x + 600, y))
    assert not {Humor.SURPRESO, Efeito.SUSTO} & chegar()


def test_cutucadas_escalam():
    c = novo()
    ids, bravo = [], []
    for _ in range(7):
        tocar(c)
        s = rodar(c, 1.0)
        ids.append(c.ultima_fala.id)
        bravo.append(s.quadro.humor == Humor.BRAVO)
    assert ids[0].startswith("P-") and ids[1].startswith("P-")
    assert ids[2:6] == ["INS-1", "INS-2", "INS-3", "INS-4"]
    assert ids[6] == "EASTER"
    assert all(bravo[2:6]) and not any(bravo[:2])
    tocar(c)
    s = rodar(c, 0.6)
    assert c.ultima_fala.id == "EASTER"            # 8ª: calado
    assert s.quadro.humor == Humor.RECUSANDO


def test_clique_as_vezes_diz_cutucado():
    """'Ah, é você.' só cabe quando alguém clicou: no clique sai cutucado ou papo."""
    c = novo()
    c.banco = Banco([Fala("P", "papo", "COMUM", "papo"),
                     Fala("CUT", "cutucado", "COMUM", "Ah, é você.")], random.Random(3), memoria=0)
    ditos = []
    for _ in range(20):
        rodar(c, CUTUCADA_SEGUIDA_S + 2)               # espaçados: sempre o 1º clique
        tocar(c)
        rodar(c, 1.0)
        ditos.append(c.ultima_fala.gatilho)
    assert "cutucado" in ditos and "papo" in ditos


def test_cutucado_nao_sai_sozinho():
    c = novo()
    c.banco = Banco([Fala("CUT", "cutucado", "COMUM", "Ah, é você.")], random.Random(3))
    assert c.gatilho_espontaneo() != "cutucado"
    assert sozinho("papo_sozinho") and not sozinho("cutucado")


def test_cutucada_zera_depois_de_30s():
    c = novo()
    for _ in range(3):
        tocar(c)
        rodar(c, 1.0)
    assert c.ultima_fala.id == "INS-1"
    rodar(c, 31)
    tocar(c)
    rodar(c, 1.0)
    assert c.ultima_fala.id.startswith("P-")


def test_segurar_e_carinho():
    c = novo()
    x, y = centro(c)
    c.apertar(x, y)
    rodar(c, 0.7, (x, y))
    assert c.animador.corar and c.animador.efeito_ativo == Efeito.CORACOES
    assert c.ultima_fala.gatilho == "carinho"
    c.soltar_botao(x, y)
    rodar(c, 1.0, (x, y))
    assert c.ultima_fala.gatilho == "carinho"      # soltar não virou cutucada
    s = rodar(c, 0.5, (x, y))
    assert s.quadro.humor == Humor.FELIZ
    rodar(c, 4, LONGE)
    assert not c.animador.corar


def test_toque_durante_fala_completa():
    c = novo()
    assert c.dizer("teste")
    s = rodar(c, 0.4)
    assert "Nunca" not in texto(s.balao)
    tocar(c)
    s = c.tick(DT, LONGE)
    assert texto(s.balao) == "Não. Nunca."
    assert c.ultima_fala.id == "T"
    rodar(c, 1.0)
    for _ in range(2):                             # o toque não contou:
        tocar(c)                                   # 1ª e 2ª ainda são papo
        rodar(c, 1.0)
        assert c.ultima_fala.id.startswith("P-")
    tocar(c)
    rodar(c, 1.0)
    assert c.ultima_fala.id == "INS-1"


def test_arrastar_e_jogar():
    c = novo()
    x, y = centro(c)
    y0 = c.tick(DT, LONGE).y
    c.apertar(x, y)
    c.tick(DT, (x, y))
    c.mover(x + 50, y - 50)
    c.tick(DT, (x + 50, y - 50))
    c.mover(x + 100, y - 300)
    s = rodar(c, 0.5, (x + 100, y - 300))
    assert c.mundo.estado == "arrastado" and s.quadro.humor == Humor.PEGO
    assert s.y < y0 - 250
    c.soltar_botao(x + 100, y - 300)
    s = rodar(c, 4, (x + 100, y - 300))
    assert c.mundo.estado == "chao" and s.y == pytest.approx(y0)
    assert s.quadro.humor == Humor.NORMAL


def test_chacoalhar_fica_tonto():
    c = novo()
    x, y = centro(c)
    c.apertar(x, y)
    c.tick(DT, (x, y))
    vistos = set()
    for i in range(40):
        px = x + (60 if i % 2 else -60)
        c.mover(px, y - 200)
        c.tick(1 / 30, (px, y - 200))
        vistos.add(c.animador.humor_alvo)
    assert Humor.ERRO in vistos                    # zonzo de verdade: olhos em espiral
    assert c.ultima_fala.gatilho == "tonto"


def test_falas_de_tonto_nao_trocam_a_espiral_por_confuso():
    import os
    from blip_desktop.falas import carregar_falas
    raiz = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    falas = carregar_falas(os.path.join(raiz, "falas_desktop.md"))
    for f in falas:
        if f.gatilho == "tonto":
            assert "[confuso]" not in f.texto, f.texto


def test_ciclo_de_sono():
    c = novo()
    c.tick(DT, (130.0, 100.0))                     # mexeu: zera o parado
    s = rodar(c, 91, (130.0, 100.0))
    assert s.quadro.humor == Humor.SONOLENTO
    s = rodar(c, 90, (130.0, 100.0))
    assert s.quadro.humor == Humor.DORMINDO
    c.tick(DT, (300.0, 100.0))                     # mexeu o mouse
    s = rodar(c, 0.5, (300.0, 100.0))
    assert s.quadro.humor == Humor.SONOLENTO
    s = rodar(c, 3, (300.0, 100.0))
    assert s.quadro.humor == Humor.NORMAL


def test_clique_acorda_com_susto():
    c = novo()
    c.tick(DT, (130.0, 100.0))
    s = rodar(c, 182, (130.0, 100.0))
    assert s.quadro.humor == Humor.DORMINDO
    tocar(c, (130.0, 100.0))
    vistos = set()
    for _ in range(round(0.5 / DT)):
        vistos.add(c.tick(DT, (130.0, 100.0)).quadro.humor)
    assert Humor.SURPRESO in vistos
    assert c.ultima_fala.gatilho == "acordou"


def test_espontanea_com_recuo():
    c = novo()
    ev = falas_novas(c, 1800)
    papos = [t for t, g in ev if g == "papo"]
    assert len(papos) == 2
    assert papos[0] <= 601
    assert papos[1] - papos[0] >= 1200
    tocar(c)                                       # clique zera o recuo
    ev = falas_novas(c, 700)
    depois = [t for t, g in ev if g == "papo" and t > 5]
    assert depois and 595 <= depois[0] <= 610


def test_mouse_mexendo_nao_fala_sozinho():
    c = novo()
    for i in range(round(600 / 0.05)):
        s = c.tick(0.05, (100.0 + (i % 2) * 3, 100.0))
        assert s.balao is None


def test_marca_da_fala_muda_rosto():
    c = novo()
    assert c.dizer("teste")
    humores = [c.tick(DT, LONGE).quadro.humor for _ in range(round(1.5 / DT))]
    assert Humor.RECUSANDO in humores
    s = rodar(c, 2.5)
    assert s.quadro.humor == Humor.NORMAL


def test_silenciado_sem_balao_espontaneo():
    c = novo()
    c.silenciar(True)
    ev = falas_novas(c, 600)
    assert ev == []
    tocar(c)
    s = rodar(c, 0.5)
    assert s.balao is None
    assert not c.dizer("papo")


def test_abrir_sobe_e_diz_ola():
    c = criar()
    s0 = c.tick(DT, LONGE)
    assert s0.recorte is not None and s0.escondido
    assert rodar(c, 0.3).escondido                 # espera um instante escondido
    s = rodar(c, 3)
    assert s.recorte is None and not s.escondido
    assert s0.y > s.y + 40
    assert c.ultima_fala is not None and c.ultima_fala.gatilho == "abrir"


def test_chamar_volta_pro_meio():
    c = novo()
    x, y = centro(c)
    c.apertar(x, y)
    c.tick(DT, (x, y))
    c.mover(x - 600, y - 400)
    rodar(c, 0.3, (x - 600, y - 400))
    c.soltar_botao(x - 600, y - 400)
    rodar(c, 3)
    assert c.mundo.x < 600
    c.chamar()
    rodar(c, 3)
    assert c.mundo.x == pytest.approx(960) and c.mundo.estado == "chao"
    assert c.ultima_fala.gatilho == "chamado"


def test_balao_so_aparece_com_a_primeira_letra():
    c = novo()
    assert c.dizer("teste")
    s = c.tick(DT, LONGE)
    assert s.balao is None                         # 300 ms antes da 1ª letra
    s = rodar(c, 0.35)
    assert s.balao is not None and texto(s.balao).startswith("N")


def test_a_noite_parte_das_falas_espontaneas_e_de_noite():
    c = novo()
    c.hora = 23
    vistos = [c.gatilho_espontaneo() for _ in range(200)]
    assert 40 < vistos.count("noite") < 120 and "papo" in vistos
    c.hora = 12
    assert {c.gatilho_espontaneo() for _ in range(200)} == {"papo"}


def jogar_de_lado(c, altura=400, forte=False):
    """Segura o Blip `altura` px acima do chão e dá um peteleco rápido para o lado (`forte`:
    passa de JOGADA_FORTE)."""
    x, y = centro(c)
    dx = 150 if forte else 60
    c.apertar(x, y)
    c.tick(DT, (x, y))
    c.mover(x, y - altura)
    rodar(c, 0.3, (x, y - altura))
    c.mover(x + dx, y - altura)
    c.tick(DT, (x + dx, y - altura))
    c.soltar_botao(x + dx, y - altura)


def jogar_para_cima(c):
    """Arrasto rápido para cima e solta no meio do movimento."""
    x, y = centro(c)
    c.apertar(x, y)
    c.tick(DT, (x, y))
    for i in range(1, 6):
        c.mover(x, y - 40 * i)
        c.tick(DT, (x, y - 40 * i))
    c.soltar_botao(x, y - 200)


def test_jogado_alto_freia_com_a_helice():
    c = novo()
    c._sortear_freio = lambda: True
    jogar_de_lado(c, 400)
    rodar(c, 0.2)
    assert c.mundo.estado == "helice"
    assert c.ultima_fala is not None and c.ultima_fala.gatilho == "freio"
    rodar(c, 6)
    assert c.mundo.estado == "chao" and c.ultima_fala.gatilho == "freio"   # não diz "jogado"


def test_jogado_sem_sorte_cai_normal():
    c = novo()
    c._sortear_freio = lambda: False
    jogar_de_lado(c, 400)
    estados = set()
    for _ in range(round(3 / DT)):
        c.tick(DT, LONGE)
        estados.add(c.mundo.estado)
    assert "helice" not in estados
    assert c.ultima_fala is None or c.ultima_fala.gatilho != "freio"


def test_jogado_baixo_nao_freia():
    c = novo()
    c._sortear_freio = lambda: True
    jogar_de_lado(c, 100)
    rodar(c, 0.5)
    assert c.mundo.estado != "helice"


def test_mexendo_no_mouse_uma_hora_nao_sai_voando():
    """O voo sozinho saiu: o passeio voando é um ato do diretor, e com a pessoa mexendo no
    mouse (foco) não sai ato nenhum."""
    from blip_desktop.diretor import Evento
    c = Comportamento(AREA, 64, banco(), random.Random(1))
    vistos = set()
    x, dt = 100.0, 0.05
    for i in range(round(3600 / dt)):                # 1 h mexendo no mouse de vez em quando
        if i % 20 == 0:
            x = 300.0 if x == 100.0 else 100.0
        c.tick(dt, (x, 100.0))
        if c.diretora.ativa is not None:
            vistos.add(c.diretora.ativa)
    assert Evento.PASSEIO_VOANDO not in vistos


def revelado(c, id):
    """Ganha o chapéu já com a cena de chapéu novo vista (sai da fila sem ir para a cabeça)."""
    c.colecao.ganhar(id)
    c.colecao.pendentes.remove(id)


def test_inventario_mostra_so_chapeus_ganhos():
    c = novo()
    assert c.itens_acessorios() == [] and "acessorios" not in [n for n, _ in c.itens_menu()]
    revelado(c, "touca"); revelado(c, "cartola")
    nomes = [n for n, _ in c.itens_menu()]
    assert nomes[-1] == "acessorios" and not any(n.startswith("chapeu:") for n in nomes)
    assert [n for n, _ in c.itens_acessorios()] == ["chapeu:touca"]          # cartola: desconhecido


def test_pegar_chapeu_do_menu():
    c = novo()
    assert c.pegar_do_menu("chapeu:coroa", 300, 300) is None          # não ganho
    revelado(c, "coroa")
    ident = c.pegar_do_menu("chapeu:coroa", 300, 300)
    assert ident is not None and "chapeu:coroa" in c.nomes_fora()


# ------------------------------------------------------------------ chapéu na cabeça
def com_chapeu(id="touca"):
    c = novo()
    c.colecao.ganhar(id); c.colecao.cena_feita(id, 0)
    c.vestir_chapeu(id, pop=False)
    rodar(c, 1)
    return c


def chapeus_soltos(c):
    return [s for s in c.tick(DT, LONGE).soltos if s.nome == "chapeu"]


def ponto_do_chapeu(c):
    """Centro da caixa do chapéu na cabeça, na tela."""
    x, y, w, h = c.caixa_chapeu()
    return x + w / 2, y + h / 2


def ultimo_solto(c):
    return max(c._soltos)


def test_jogado_para_cima_cai_o_chapeu_e_ele_busca():
    c = com_chapeu()
    jogar_para_cima(c)
    assert c.chapeu.lugar == "fora" and len(chapeus_soltos(c)) == 1
    rodar(c, 20)
    assert c.chapeu.lugar == "cabeca" and chapeus_soltos(c) == []
    assert c.colecao.cabeca == "touca"


def test_jogado_de_lado_nao_cai():
    c = com_chapeu()
    jogar_de_lado(c)
    assert c.chapeu.lugar in ("cabeca", "mao")


def test_voo_leva_na_mao_e_repoe():
    from blip_desktop.diretor import Evento
    c = com_chapeu()
    c.encenar(Evento.PASSEIO_VOANDO)
    rodar(c, 1.5)
    assert c.chapeu.lugar == "mao"
    rodar(c, 40)
    assert c.chapeu.lugar == "cabeca"


def test_dar_chapeu_troca():
    c = com_chapeu("touca"); revelado(c, "coroa")
    ident = c.pegar_do_menu("chapeu:coroa", c.mundo.x, c.mundo.y - 30)
    c.soltar_solto(ident, c.mundo.x, c.mundo.y - 30)
    rodar(c, 0.5)
    assert c.colecao.dono == "coroa" and c.chapeu.modelo == "coroa"
    assert "chapeu:touca" not in c.nomes_fora()


def test_tirar_e_guardar_deixa_sem_chapeu():
    c = com_chapeu()
    c.zona_guardar = lambda gx, gy: gy < 50
    x, y = ponto_do_chapeu(c)
    assert c.acerta(x, y)
    c.apertar(x, y); c.mover(x, 20); c.soltar_botao(x, 20)
    rodar(c, 30)
    assert c.colecao.dono == "" and c.colecao.cabeca == "" and c.chapeu.lugar == "fora"


def test_chapeu_na_cabeca_e_na_mao_esta_fora_do_inventario():
    c = com_chapeu()
    assert "chapeu:touca" in c.nomes_fora()
    c.chapeu.para_mao()
    assert "chapeu:touca" in c.nomes_fora()


def test_chapeu_puxado_e_largado_no_chao_ele_busca():
    c = com_chapeu()
    x, y = ponto_do_chapeu(c)
    c.apertar(x, y)
    longe = c.mundo.x + 400
    c.mover(longe, 600); rodar(c, 0.5); c.soltar_botao(longe, 600)       # parado: só cai
    assert c.chapeu.lugar == "fora" and "chapeu:touca" in c.nomes_fora()
    rodar(c, 20)
    assert c.chapeu.lugar == "cabeca" and chapeus_soltos(c) == []
    assert c.colecao.cabeca == "touca"


def test_chapeu_do_menu_esquecido_ele_veste_se_esta_sem():
    c = novo()
    revelado(c, "coroa")
    x = c.mundo.x + 300
    ident = c.pegar_do_menu("chapeu:coroa", x, 900)
    c.mover_solto(ident, x, 900)
    c.soltar_solto(ident, x, 900)
    rodar(c, 30)
    assert c.chapeu.lugar == "fora"
    rodar(c, 30)
    assert c.chapeu.lugar == "cabeca" and c.chapeu.modelo == "coroa"
    assert c.colecao.cabeca == "coroa" and c.colecao.dono == ""


def test_guardar_segundo_chapeu_mostra_o_chapeu_na_mao():
    c = com_chapeu("touca"); revelado(c, "coroa")
    x = c.mundo.x + 300
    ident = c.pegar_do_menu("chapeu:coroa", x, 900)
    c.mover_solto(ident, x, 900)
    c.soltar_solto(ident, x, 900)
    vistos = set()
    for _ in range(round(70 / DT)):
        s = c.tick(DT, LONGE)
        if s.mao is not None:
            vistos.add((s.mao[0], s.mao[1].get("modelo")))
        if "chapeu:coroa" not in c.nomes_fora():
            break
    assert ("chapeu", "coroa") in vistos
    assert c.chapeu.modelo == "touca" and c.chapeu.lugar == "cabeca"


# ------------------------------------------------------------------ memória, segredos e cenas de chapéu
def test_setima_cutucada_da_bone():
    c = novo()
    for _ in range(7):
        tocar(c); rodar(c, 1.0)                        # (com menos, o toque só completa a fala)
    assert c.ultima_fala.gatilho == "easter"          # o 7º continua dizendo "absolutamente nada"
    assert "bone_cutuque" in c.colecao.ganhos
    rodar(c, 25)                                      # (o chapéu novo espera a pausa de 15 s)
    assert c.chapeu.modelo == "bone_cutuque" and c.colecao.pendentes == []
    assert c.colecao.cabeca == "bone_cutuque"


def test_natal_ganha_gorro_quando_livre():
    c = novo(); c.definir_agora(datetime(2026, 12, 25, 9))
    rodar(c, 70)
    assert "gorro_natal" in c.colecao.ganhos and c.chapeu.modelo == "gorro_natal"


def inicios_da_cena(c, segundos, ev_nome="CHAPEU_NOVO", mouse=LONGE, ver=None):
    """Roda e conta quantas vezes a cena começou (ver(saida) a cada quadro)."""
    n, antes = 0, None
    for _ in range(round(segundos / DT)):
        s = c.tick(DT, mouse)
        agora = c.diretora.ativa.name if c.diretora.ativa is not None else None
        if agora == ev_nome and antes != ev_nome:
            n += 1
        antes = agora
        if ver is not None:
            ver(s)
    return n


def test_pendente_espera_acordar():
    c = novo(); c._sono = "dormindo"
    c.colecao.ganhar("touca")
    rodar(c, 5, mouse=None)
    assert c.colecao.pendentes == ["touca"]
    tocar(c)                                          # acorda
    assert inicios_da_cena(c, 20) == 1                # roda uma vez só
    assert c.chapeu.modelo == "touca" and c.chapeu.lugar == "cabeca"
    assert c.colecao.pendentes == [] and c.colecao.cabeca == "touca"


def test_pendente_espera_arrasto_e_tela_cheia():
    from blip_desktop.tela_win import InfoJanela
    c = novo()
    c.colecao.ganhar("touca")
    x, y = centro(c)
    c.apertar(x, y); c.tick(DT, (x, y)); c.mover(x, y - 100)
    rodar(c, 3, (x, y - 100))                         # pendurado no mouse
    assert c.colecao.pendentes == ["touca"] and c.diretora.ativa is None
    c.soltar_botao(x, y - 100)
    c.definir_janela_ativa(InfoJanela(20, c.monitor, False, False, "UnityWndClass"))
    rodar(c, 5)
    assert c.colecao.pendentes == ["touca"] and c.diretora.ativa is None
    c.definir_janela_ativa(None)                      # a tela cheia acabou
    assert inicios_da_cena(c, 20) == 1
    assert c.chapeu.modelo == "touca" and c.colecao.pendentes == []


def test_chapeu_novo_silenciado_sem_balao():
    c = novo()
    c.banco = Banco([Fala("N", "chapeu_novo_touca", "COMUM", "Hm.")], random.Random(1))
    c.silenciar(True)
    c.colecao.ganhar("touca")
    baloes = []
    assert inicios_da_cena(c, 10, ver=lambda s: baloes.append(s.balao)) == 1
    assert c.diretora.ativa is None and all(b is None for b in baloes)
    assert c.chapeu.modelo == "touca" and c.colecao.pendentes == []


def test_virada_do_ano_com_ele_aberto():
    c = criar(); c.definir_agora(datetime(2026, 12, 31, 23, 58))
    rodar(c, 25)                                      # checagem dos 5 s: ganha o cone; a cena roda
    assert c.chapeu.modelo == "cone_ano_novo" and c.colecao.cabeca == "cone_ano_novo"
    dias = c.memoria.valor("dias")
    c.definir_agora(datetime(2027, 1, 1, 0, 1)); rodar(c, 20)
    assert c.memoria.valor("dias") == dias + 1
    assert c.chapeu.modelo == "cone_ano_novo" and c.colecao.cabeca == "cone_ano_novo"


def test_sorteio_da_coroa_volta_no_dia_seguinte_sem_reabrir():
    c = criar(); c.definir_agora(datetime(2026, 7, 1, 23, 50))
    c._sortear = lambda: 0.5                          # o sorteio do dia não sai
    rodar(c, 70)
    c._sortear = lambda: 0.0                          # sairia, mas hoje já sorteou
    rodar(c, 60)
    assert "coroa" not in c.colecao.ganhos
    c.definir_agora(datetime(2026, 7, 2, 0, 1))       # meia-noite: sorteio novo
    rodar(c, 60)
    assert "coroa" in c.colecao.ganhos


def test_sono_longo_que_cruza_a_meia_noite_conta_um_dia():
    from blip_desktop.memoria import SONO_LONGO_S
    c = novo(); c.definir_agora(datetime(2026, 7, 1, 23, 50))
    c._sono = "dormindo"
    rodar(c, 1, mouse=None)
    c._dormiu_em -= SONO_LONGO_S                      # passou da meia hora antes da meia-noite
    rodar(c, 0.5, mouse=None)
    assert c.memoria.valor("dias_sono_longo") == 1
    c.definir_agora(datetime(2026, 7, 2, 0, 10)); rodar(c, 0.5, mouse=None)
    rodar(c, 1, mouse=(500.0, 500.0)); rodar(c, 3, mouse=(520.0, 500.0))   # acorda no outro dia
    assert c._sono != "dormindo" and c.memoria.valor("sono_seguido_s") >= SONO_LONGO_S
    assert c.memoria.valor("dias_sono_longo") == 1


def test_meia_noite_conta_dia_e_troca_chapeu():
    c = novo(); c.colecao.ganhar("gorro_natal"); c.colecao.cena_feita("gorro_natal", 0)
    c.colecao.ganhar("touca"); c.colecao.cena_feita("touca", 0); c.colecao.dar("touca", 0)
    c.definir_agora(datetime(2026, 12, 23, 23, 59)); rodar(c, 2)
    dias = c.memoria.valor("dias")
    c.definir_agora(datetime(2026, 12, 24, 0, 1)); rodar(c, 30)
    assert c.memoria.valor("dias") == dias + 1 and c.chapeu.modelo == "gorro_natal"
    assert c.colecao.cabeca == "gorro_natal" and c.colecao.dono == "touca"


def test_arremesso_conta_e_comenta_marco():
    c = novo(); c.memoria.contar("arremessos", 9)
    c.banco._por["memoria_arremessos"] = [Fala("MA", "memoria_arremessos", "COMUM", "{quantos}.")]
    # (sem a fala o marco fica pendente: só conta como comentado o que foi dito)
    jogar_de_lado(c, forte=True); rodar(c, 15)
    assert c.memoria.valor("arremessos") == 10
    rodar(c, 30)
    assert c.memoria.marco_pendente() is None


def test_marco_fala_com_o_numero():
    c = novo()
    c.banco = Banco([Fala("M", "memoria_carinhos", "COMUM", "Carinho {quantos}.")], random.Random(1))
    c.memoria.contar("carinhos", 10)
    rodar(c, 3)
    assert c.ultima_fala is not None and c.ultima_fala.texto == "Carinho 10."
    assert c.memoria.marco_pendente() is None


def test_um_marco_por_vez_com_folga():
    c = novo()
    c.banco = Banco([Fala("MA", "memoria_arremessos", "COMUM", "A."),
                     Fala("MC", "memoria_carinhos", "COMUM", "C.")], random.Random(1))
    c.memoria.contar("arremessos", 10); c.memoria.contar("carinhos", 10)
    rodar(c, 5)
    assert c.memoria.marco_pendente() == ("carinhos", 10)       # o segundo espera a folga
    c._marco_em -= 600                                          # (passaram os 10 min)
    rodar(c, 3)
    assert c.memoria.marco_pendente() is None


def test_cutucadas_e_carinhos_contam():
    c = novo()
    tocar(c); rodar(c, 1)
    assert c.memoria.valor("cutucadas") == 1
    x, y = centro(c)
    c.apertar(x, y); rodar(c, 1); c.soltar_botao(x, y)
    assert c.memoria.valor("carinhos") == 1


def test_carta_aceita_conta():
    c = novo()
    assert c.chegou_carta("ana", [], "carta")
    assert c.memoria.valor("cartas") == 1


def test_sono_conta_ao_acordar_e_sono_longo_sem_acordar():
    from blip_desktop.memoria import SONO_LONGO_S
    c = novo(); c._sono = "dormindo"
    rodar(c, 1, mouse=None)
    c._dormiu_em -= SONO_LONGO_S                          # dormindo há meia hora
    rodar(c, 0.5, mouse=None)
    assert c._sono == "dormindo" and c.memoria.valor("dias_sono_longo") == 1
    rodar(c, 1, mouse=(500.0, 500.0)); rodar(c, 3, mouse=(520.0, 500.0))
    assert c._sono != "dormindo" and c.memoria.valor("sono_seguido_s") >= SONO_LONGO_S
    assert c.memoria.valor("dias_sono_longo") == 1


def test_segredos_checados_logo_depois_de_abrir_e_a_cada_minuto():
    c = criar()
    vistos = []
    original = c._segredos_passo
    c._segredos_passo = lambda evento=None: vistos.append((round(c.agora), evento)) or original(evento)
    rodar(c, 130)
    assert [t for t, _ in vistos] == [5, 65, 125] and all(e is None for _, e in vistos)


def test_derrubar_chapeu_sem_caixa_nao_quebra():
    c = novo()
    c.vestir_chapeu("chapeu_do_futuro", pop=False)          # modelo sem desenho (versão mais nova)
    rodar(c, 0.5)
    jogar_para_cima(c)
    assert c.chapeu.lugar == "fora" and any(s.nome == "chapeu" for s in c.tick(DT, LONGE).soltos)


def test_chapeu_no_chao_sobrevive_a_tela_cheia():
    from blip_desktop.tela_win import InfoJanela
    c = com_chapeu()
    jogar_para_cima(c)
    rodar(c, 1.5)
    assert len(chapeus_soltos(c)) == 1
    c.definir_janela_ativa(InfoJanela(20, c.monitor, False, False, "UnityWndClass"))
    rodar(c, 2)
    assert len(chapeus_soltos(c)) == 1 and c.colecao.cabeca == "touca"


def test_pendente_que_ja_esta_na_tela_sai_da_fila():
    from blip_desktop.diretor import Evento
    c = novo()
    revelado(c, "coroa")                               # (o pendente não sai do inventário: aqui
    ident = c.pegar_do_menu("chapeu:coroa", c.mundo.x + 300, 900)   # ele já estava fora)
    c.soltar_solto(ident, c.mundo.x + 300, 900)
    c.colecao.pendentes.append("coroa")
    rodar(c, 17)                                       # (a fila só anda na pausa de 15 s)
    assert c.colecao.pendentes == [] and c.colecao.cabeca == ""
    assert c.diretora.ativa != Evento.CHAPEU_NOVO


def test_pendente_que_ja_esta_na_cabeca_conta_como_feito():
    from blip_desktop.diretor import Evento
    c = novo()
    c.colecao.ganhar("touca")
    c.vestir_chapeu("touca", pop=False)
    rodar(c, 4)                                        # (a fila só anda na pausa de 15 s)
    assert c.colecao.pendentes == [] and c.colecao.cabeca == "touca"
    assert c.diretora.ativa != Evento.CHAPEU_NOVO


# ------------------------------------------------------------------ revisão final: troca, pendentes e puxão
def test_troca_sorteada_nao_poe_chapeu_em_quem_o_dono_deixou_sem():
    from blip_desktop.diretor import Evento
    c = com_chapeu("touca")
    c.colecao.ganhar("coroa"); c.colecao.cena_feita("coroa", c.dia)
    c.colecao.vestir("touca", c.dia)
    c.vestir_chapeu("touca", pop=False)
    rodar(c, 1)
    c.zona_guardar = lambda gx, gy: gy < 50          # o dono puxa o chapéu e larga no inventário
    x, y = ponto_do_chapeu(c)
    c.apertar(x, y); c.mover(x, 20); c.soltar_botao(x, 20)
    rodar(c, 5)
    assert c.chapeu.lugar == "fora" and c.colecao.cabeca == ""
    assert Evento.TROCAR_CHAPEU not in c._contexto().permitidos
    assert c.consumir_troca() is None
    c.diretora.iniciar(Evento.TROCAR_CHAPEU, c)
    rodar(c, 5)
    assert c.chapeu.lugar == "fora" and c.colecao.cabeca == ""


def test_troca_sorteada_com_chapeu_na_cabeca_continua():
    from blip_desktop.diretor import Evento
    c = com_chapeu("touca")
    c.colecao.ganhar("coroa"); c.colecao.cena_feita("coroa", c.dia)
    c.colecao.vestir("touca", c.dia)
    c.vestir_chapeu("touca", pop=False)
    rodar(c, 1)
    assert Evento.TROCAR_CHAPEU in c._contexto().permitidos
    assert c.consumir_troca() == ("coroa", "chapeu_troca", True)


def test_chapeu_pendente_nao_aparece_no_inventario_ate_a_cena():
    from blip_desktop.diretor import Evento
    c = com_chapeu("touca")
    c._sono = "dormindo"                               # a cena espera ele acordar
    c.colecao.ganhar("coroa")
    nomes = [n for n, _ in c.itens_acessorios()]
    assert "chapeu:coroa" not in nomes and "chapeu:touca" in nomes
    assert c.pegar_do_menu("chapeu:coroa", c.mundo.x + 300, 900) is None
    assert Evento.TROCAR_CHAPEU not in c._contexto().permitidos   # só um chapéu revelado
    assert c.consumir_troca() is None
    c._sono = "acordado"
    rodar(c, 15)
    assert c.colecao.pendentes == [] and c.chapeu.modelo == "coroa"
    assert "chapeu:coroa" in [n for n, _ in c.itens_acessorios()]


def test_puxar_chapeu_quando_a_cena_cancelada_tira_ele_nao_quebra():
    from blip_desktop.diretor import Evento
    c = com_chapeu()
    c.guarda_roupa.troca = ("", "", False)                       # troca do dia para "sem chapéu"
    assert c.diretora.iniciar(Evento.TROCAR_CHAPEU, c)
    c.tick(DT, LONGE)
    assert c.chapeu.lugar == "cabeca"
    x, y = ponto_do_chapeu(c)
    c.apertar(x, y)                                    # cancela a cena; o finally tira o chapéu
    assert c._puxando is None and c.diretora.ativa is None
    c.soltar_botao(x, y)


def test_com_o_inventario_aberto_ele_nao_comeca_nada():
    from blip_desktop.diretor import Evento
    c = novo()
    c.diretor.tick = lambda agora, ctx: Evento.PASSEIO_VOANDO
    c.inventario_aberto = True
    assert not c.livre
    rodar(c, 3)
    assert c.diretora.ativa is None and c.mundo.estado == "chao"
    c.inventario_aberto = False
    rodar(c, 0.2)
    assert c.diretora.ativa is not None                  # fechou: aí sim


# ------------------------------------------------------------ recolhimento (reunião)
def test_microfone_em_uso_sem_balao_nem_cena():
    from blip_desktop.diretor import Evento
    c = novo()
    c.diretor.tick = lambda agora, ctx: Evento.OLHAR_EM_VOLTA
    c.definir_sinais(microfone=True)
    rodar(c, 30)
    assert c.diretora.ativa is None                 # nada começa sozinho
    tocar(c)
    assert rodar(c, 0.5).balao is None
    assert not c.dizer("papo")


def test_reuniao_corta_a_cena_e_a_fala():
    from blip_desktop.diretor import Evento
    c = novo()
    c.dizer("papo")
    c.diretora.iniciar(Evento.OLHAR_EM_VOLTA, c)
    c.definir_sinais(aviso="apresentacao")
    s = rodar(c, 0.2)
    assert c.diretora.ativa is None and s.balao is None


def test_teams_na_frente_recolhe():
    from blip_desktop.tela_win import InfoJanela
    c = novo()
    c.definir_janela_ativa(InfoJanela(30, (100, 100, 800, 600), False, False, "x", exe="ms-teams.exe"))
    rodar(c, 0.2)
    assert c.recolhimento.quieto and not c.dizer("papo")


def test_saindo_de_reuniao_longa_ele_comenta():
    from blip_desktop.recolhimento import MIN_REUNIAO_S, SAIDA_S
    c = novo()
    c.definir_sinais(microfone=True)
    for i in range(int(MIN_REUNIAO_S) + 2):         # a pessoa mexe no mouse na reunião: acordado
        rodar(c, 1, mouse=(100.0 + 40 * (i % 2), 100.0))
    c.definir_sinais(microfone=False)
    rodar(c, SAIDA_S + 0.5)
    assert not c.recolhimento.quieto
    assert c.ultima_fala is not None and c.ultima_fala.gatilho == "reuniao_fim"


# ------------------------------------------------------------ teclado (atividade)
def _digitando(c, segundos):
    for _ in range(int(segundos)):
        c.definir_ocioso(0.3)                       # alguém digitando, mouse parado
        rodar(c, 1)


def test_digitando_com_mouse_parado_nao_dorme():
    from blip_desktop.comportamento import DORMINDO_S
    c = novo()
    _digitando(c, DORMINDO_S + 20)
    assert c._sono == "acordado"


def test_sem_digitar_dorme_como_antes():
    from blip_desktop.comportamento import DORMINDO_S
    c = novo()
    for _ in range(int(DORMINDO_S) + 20):
        c.definir_ocioso(None)
        rodar(c, 1)
    assert c._sono == "dormindo"


def test_voltar_a_digitar_acorda():
    from blip_desktop.comportamento import DORMINDO_S
    c = novo()
    rodar(c, DORMINDO_S + 20)
    assert c._sono == "dormindo"
    c.definir_ocioso(500.0)
    rodar(c, 1)
    c.definir_ocioso(0.1)
    rodar(c, 3)
    assert c._sono != "dormindo"


# ------------------------------------------------------------ atalho: esconder já
def test_guardar_esconde_na_hora_e_chamar_traz():
    c = novo()
    c.dizer("papo")
    assert c.alternar_guardado() is True
    s = rodar(c, 1.5)
    assert s.escondido and s.balao is None and c.guardado
    assert not c.dizer("papo")
    assert c.alternar_guardado() is False
    s = rodar(c, 4)
    assert not s.escondido and not c.guardado


def test_guardado_sobrevive_a_leitura_da_janela():
    from blip_desktop.tela_win import InfoJanela
    c = novo()
    c.alternar_guardado()
    c.definir_janela_ativa(InfoJanela(30, (100, 100, 800, 600), False, False, "x", exe="notepad.exe"))
    assert rodar(c, 1.5).escondido


def test_economia_chega_ao_diretor():
    c = criar()
    assert c._contexto().economia is False
    c.economia = True
    assert c._contexto().economia is True


# ------------------------------------------------------------ foco: teclado conta, não só o mouse
def _com_diretor():
    """Com o diretor de verdade (o `criar` desliga), contando cenas e falas sozinho."""
    from blip_desktop.diretor import _ENTRADA, Categoria
    from blip_desktop.folego import sozinho
    c = Comportamento(AREA, 64, banco(), random.Random(1))
    rodar(c, 12)
    c.atos, c.falas_sozinho = [], []
    iniciar, falar = c.diretora.iniciar, c._falar

    def contar_cena(ev, ator):
        ok = iniciar(ev, ator)
        if ok and ev in _ENTRADA and _ENTRADA[ev].cat == Categoria.ATO:
            c.atos.append(ev)
        return ok

    def contar_fala(f):
        if sozinho(f.gatilho) or f.gatilho == "papo":
            c.falas_sozinho.append(f.gatilho)
        falar(f)

    c.diretora.iniciar, c._falar = contar_cena, contar_fala
    return c


def test_digitando_com_mouse_parado_nao_comeca_ato_nem_fala_sozinho():
    c = _com_diretor()
    for _ in range(15 * 60):                          # 15 min digitando, mouse parado longe
        c.definir_ocioso(0.0)
        rodar(c, 1)
    assert c.atos == [] and c.falas_sozinho == []
    assert c._contexto().ocioso_s < 1.5


def test_mouse_parado_e_teclado_parado_atos_voltam():
    c = _com_diretor()
    for i in range(30 * 60):                          # ausente: o ocioso só sobe
        c.definir_ocioso(float(i))
        rodar(c, 1)
    assert c.atos


# ------------------------------------------------------------ sossegar por 1 hora
def test_sossegado_nada_comeca_e_nada_e_dito_sozinho_mas_o_clique_vale():
    from blip_desktop.diretor import Evento
    c = novo()
    c.diretor.tick = lambda agora, ctx: Evento.ACENAR
    c.sossegar(True)
    assert 0 < c.sossego_restante <= 3600
    falas = []
    for i in range(30 * 60):                          # 30 min, mexendo no mouse a cada 30 s
        s = rodar(c, 1, mouse=(100.0 + 20 * (i // 30 % 2), 100.0))
        assert c.diretora.ativa is None
        if s.balao is not None:
            falas.append(c.ultima_fala.gatilho)
    assert falas == []
    tocar(c)                                          # o que a pessoa provoca continua
    s = rodar(c, 0.5)
    assert s.balao is not None and c.ultima_fala.gatilho == "papo"


def test_sossego_acaba_sozinho_e_volta_sem_fala():
    """Sossegado mais que o intervalo da fala sozinho: quando acaba, ele não fala na hora."""
    from blip_desktop.diretor import Evento
    c = novo()
    c.diretor.tick = lambda agora, ctx: None
    c.sossegar(True)
    c.sossego.ligar(c.agora, duracao_s=700.0)        # encurta para o teste
    vistos = []
    for i in range(700 + 120):                        # mexe no mouse a cada 30 s: acordado e em pausa
        if rodar(c, 1, mouse=(100.0 + 20 * (i // 30 % 2), 100.0)).balao is not None:
            vistos.append(c.ultima_fala.gatilho)
    assert c.sossego_restante == 0 and vistos == []
    c.diretor.tick = lambda agora, ctx: Evento.ACENAR
    rodar(c, 0.5)
    assert c.diretora.ativa is not None               # voltou ao normal


def test_sossegar_cala_e_para_a_cena_e_desligar_volta():
    from blip_desktop.diretor import Evento
    c = novo()
    c.dizer("papo")
    c.diretora.iniciar(Evento.OLHAR_EM_VOLTA, c)
    c.sossegar(True)
    s = rodar(c, 0.5)
    assert c.diretora.ativa is None and s.balao is None
    c.sossegar(False)
    assert c.sossego_restante == 0


def test_pouso_do_mundo_achata_pela_velocidade_da_queda():
    """O "pousou" do mundo vira um achatamento no animador: queda alta achata mais (com teto)."""
    def menor_sy(v):
        c = novo()
        c._evento("pousou", v)
        return min(rodar_quadros(c, 0.3))
    alta, baixa = menor_sy(2000.0), menor_sy(300.0)
    assert alta < baixa < 0.995
    assert menor_sy(9000.0) == pytest.approx(alta, abs=0.005)       # teto
    assert menor_sy(0.0) > 0.99                                     # pouso sem queda: nada


def rodar_quadros(c, segundos):
    return [c.tick(DT, LONGE).quadro.rosto.sy for _ in range(round(segundos / DT))]


# ------------------------------------------------------------------ nada que ele começa sozinho sai digitando
def rodar_ocioso(c, segundos, ocioso, mouse=LONGE):
    """Roda com o Windows dizendo `ocioso` s sem tecla (12 s: pausa para o foco de 10 s, não para
    a regra dos 15 s; 20 s: pausa). Devolve as cenas que começaram."""
    vistas, antes = [], None
    for _ in range(round(segundos / DT)):
        c.definir_ocioso(ocioso)
        c.tick(DT, mouse)
        agora = c.diretora.ativa
        if agora is not None and agora != antes:
            vistas.append(agora.name)
        antes = agora
    return vistas


def test_chapeu_novo_espera_a_pausa():
    c = novo()
    c.colecao.ganhar("touca")
    assert "CHAPEU_NOVO" not in rodar_ocioso(c, 30, 12.0)
    assert c.colecao.pendentes == ["touca"]
    assert "CHAPEU_NOVO" in rodar_ocioso(c, 10, 20.0)


def test_troca_do_dia_espera_a_pausa():
    c = novo(); c.colecao.ganhar("gorro_natal"); c.colecao.cena_feita("gorro_natal", 0)
    c.colecao.ganhar("touca"); c.colecao.cena_feita("touca", 0); c.colecao.dar("touca", 0)
    c.definir_agora(datetime(2026, 12, 24, 10, 0))
    assert "TROCAR_CHAPEU" not in rodar_ocioso(c, 30, 12.0)
    assert c.chapeu.modelo != "gorro_natal"
    assert "TROCAR_CHAPEU" in rodar_ocioso(c, 10, 20.0)


def test_marco_espera_a_pausa():
    c = novo()
    c.banco = Banco([Fala("M", "memoria_carinhos", "COMUM", "Carinho {quantos}.")], random.Random(1))
    c.memoria.contar("carinhos", 10)
    rodar_ocioso(c, 30, 12.0)
    assert c.memoria.marco_pendente() == ("carinhos", 10)
    rodar_ocioso(c, 3, 20.0)
    assert c.ultima_fala is not None and c.ultima_fala.texto == "Carinho 10."
    assert c.memoria.marco_pendente() is None


@pytest.mark.folego
def test_marco_nao_se_perde_quando_o_folego_barra():
    c = novo()
    c.banco = Banco([Fala("M", "memoria_carinhos", "COMUM", "Carinho {quantos}.")], random.Random(1))
    c.memoria.contar("carinhos", 10)
    c.folego.falou(c.agora)                               # falou agora: o que é dele espera
    rodar_ocioso(c, 5, 20.0)
    assert c.memoria.marco_pendente() == ("carinhos", 10)
    c._marco_em -= 600                                    # (passaram os 10 min)
    c.folego._ultima -= 1000
    rodar_ocioso(c, 1, 20.0)
    assert c.memoria.marco_pendente() is None and c.ultima_fala.texto == "Carinho 10."


def test_pergunta_do_nome_espera_a_pausa():
    c = novo()
    c.banco = Banco([Fala("N", "pergunta_nome", "COMUM", "Como você me chama na rede?")], random.Random(1))
    c.definir_rede([("b1", "Bia")])
    c.definir_nome("", perguntar=True)
    rodar_ocioso(c, 60, 12.0)
    assert c._nome_fase == "esperando" and c.consumir_pedido_menu() is None
    rodar_ocioso(c, 2, 20.0)
    assert c._nome_fase != "esperando" and c.ultima_fala.gatilho == "pergunta_nome"


def test_fala_da_rede_espera_a_pausa_e_a_provocada_nao():
    c = novo()
    c.banco = Banco([Fala("C", "carta_chegou", "COMUM", "Chegou carta."),
                     Fala("O", "nome_ok", "COMUM", "Tá bom, {nome}.")], random.Random(1))
    c._fala_rede("carta_chegou", nome="Bia")             # chegou sozinha, pela rede
    rodar_ocioso(c, 20, 12.0)
    assert c.ultima_fala is None or c.ultima_fala.gatilho != "carta_chegou"
    c.nome_escolhido("Lu")                                # a pessoa acabou de escrever o nome
    rodar_ocioso(c, 1, 12.0)
    assert c.ultima_fala.gatilho == "nome_ok"
    rodar_ocioso(c, 8, 12.0)                              # a do nome acaba
    rodar_ocioso(c, 2, 20.0)
    assert c.ultima_fala.gatilho == "carta_chegou"


def test_atualizacao_automatica_espera_a_pausa_e_a_pedida_nao():
    c = novo()
    c.definir_atualizacao("baixando", "1.1.0", pedida=False)
    assert "ATUALIZAR" not in rodar_ocioso(c, 30, 12.0)
    assert "ATUALIZAR" in rodar_ocioso(c, 1, 20.0)
    d = novo()
    d.definir_atualizacao("baixando", "1.1.0")            # pedida na bandeja: na hora
    assert "ATUALIZAR" in rodar_ocioso(d, 1, 12.0)


def test_sombra_de_contato_segue_o_mundo_sem_o_app_avisar():
    c = novo()
    assert c.tick(DT, LONGE).quadro.no_chao
    x, y = centro(c)
    c.apertar(x, y)
    c.mover(x, y - 200)                      # pegou e levantou: no ar, sem sombra
    s = c.tick(DT, LONGE)
    assert not s.quadro.no_chao
    c.soltar_botao(x, y - 200)
    s = rodar(c, 3)                          # caiu e assentou
    assert c.mundo.estado == "chao" and s.quadro.no_chao
