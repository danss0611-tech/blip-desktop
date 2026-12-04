import pytest

from blip_desktop.animacao import Gesto
from blip_desktop.fala import Locutor, preparar, tempo_leitura
from blip_desktop.reacoes import reacao
from blip_desktop.rosto import Efeito, Humor

DT = 1 / 60


def test_preparar_tira_tags_e_guarda_posicao():
    p = preparar("Tá.[recusando] Não.")
    assert p.letras == "Tá. Não."
    assert [(m.pos, m.tipo, m.nome) for m in p.marcas] == [(3, "expressao", "recusando")]


def test_tag_com_ms():
    p = preparar("[comemorando:3500]Isso.")
    assert p.letras == "Isso."
    assert (p.marcas[0].pos, p.marcas[0].ms) == (0, 3500)


def test_pausa_vira_indice():
    p = preparar("Já ouvi.|\nTodas")
    assert p.letras == "Já ouvi.\nTodas"
    assert p.pausas == {7}


def test_pensamento_linha_propria():
    p = preparar("Oi. ~nada~")
    assert p.letras == "Oi.\nnada"
    assert p.pensa == [False] * 4 + [True] * 4
    assert [(m.pos, m.tipo) for m in p.marcas] == [(4, "pensar")]


def test_som_ignorado_e_tag_desconhecida_vira_texto():
    assert preparar("[som:modem]Oi").letras == "Oi"
    assert preparar("[som:modem]Oi").marcas == []
    assert preparar("Olha [isso] aqui").letras == "Olha [isso] aqui"


def falar(texto):
    loc = Locutor()
    loc.dizer(preparar(texto))
    return loc


def test_ritmo():
    loc = falar("Oi, tu.")
    t = 0.0
    while loc.falando:
        loc.passo(DT)
        t += DT
    assert t == pytest.approx(0.30 + 5 * 0.036 + 0.17, abs=DT * 1.5)


def test_pausa_demora():
    com, sem = falar("Ab.|Cd"), falar("Ab.Cd")
    def tempo(loc):
        t = 0.0
        while loc.falando:
            loc.passo(DT); t += DT
        return t
    assert tempo(com) - tempo(sem) == pytest.approx(0.54 - 0.38, abs=DT * 1.5)


def test_marca_dispara_depois_da_letra():
    loc = falar("Tá.[recusando] Não.")
    disparos = []
    while loc.falando:
        marcas = loc.passo(DT)
        vis = "".join(t for t, _ in loc.visivel())
        if marcas:
            disparos.append(vis)
    assert disparos == ["Tá."]


def test_silaba_so_em_vogal_falada():
    loc = falar("Oi ~ai~")
    silabas = 0
    while loc.falando:
        loc.passo(DT)
        silabas += loc.silaba
    assert silabas == 2


def test_completar_mostra_tudo_e_dispara_marcas():
    loc = falar("Tá.[recusando] Não.")
    loc.passo(DT)
    loc.completar()
    marcas = loc.passo(DT)
    assert "".join(t for t, _ in loc.visivel()) == "Tá. Não."
    assert [m.nome for m in marcas] == ["recusando"]
    assert not loc.falando


def test_tempo_leitura_limites():
    assert tempo_leitura(preparar("Oi.")) == 1.0
    assert tempo_leitura(preparar("a" * 200)) == 5.5


def test_acaba_depois_da_leitura():
    loc = falar("Oi.")
    for _ in range(round(4 / DT)):
        loc.passo(DT)
    assert loc.acabou and not loc.ativo


def test_reacao_tabela():
    r = reacao("recusando")
    assert (r.humor, r.gesto, r.olhar) == (Humor.RECUSANDO, Gesto.CRUZAR, (0.8, -0.4))
    assert reacao("surpreso").efeito == Efeito.SUSTO
    assert reacao("comemorando").pular
    assert reacao("coçando") == reacao("cocando") == reacao("Cocando")
    r = reacao("comemorando", 3500)
    assert (r.humor_s, r.gesto_s) == (3.5, 3.5)
    assert reacao("volta").volta
    assert reacao("bocejo").humor is None and reacao("bocejo").efeito == Efeito.BOCEJO
    assert reacao("nada disso") is None
