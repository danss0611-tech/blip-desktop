import random

from blip_desktop.comportamento import Comportamento, Estado
from blip_desktop.falas import Fala

TELA = (0, 0, 1920, 1080)
LADO = 104
FALAS = [Fala(str(i), "COMUM", ["oi"]) for i in range(5)]
LONGE = (1500, 100)


def novo(tela=TELA, seed=1):
    return Comportamento(tela, LADO, FALAS, rng=random.Random(seed))


def centro(p):
    return p.x + LADO / 2, p.y + LADO / 2


def rodar(c, segundos, mouse_fn, dt=0.5):
    """Roda o tempo simulado; mouse_fn(i) devolve a posição do mouse."""
    poses = []
    for i in range(int(segundos / dt)):
        poses.append(c.tick(dt, mouse_fn(i)))
    return poses


def mexendo(i):
    return (LONGE[0] + (i % 2), LONGE[1])


def test_olhar_segue_o_mouse():
    c = novo()
    p = c.tick(0.1, (1900, 500))
    cx, _ = centro(p)
    assert p.olhar[0] > 0
    c2 = novo()
    p2 = c2.tick(0.1, (5, 500))
    assert p2.olhar[0] < 0


def test_atento_quando_perto_e_ocioso_quando_longe():
    c = novo()
    p0 = c.tick(0.1, LONGE)
    cx, cy = centro(p0)
    p = c.tick(0.1, (int(cx) + 80, int(cy)))
    assert p.estado == Estado.ATENTO
    p = c.tick(0.1, LONGE)
    assert p.estado in (Estado.OCIOSO, Estado.PASSEANDO)


def test_dorme_apos_120s_sem_mouse_e_acorda_com_movimento():
    c = novo()
    poses = rodar(c, 125, lambda i: LONGE)
    assert poses[-1].estado == Estado.DORMINDO
    assert poses[-1].humor == "sonolento"
    p = c.tick(0.1, (LONGE[0] + 50, LONGE[1]))
    assert p.estado != Estado.DORMINDO


def test_cursor_parado_em_cima_dormindo_nao_acorda():
    c = novo()
    rodar(c, 125, lambda i: LONGE)
    p = c.tick(0.1, LONGE)
    cx, cy = centro(p)
    em_cima = (int(cx), int(cy))
    c.tick(0.1, em_cima)           # o movimento até lá acorda
    poses = rodar(c, 600, lambda i: em_cima)
    # depois de 2 min parado em cima, volta a dormir e fica dormindo
    assert all(p.estado == Estado.DORMINDO for p in poses[-40:])
    assert len({p.estado for p in poses[-40:]}) == 1


def test_clique_vira_carinho_por_2s_e_volta():
    c = novo()
    c.tick(0.1, LONGE)
    c.clicar()
    p = c.tick(0.1, LONGE)
    assert p.estado == Estado.CARINHO and p.humor == "coracao"
    rodar(c, 2.5, lambda i: LONGE)
    assert c.tick(0.1, LONGE).estado != Estado.CARINHO


def test_arrasto_move_e_nao_gera_carinho_ao_soltar():
    c = novo()
    c.tick(0.1, LONGE)
    c.comecar_arrasto()
    c.arrastar_para(300, 200)
    p = c.tick(0.1, (300, 200))
    assert p.estado == Estado.ARRASTADO and (p.x, p.y) == (300, 200)
    c.arrastar_para(-500, 9999)
    p = c.tick(0.1, (0, 0))
    assert 0 <= p.x <= 1920 - LADO and 0 <= p.y <= 1080 - LADO
    c.soltar()
    estados = {q.estado for q in rodar(c, 5, lambda i: LONGE)}
    assert Estado.CARINHO not in estados


def contar_falas(c, segundos):
    n, ativa = 0, False
    for p in rodar(c, segundos, mexendo):
        if p.fala and not ativa:
            n += 1
        ativa = p.fala is not None
    return n


def test_fala_espontanea_respeita_frequencia():
    muito, pouco = novo(), novo()
    muito.definir_frequencia("muito")
    pouco.definir_frequencia("pouco")
    assert contar_falas(muito, 1800) > contar_falas(pouco, 1800) > 0


def test_silenciado_nunca_fala():
    c = novo()
    c.silenciar(True)
    assert contar_falas(c, 1800) == 0


def test_nunca_fala_dormindo():
    c = novo()
    poses = rodar(c, 1800, lambda i: LONGE)
    assert all(not (p.fala and p.estado == Estado.DORMINDO) for p in poses)


def test_passeia_so_na_borda_de_baixo():
    c = novo()
    poses = rodar(c, 400, mexendo)
    andando = [p for p in poses if p.estado == Estado.PASSEANDO]
    assert andando
    chao = 1080 - LADO
    assert all(p.y == chao and 0 <= p.x <= 1920 - LADO for p in andando)


def test_mouse_fora_da_tela_nao_quebra():
    c = novo()
    p = c.tick(0.1, (-5000, 99999))
    assert -1 <= p.olhar[0] <= 1 and -1 <= p.olhar[1] <= 1


def test_definir_tela_reposiciona_dentro_dos_novos_limites():
    c = novo()
    c.tick(0.1, LONGE)
    c.definir_tela((0, 0, 800, 600))
    p = c.tick(0.1, LONGE)
    assert 0 <= p.x <= 800 - LADO and p.y == 600 - LADO
