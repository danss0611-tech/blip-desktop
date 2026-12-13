"""As cenas de entrada (cenas_entrada.py) e o `Comportamento.abrir(entrada)`: cada entrada
deixa ele no chão, visível e livre em poucos segundos, sem a caixa e sem o diretor sortear nada
por cima. Tudo com semente."""
import os
import random

import pytest

from blip_desktop import cenas_entrada as ce
from blip_desktop.cenas import CENAS
from blip_desktop.comportamento import Comportamento
from blip_desktop.diretor import CATALOGO, Evento
from blip_desktop.entradas import NORMAIS, TABELA
from blip_desktop.falas import Banco, carregar_falas

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DT = 1 / 60
AREA = (0, 0, 1920, 1040)


@pytest.fixture(scope="module")
def falas():
    return carregar_falas(os.path.join(RAIZ, "falas_desktop.md"))


def criar(falas, semente=1):
    return Comportamento(AREA, 64, Banco(falas, random.Random(semente)), random.Random(semente))


def gatilhos(c):
    ditos = []
    falar = c._falar

    def espiao(f):
        ditos.append(f.gatilho)
        falar(f)
    c._falar = espiao
    return ditos


def ate_livre(c, limite, mouse=None):
    t = 0.0
    while t < limite:
        c.tick(DT, mouse)
        t += DT
        if c._chegada is None and c.diretora.ativa is None and not c.mundo.no_ar:
            return t
    return None


ESPECIAIS = [e.id for e in TABELA if e.tipo == "especial"]
IDS = [e.id for e in NORMAIS] + ["rapida"] + ESPECIAIS
LIMITE = {**{i: 6.0 for i in IDS}, **{i: 16.0 for i in ESPECIAIS}}   # o corpo, sem a fala
FALA_DE = {"subir": "abrir", "acordar": "entrada_acordar", "descer": "entrada_descer",
           **{i: f"entrada_{i}" for i in ESPECIAIS}}


def test_cada_entrada_tem_cena_fora_do_catalogo():
    no_catalogo = {e.ev for e in CATALOGO}
    for ident in IDS:
        ev = ce.EVENTOS[ident]
        assert ev in CENAS and ev not in no_catalogo, ident
    assert "aparecer" not in ce.EVENTOS                  # aparecer não tem cena


@pytest.mark.parametrize("ident", IDS)
@pytest.mark.parametrize("semente", (1, 2, 3))
def test_abrir_deixa_ele_no_chao_visivel_e_livre(falas, ident, semente):
    """O corpo: em 6 s (as especiais, 16) está no chão, visível e sem cena (sem a fala, que tem
    o tempo dela), com a mão vazia e em pé."""
    c = criar(falas, semente)
    c.silenciar(True)
    c.abrir(ident)
    assert c.caixa is None
    t = ate_livre(c, LIMITE[ident])
    assert t is not None, (ident, c._chegada, c.diretora.ativa)
    assert c.mundo.estado == "chao" and not c.mundo.sumido and c.mundo.sumir_valor < 0.1
    ax, _, larg, _ = AREA
    assert ax < c.mundo.x < ax + larg
    for _ in range(round(1.5 / DT)):
        c.tick(DT, None)
    assert c.mundo.recorte() is None
    assert c.objetos.mao is None and not c.animador.abaixado


def test_aparecer_e_na_hora_sem_cena_e_sem_fala(falas):
    c = criar(falas)
    ditos = gatilhos(c)
    c.abrir("aparecer")
    c.tick(DT, None)
    assert c.diretora.ativa is None and c._chegada is None and not c.mundo.sumido
    for _ in range(round(3 / DT)):
        c.tick(DT, None)
    assert ditos == []


