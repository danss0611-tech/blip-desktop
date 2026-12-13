from blip_desktop.ritmo import (AUSENTE_S, DIAS_FORA_MIN, FOCO_LONGO_S, Ritmo,
                                reencontro_dias)

DT = 1.0
DIA = 740000


class Relogio:
    """Roda o `Ritmo` segundo a segundo, guardando os avisos com o instante."""

    def __init__(self, hora=10):
        self.r = Ritmo()
        self.t = 0.0
        self.livre = 0.0
        self.hora = hora
        self.avisos: list[tuple[float, str]] = []

    def rodar(self, s, mexendo=True, dormindo=False, pausa_s=15.0):
        for _ in range(round(s / DT)):
            self.t += DT
            self.livre = 0.0 if mexendo else self.livre + DT
            for a in self.r.passo(self.t, self.livre, self.hora, DIA, dormindo,
                                  self.livre >= pausa_s):
                self.avisos.append((self.t, a))

    def nomes(self):
        return [a for _, a in self.avisos]


def test_volta_depois_de_vinte_minutos():
    r = Relogio()
    r.rodar(60)
    r.rodar(20 * 60, mexendo=False)
    assert r.nomes() == []                                    # nada enquanto está fora
    r.rodar(5)
    assert r.nomes() == ["voltou_pausa"]
    r.rodar(60)
    assert r.nomes() == ["voltou_pausa"]                      # uma vez só


def test_dez_minutos_fora_nao_conta():
    r = Relogio()
    r.rodar(60)
    r.rodar(10 * 60, mexendo=False)
    r.rodar(5)
    assert r.nomes() == []


def test_sono_longo_nao_vira_reencontro():
    r = Relogio()
    r.rodar(60)
    r.rodar(3 * 60, mexendo=False)
    r.rodar(35 * 60, mexendo=False, dormindo=True)
    r.rodar(5)
    assert "voltou_pausa" not in r.nomes()


def test_almoco_uma_vez_por_dia_e_so_na_faixa():
    r = Relogio(hora=13)
    r.rodar(60)
    r.rodar(40 * 60, mexendo=False)
    r.rodar(5)
    assert r.nomes() == ["voltou_almoco"]                     # no lugar do reencontro
    r.rodar(40 * 60, mexendo=False)
    r.rodar(5)
    assert r.nomes() == ["voltou_almoco", "voltou_pausa"]     # o segundo do dia é reencontro
    fora = Relogio(hora=17)
    fora.rodar(60)
    fora.rodar(40 * 60, mexendo=False)
    fora.rodar(5)
    assert fora.nomes() == ["voltou_pausa"]


def test_almoco_curto_nao_conta_como_almoco():
    r = Relogio(hora=12)
    r.rodar(60)
    r.rodar(20 * 60, mexendo=False)
    r.rodar(5)
    assert r.nomes() == ["voltou_pausa"]


def _foco_com_pausas(r, minutos):
    """`minutos` de trabalho, com 1 min parado a cada 10 (pausas curtas não quebram o foco)."""
    for m in range(minutos):
        if m % 10 == 9:
            r.rodar(60, mexendo=False)
        else:
            r.rodar(60)


def test_muito_foco_espera_a_pausa():
    r = Relogio()
    _foco_com_pausas(r, 100)
    assert r.nomes() == ["muito_foco"]
    t, _ = r.avisos[0]
    assert t >= FOCO_LONGO_S
    # o aviso saiu dentro de uma pausa (o livre do momento passou dos 15 s)
    r2 = Relogio()
    instantes = []
    for m in range(100):
        mexe = m % 10 != 9
        for _ in range(60):
            r2.t += DT
            r2.livre = 0.0 if mexe else r2.livre + DT
            if r2.r.passo(r2.t, r2.livre, 10, DIA, False, r2.livre >= 15.0):
                instantes.append(r2.livre)
    assert instantes and all(x >= 15.0 for x in instantes)


def test_muito_foco_uma_vez_e_zera():
    r = Relogio()
    _foco_com_pausas(r, 100)
    _foco_com_pausas(r, 30)
    assert r.nomes() == ["muito_foco"]


def test_pausa_longa_quebra_o_foco():
    r = Relogio()
    _foco_com_pausas(r, 60)
    r.rodar(5 * 60, mexendo=False)                            # 5 min fora: zera
    _foco_com_pausas(r, 60)
    assert "muito_foco" not in r.nomes()


def test_reencontro_dias():
    assert not reencontro_dias(DIAS_FORA_MIN - 1)
    assert reencontro_dias(DIAS_FORA_MIN)
    assert reencontro_dias(10)
    assert not reencontro_dias(14)                            # 14+: a caixa do correio fala


def test_ausente_padrao():
    assert AUSENTE_S == 15 * 60