@pytest.mark.parametrize("ident", IDS)
def test_o_diretor_nao_sorteia_nada_durante_a_entrada(falas, ident):
    c = criar(falas, 4)
    iniciadas = []
    iniciar = c.diretora.iniciar

    def espiao(ev, ator):
        iniciadas.append((round(c.agora, 2), ev, c._chegada))
        return iniciar(ev, ator)
    c.diretora.iniciar = espiao
    c.abrir(ident)
    ate_livre(c, LIMITE[ident] + 10.0)
    assert [ev for _, ev, _ in iniciadas] == [ce.EVENTOS[ident]], iniciadas


@pytest.mark.parametrize("ident, gatilho", sorted(FALA_DE.items()))
def test_fala_so_a_do_gatilho_e_as_vezes(falas, ident, gatilho):
    com = 0
    for semente in range(30):
        c = criar(falas, semente)
        ditos = gatilhos(c)
        c.abrir(ident)
        ate_livre(c, LIMITE[ident] + 12.0)
        assert set(ditos) <= {gatilho}, ditos
        com += bool(ditos)
    assert 0 < com < 30                                   # às vezes fala, às vezes não


def test_espiar_nao_fala(falas):
    for semente in range(10):
        c = criar(falas, semente)
        ditos = gatilhos(c)
        c.abrir("espiar")
        ate_livre(c, 8.0)
        assert ditos == []


def test_espiar_vem_dos_dois_lados(falas):
    lados = set()
    for semente in range(12):
        c = criar(falas, semente)
        c.abrir("espiar")
        c.tick(DT, None)
        lados.add(c.mundo.x < AREA[2] / 2)
    assert lados == {True, False}


def test_variacao_dentro_da_mesma_entrada(falas):
    """Duas vezes a mesma entrada nunca são idênticas: o lugar muda."""
    for ident in ("subir", "acordar", "descer"):
        xs = set()
        for semente in range(6):
            c = criar(falas, semente)
            c.abrir(ident)
            ate_livre(c, 8.0)
            xs.add(round(c.mundo.x))
        assert len(xs) >= 4, (ident, xs)


def test_acordar_comeca_dormindo_no_lugar(falas):
    from blip_desktop.rosto import Humor
    c = criar(falas)
    c.abrir("acordar")
    c.tick(DT, None)
    assert not c.mundo.sumido and c.mundo.estado == "chao"
    assert c.animador.humor_alvo == Humor.DORMINDO


def test_descer_vem_de_cima_de_helice(falas):
    c = criar(falas)
    c.abrir("descer")
    c.tick(DT, None)
    assert c.mundo.estado == "helice" and c.mundo.y < AREA[1] + AREA[3] / 2


def test_versao_nova_sem_caixa_ainda_anuncia_no_fim_da_entrada(falas):
    """A caixa da versão não sai duas vezes seguidas: aí a entrada é normal e o anúncio vem no
    fim dela."""
    c = criar(falas)
    ditos = gatilhos(c)
    c.anunciar_versao("1.2.0", False)
    c.abrir("espiar")
    ate_livre(c, 8.0)
    for _ in range(round(0.5 / DT)):
        c.tick(DT, None)
    assert "atualizou" in ditos


def test_caixa_de_versao_continua_a_caixa(falas):
    c = criar(falas)
    c.anunciar_versao("1.2.0", False)
    c.abrir("caixa_versao")
    assert c.caixa is not None


# ------------------------------------------------------------------ quieto e clique (Task 3)
COM_CENA = [i for i in IDS]


def _tela_cheia(c):
    from blip_desktop.tela_win import InfoJanela
    c.definir_janela_ativa(InfoJanela(9, tuple(float(v) for v in c.monitor), False, False, "Jogo"))


def test_abrir_em_tela_cheia_nao_aparece_e_nao_fala(falas):
    c = criar(falas)
    ditos = gatilhos(c)
    _tela_cheia(c)
    c.abrir("aparecer")
    for _ in range(round(4 / DT)):
        c.tick(DT, None)
    assert c.tela_cheia and c.mundo.sumido and ditos == []


@pytest.mark.parametrize("ident", COM_CENA)
def test_tela_cheia_no_meio_da_entrada_cancela_sem_fala(falas, ident):
    c = criar(falas, 2)
    ditos = gatilhos(c)
    c.abrir(ident)
    for _ in range(round(0.7 / DT)):
        c.tick(DT, None)
    _tela_cheia(c)
    for _ in range(round(3 / DT)):
        c.tick(DT, None)
    assert c.diretora.ativa is None and c._chegada is None and c.mundo.sumido
    assert ditos == []


@pytest.mark.parametrize("ident", COM_CENA)
@pytest.mark.parametrize("quando", (0.4, 1.2, 2.2))
def test_clique_no_meio_pula_para_o_fim_limpo(falas, ident, quando):
    from blip_desktop.animacao import Gesto
    from blip_desktop.rosto import Humor
    c = criar(falas, 3)
    ditos = gatilhos(c)
    c.abrir(ident)
    for _ in range(round(quando / DT)):
        c.tick(DT, None)
    if c.diretora.ativa is None:                         # já acabou (rápida, subir sem fala)
        assert quando > 0.4, ident
        return
    ditos.clear()                                        # a fala do fim pode ter começado
    x, y, w, h = c.cabeca()
    c.apertar(x + w / 2, y + h / 2)
    c.tick(DT, None)
    c.soltar_botao(x + w / 2, y + h / 2)
    for _ in range(round(0.5 / DT)):
        c.tick(DT, None)
    assert c.diretora.ativa is None and c._chegada is None
    assert c.mundo.estado == "chao" and not c.mundo.no_ar and c.mundo.sumir_valor < 0.1
    assert not c.animador.abaixado and not c.locutor.ativo
    assert ditos == [], ditos                                # sem reclamação: foi a pessoa que pulou
    assert c.animador.gesto_ativo == Gesto.NENHUM
    assert c.animador.humor_alvo == Humor.NORMAL


# ------------------------------------------------------------------ especiais, lote 1 (Task 7)
def _quadros(c, s, mouse=(1300.0, 600.0)):
    for _ in range(round(s / DT)):
        yield c.tick(DT, mouse)


def test_fininho_vem_devagar_e_abaixado(falas):
    c = criar(falas, 5)
    c.silenciar(True)
    c.abrir("fininho")
    vel, abaixado = [], []
    for _ in _quadros(c, 5.0):
        if not c.mundo.sumido and c.mundo.andando:
            vel.append(abs(c.mundo.vel[0]))
            abaixado.append(c.animador.abaixado)
    assert vel and max(vel) < 25 and all(abaixado)


def test_tropecao_cai_tonto_e_levanta_atento(falas):
    from blip_desktop.rosto import Humor
    c = criar(falas, 6)
    c.abrir("tropecao")
    humores = []
    for _ in _quadros(c, 8.0):
        humores.append(c.animador.humor_alvo)
    assert Humor.ERRO in humores and Humor.ATENTO in humores
    assert humores.index(Humor.ERRO) < humores.index(Humor.ATENTO)


@pytest.mark.parametrize("semente", range(6))
def test_tropecao_cai_girando_e_termina_em_pe(falas, semente):
    """O tropeço usa o giro: ele roda para a frente, encosta no chão girado e, no fim, está
    em pé, parado e livre (nunca fica caído)."""
    c = criar(falas, semente)
    c.silenciar(True)
    c.abrir("tropecao")
    girou = 0.0
    for _ in _quadros(c, 14.0):
        girou = max(girou, abs(c.mundo.ang))
        if c.livre:
            break
    assert girou > 1.0
    assert c.mundo.estado == "chao" and c.mundo.ang == 0.0 and c.livre


def test_aquecimento_so_fala_sentado(falas):
    for semente in range(12):
        c = criar(falas, semente)
        ditos = []
        falar = c._falar
        c._falar = lambda f: (ditos.append(c.animador.abaixado), falar(f))
        c.abrir("aquecimento")
        ate_livre(c, 25.0)
        assert all(ditos)


# ------------------------------------------------------------------ especiais, lote 1 (Task 8)
def test_varrendo_entra_com_a_vassoura_e_ela_some_no_fim(falas):
    c = criar(falas, 2)
    c.silenciar(True)
    c.abrir("varrendo")
    na_mao = []
    for _ in _quadros(c, 3.0):
        na_mao.append(c.objetos.mao.nome if c.objetos.mao else None)
    assert set(na_mao) == {"vassoura"}
    ate_livre(c, 16.0)
    for _ in _quadros(c, 1.0):
        pass
    assert c.objetos.mao is None


def test_pericia_com_a_lupa_e_o_olho_grande(falas):
    c = criar(falas, 3)
    c.silenciar(True)
    c.abrir("pericia")
    for _ in _quadros(c, 2.0):
        pass
    assert c.objetos.mao.nome == "lupa" and c.animador.ajuste is not None
    ate_livre(c, 16.0)
    assert c.animador.ajuste is None


@pytest.mark.parametrize("semente", (1, 2, 3, 4))
def test_lendo_bate_na_borda_e_volta(falas, semente):
    c = criar(falas, semente)
    c.silenciar(True)
    c.abrir("lendo")
    lo, hi = c.mundo.limites_x()
    xs = []
    for _ in _quadros(c, 14.0):
        xs.append(c.mundo.x)
        if c.diretora.ativa is None:
            break
    assert min(abs(x - lo) for x in xs) < 2 or min(abs(x - hi) for x in xs) < 2   # bateu
    assert abs(xs[-1] - lo) > 0.8 * c.lado and abs(xs[-1] - hi) > 0.8 * c.lado    # e voltou


# ------------------------------------------------------------------ especiais, lote 1 (Task 9)
@pytest.mark.parametrize("semente", (1, 2, 3, 4))
def test_cobertor_passa_some_e_volta_sem_cobertor(falas, semente):
    from blip_desktop.rosto import Humor
    c = criar(falas, semente)
    c.silenciar(True)
    c.abrir("cobertor")
    com_cobertor, sumiu_depois = False, False
    for _ in _quadros(c, 16.0):
        mao = c.objetos.mao.nome if c.objetos.mao else None
        if mao == "cobertor" and not c.mundo.sumido:
            com_cobertor = True
            assert c.animador.humor_alvo == Humor.SONOLENTO
        if com_cobertor and c.mundo.sumido:
            sumiu_depois = True
        if c.diretora.ativa is None:
            break
    assert com_cobertor and sumiu_depois
    assert c.diretora.ativa is None and c.objetos.mao is None and not c.mundo.sumido


def test_noite_so_fala_sentado_com_a_caneca(falas):
    for semente in range(10):
        c = criar(falas, semente)
        estado = []
        falar = c._falar
        c._falar = lambda f: (estado.append((c.animador.abaixado, c.objetos.mao and c.objetos.mao.nome)),
                              falar(f))
        c.abrir("noite")
        ate_livre(c, 25.0)
        assert all(e == (True, "cafe") for e in estado), estado


def test_cobertor_so_de_manha_e_noite_so_de_noite():
    import random as _r
    from blip_desktop import entradas as en
    vistos = {}
    for semente in range(40):
        e = en.Entradas(_r.Random(semente), {}, en.TABELA)
        for i in range(60):
            hora = (semente * 7 + i * 5) % 24
            ctx = en.Contexto(agora=2e9 + i * 86400.0, hora=hora, dia=739000 + i, agitacao="normal",
                              quieto=False, monitores=1, liberados=en.liberados())
            ident = e.escolher(ctx)
            vistos.setdefault(ident, set()).add(en.periodo(hora))
    assert vistos["cobertor"] == {"manha"}
    assert vistos["noite"] <= {"noite", "madrugada"}


# ------------------------------------------------------------------ especiais, lote 2 (Task 10)
@pytest.mark.parametrize("semente", (1, 2, 3))
def test_ponto_bate_o_cartao_e_o_relogio_some(falas, semente):
    from blip_desktop.aderecos import RelogioPonto
    c = criar(falas, semente)
    c.silenciar(True)
    c.abrir("ponto")
    bateu, cartao = False, False
    for _ in _quadros(c, 18.0):
        r = [s.obj for s in c._soltos.values() if isinstance(s.obj, RelogioPonto)]
        if r and r[0].tranco > 0.5:
            bateu = True
            assert abs(c.mundo.x - r[0].x) < c.lado      # ao lado do relógio
        if c.objetos.mao is not None and c.objetos.mao.nome == "cartao":
            cartao = True
        if c.diretora.ativa is None:
            break
    assert bateu and cartao
    for _ in _quadros(c, 2.0):
        pass
    assert not any(isinstance(s.obj, RelogioPonto) for s in c._soltos.values())
    assert c.objetos.mao is None


def test_ponto_cancelado_leva_o_relogio(falas):
    from blip_desktop.aderecos import RelogioPonto
    c = criar(falas, 5)
    c.abrir("ponto")
    for _ in _quadros(c, 2.5):
        pass
    assert any(isinstance(s.obj, RelogioPonto) for s in c._soltos.values())
    c.diretora.cancelar("teste")
    for _ in _quadros(c, 2.0):
        pass
    assert not any(isinstance(s.obj, RelogioPonto) for s in c._soltos.values())


# ------------------------------------------------------------------ especiais, lote 2 (Task 11)
@pytest.mark.parametrize("semente", (1, 2, 3))
def test_skate_rapido_com_cafe_e_desce(falas, semente):
    c = criar(falas, semente)
    c.silenciar(True)
    c.abrir("skate")
    vmax, com_skate = 0.0, False
    for _ in _quadros(c, 14.0):
        if c.objetos.mao is not None and c.objetos.mao.nome == "skate_cafe":
            com_skate = True
            assert c.mundo.altura_extra > 0
        vmax = max(vmax, abs(c.mundo.vx))
        if c.diretora.ativa is None:
            break
    assert com_skate and vmax > 50.0 * c.k                # mais rápido que andando (45 × k)
    assert c.mundo.altura_extra == 0.0 and c.objetos.mao is None


@pytest.mark.parametrize("semente", (1, 2, 3))
def test_pipa_desce_do_alto_e_cai_de_cara(falas, semente):
    from blip_desktop.rosto import Humor
    c = criar(falas, semente)
    c.silenciar(True)
    c.abrir("pipa")
    ys, erro = [], False
    for _ in _quadros(c, 14.0):
        ys.append(c.mundo.y)
        erro = erro or c.animador.humor_alvo == Humor.ERRO
        if c.diretora.ativa is None:
            break
    chao = c.area[1] + c.area[3]
    assert ys[1] < c.area[1]                               # começou acima da borda de cima
    assert all(b >= a - 1e-6 for a, b in zip(ys[1:], ys[2:]))   # só desce
    assert erro and abs(c.mundo.y - chao) < 1 and c.mundo.altura_extra == 0.0


def test_pipa_cancelada_no_ar_poe_no_chao(falas):
    c = criar(falas, 4)
    c.abrir("pipa")
    for _ in _quadros(c, 2.0):
        pass
    assert c.mundo.altura_extra > 0
    c.diretora.cancelar("teste")
    for _ in _quadros(c, 1.0):
        pass
    assert c.mundo.altura_extra == 0.0 and abs(c.mundo.y - (c.area[1] + c.area[3])) < 1


@pytest.mark.parametrize("semente", (1, 2))
def test_balao_solta_e_o_balao_some(falas, semente):
    from blip_desktop.aderecos import BalaoFesta
    c = criar(falas, semente)
    c.silenciar(True)
    c.abrir("balao")
    soltou = False
    for _ in _quadros(c, 20.0):
        if any(isinstance(s.obj, BalaoFesta) for s in c._soltos.values()):
            soltou = True
            assert c.objetos.mao is None
        if c.diretora.ativa is None:
            break
    for _ in _quadros(c, 2.0):
        pass
    assert soltou and not any(isinstance(s.obj, BalaoFesta) for s in c._soltos.values())


# ------------------------------------------------------------------ especiais, lote 2 (Task 12)
@pytest.mark.parametrize("semente", (1, 2, 3))
def test_aviao_atravessa_sentado_e_desce_perto_do_chao(falas, semente):
    from blip_desktop.aderecos import AviaoGigante
    c = criar(falas, semente)
    c.silenciar(True)
    c.abrir("aviao")
    xs, no_ar_dentro = [], False
    for _ in _quadros(c, 14.0):
        av = [s.obj for s in c._soltos.values() if isinstance(s.obj, AviaoGigante)]
        if av:
            xs.append(av[0].x)
            if c.mundo.altura_extra > 0 and not c.mundo.sumido:
                no_ar_dentro = True
                assert abs(c.mundo.y - av[0].y) < 1          # os pés no assento
        if c.diretora.ativa is None:
            break
    lo, hi = c.area[0], c.area[0] + c.area[2]
    assert min(xs) < lo and max(xs) > hi                     # de borda a borda
    assert no_ar_dentro
    for _ in _quadros(c, 2.0):
        pass
    assert not any(isinstance(s.obj, AviaoGigante) for s in c._soltos.values())
    assert c.mundo.altura_extra == 0.0 and abs(c.mundo.y - (c.area[1] + c.area[3])) < 1


def test_aviao_cancelado_no_ar_volta_ao_chao(falas):
    from blip_desktop.aderecos import AviaoGigante
    c = criar(falas, 6)
    c.abrir("aviao")
    for _ in _quadros(c, 1.5):
        pass
    c.diretora.cancelar("tela cheia")
    for _ in _quadros(c, 2.0):
        pass
    assert c.mundo.altura_extra == 0.0 and abs(c.mundo.y - (c.area[1] + c.area[3])) < 1
    assert not c.mundo.sumido
    assert not any(isinstance(s.obj, AviaoGigante) for s in c._soltos.values())


def test_aviao_nao_sai_no_calmo():
    from blip_desktop import entradas as en
    assert "calmo" not in next(e for e in en.TABELA if e.id == "aviao").agitacoes


def test_aviao_gigante_nao_se_arrasta_nem_tem_menu():
    from blip_desktop.aderecos import AviaoGigante
    av = AviaoGigante(0, 0, 2.0)
    assert not av.arrastavel and av.menu == "" and not av.surpreende


@pytest.mark.parametrize("semente", (1, 2, 3, 4))
def test_aviao_passa_por_todos_os_monitores(falas, semente):
    from blip_desktop.aderecos import AviaoGigante
    b = (1920.0, 0.0, 1600.0, 860.0)                       # o da direita, mais baixo
    c = criar(falas, semente)
    c.mundo.definir_telas([(AREA, AREA), (b, b)])
    c.silenciar(True)
    c.abrir("aviao")
    xs, areas = [], set()
    for _ in _quadros(c, 20.0):
        av = [s.obj for s in c._soltos.values() if isinstance(s.obj, AviaoGigante)]
        if av:
            xs.append(av[0].x)
            areas.add(tuple(c.mundo.area))
        if c.diretora.ativa is None:
            break
    assert min(xs) < 0 and max(xs) > b[0] + b[2]             # da ponta de um à ponta do outro
    assert len(areas) == 2
    assert c.mundo.altura_extra == 0.0 and abs(c.mundo.y - (c.mundo.area[1] + c.mundo.area[3])) < 1


# ------------------------------------------------------------------ a caixa só em ocasião (Task 13)
@pytest.mark.parametrize("ident,gatilho", (("caixa_correio", "entrada_correio"),
                                           ("caixa_aniversario", "entrada_aniversario")))
def test_a_caixa_da_ocasiao_diz_a_fala_dela_ao_sair(falas, ident, gatilho):
    c = criar(falas, 3)
    ditos = gatilhos(c)
    c.abrir(ident)
    assert c.caixa is not None
    for _ in _quadros(c, 12.0):
        if ditos:
            break
    assert ditos[:1] == [gatilho]
