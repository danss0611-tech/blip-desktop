"""Animador do Blip: porte de mascoteAnimRedesenhar (mascote.cpp), sem desenho.

Cada medida do rosto anda por uma mola até o alvo do humor; a troca de humor
fica escondida numa piscada; o olhar passeia no ritmo do humor; a cabeça
respira; as antenas têm inércia; as mãos só aparecem quando agem.
`passo(dt)` devolve um `Quadro`, que é tudo que o desenho precisa.
"""
from __future__ import annotations

import math
import random
from dataclasses import dataclass
from enum import Enum, auto
from typing import Callable

from .mola import Mola, mola_parada, mola_passo
from .rosto import (
    BORDA, CENTRO_X, CAB_BASE, CAB_L, CAB_Y, EFEITO_DURACAO, MAO_R, MAO_REPOUSO_DX, MAO_REPOUSO_Y, OLHO_CAMPOS,
    PODE_PISCAR, Efeito, Humor, Rosto, TrocaHumor, efeito_aplicar, humor_vivo,
    ritmo_olhar, rosto_do_humor, sortear_olhar,
)

COR_OLHOS = (120, 220, 255)
COR_ROSA = (255, 86, 150)
COR_OLHOS_INDISPOSTO = (150, 185, 195)      # ciano apagado: passando mal
CORAR = frozenset({Humor.CORACAO, Humor.ENCANTADO, Humor.BRILHO})

# Molas: frequência (Hz) e amortecimento (<1 passa do ponto)
MOLA_OLHO = (5.0, 0.55)
MOLA_VIRAR = (3.0, 0.6)
MOLA_CAB = (4.0, 0.45)
MOLA_POP = (5.0, 0.5)
MOLA_ANT = (3.0, 0.35)
MOLA_BAL = (2.5, 0.3)
INERCIA_QUEDA = 0.8       # aceleração vertical (u/s²) -> queda das antenas
INERCIA_BAL = 250.0       # aceleração do virar (1/s²) -> graus
INERCIA_BAL_CORPO = 8.0   # aceleração horizontal do corpo (u/s²) -> graus

RESPIRA_U = 0.55                # amplitude da respiração (pico a pico = 2x)
RESPIRA_S = (2.6, 4.2)          # duração sorteada de cada ciclo
RESPIRA_FASES = (0.35, 0.45)    # inspira, expira; o resto do ciclo segura
ANT_DESVIO_GRAUS = 1.0          # antenas paradas: um desvio pequeno que muda devagar
ANT_GRAVIDADE_GRAUS = 50.0      # de lado, as antenas pendem para o chão esse tanto
ANT_DEITADAS = 1.3              # de ponta-cabeça no chão: as antenas deitam para fora
ANT_DESVIO_S = (3.0, 6.0)
OLHAR_FIXO_S = 4.0
PULO_S, PULO_U = 0.42, 4.0          # no ar: duração e altura
# Pulinho com princípios de animação: agacha antes (antecipação), sobe esticado, quase para
# no topo e pousa amassado (impulso nas molas da escala, que voltam sozinhas).
PULO_ANTECIPA_S = 0.08
PULO_AGACHA = (1.07, 0.88)          # sx, sy do agachar
PULO_ESTICA = (0.97, 1.04)          # sx, sy da subida
PULO_TOPO = 2.6                     # altura = 1 - |2h - 1|^TOPO: ~60 ms quase parado no pico
PULO_AGACHA_U = 0.3                 # o agachar desce um pouco (bob > 0)
# Pouso (do pulinho e do mundo): o achatamento é um impulso nas molas, proporcional à força
# (0..1, com teto). O pulinho pousa com meia força; uma queda alta, com a força toda.
POUSO_IMPULSO = (7.0, -8.0)         # dsx, dsy da força 1
PULO_FORCA = 0.5
# Passo: um ciclo por passo, com contato (desce e alarga) e impulso (sobe e estica). Mesma
# amplitude de antes (pico a pico 1,2 u), frequência e tamanho proporcionais à velocidade.
PASSO_HZ = 3.5                      # passos por segundo andando a toda
PASSO_DESCE_U, PASSO_SOBE_U = 0.5, 0.7
PASSO_CONTATO_SX, PASSO_IMPULSO_SY = 1.03, 1.02

# Mãos e visor: a mão (centro) nesta faixa cobre o visor e é desenhada por cima dele (abaixo
# de CAB_BASE - 1 ela vai atrás da cabeça). Fora de cena, só ROSTO, SEGREDO e as poses de
# baixo (cruzar, esfregar) param ali; o resto dá a volta por fora em vez de atravessar.
VISOR_X0 = CENTRO_X - CAB_L / 2 + BORDA - MAO_R
VISOR_X1 = CENTRO_X + CAB_L / 2 - BORDA + MAO_R
VISOR_Y0, VISOR_Y1 = CAB_Y + BORDA, CAB_BASE - 1
VOLTA_FOLGA = 1.5           # quanto além da faixa a mão mira ao dar a volta (chega mais rápido)

# Aceno: antecipa (desce) e depois balança num arco largo por fora da cabeça, acima dos olhos
ACENO_ANTECIPA_S = 0.12
ACENO_DESCE_U = 1.0
ACENO_PIVO, ACENO_RAIO = (24.5, 13.5), 8.0
# meia abertura do alvo: a mola da mão come ~40% do balanço, e o que se vê fica em ~1,8 u
ACENO_ANG, ACENO_ABRE = math.radians(65.0), math.radians(23.0)
ACENO_FREQ = 14.0                                                 # rad/s
# Toque (embaixadinha): ele não tem pé; a mão do lado (a "patinha" em repouso) recua um
# pouco para dentro e para baixo (antecipação) e dá um peteleco para fora e para cima
TOQUE_ANTECIPA_S, TOQUE_S = 0.08, 0.32
TOQUE_RECUA_U = (1.0, 0.4)          # para dentro, para baixo
TOQUE_SOBE_U = (2.2, 3.4)           # para fora, para cima (no pico)
# Abaixar (o avião vem na cabeça): agacha como na antecipação do pulo, mais fundo, e segura
ABAIXA = (1.12, 0.72)               # sx, sy
ABAIXA_U = 1.6                      # desce (bob > 0)
BOLHA_ENCHE_S, BOLHA_ESTOURO_S = 1.6, 0.16
ZZZ_CICLO_S = 3.6


LENTA_S = (0.55, 0.4, 0.6)   # piscada lenta: fecha, fica fechado, abre


def _abertura_lenta(tl: float) -> float:
    fecha, segura, abre = LENTA_S
    if tl < fecha:
        return 1 - _suave(tl / fecha)
    if tl < fecha + segura:
        return 0.0
    return _suave((tl - fecha - segura) / abre)


class Gesto(Enum):
    NENHUM = auto()
    ACENAR = auto()
    COMEMORAR = auto()
    COCAR = auto()
    DANCAR = auto()
    CINTURA = auto()
    CRUZAR = auto()
    ESFREGAR = auto()
    ROSTO = auto()
    SEGREDO = auto()
    ESCONDER = auto()
    PENDER = auto()
    PENDURADO = auto()   # sendo arrastado: mãos pra cima


Ponto = tuple[float, float]


@dataclass
class Quadro:
    humor: Humor
    abertura: float
    olhar: Ponto
    rosto: Rosto
    balanco: Ponto
    led: float
    cor_olhos: tuple[int, int, int]
    maos: tuple[Ponto, Ponto]
    corar: bool
    bob: float
    helice: float
    t: float
    coracoes_t: float | None
    notas_t: float | None
    bolha_t: float | None
    falando: bool
    chapeu: str = ""                    # id do chapéu ("" = nenhum)
    chapeu_lugar: str = "cabeca"        # "cabeca" | "mao"
    chapeu_dy: float = 0.0              # deslocamento vertical do chapéu na cabeça, em u
    chapeu_ang: float = 0.0             # giro do chapéu, em radianos
    antenas: float = 1.0                # 0 = escondidas sob o chapéu, 1 = de pé, >1 = "boing"
    no_chao: bool = True                # pisando em algo (chão ou janela): desenha a sombra de contato
    angulo: float = 0.0                 # rad, + horário: o corpo girado em volta de giro.CENTRO
    presa: tuple | None = None          # ("antena" | "pe", lado, ux, uy): a mão do mouse segura ali
    chao_u: float | None = None         # girado e encostado: a linha do chão no quadro (a sombra)


def _maos_repouso() -> list[float]:
    return [CENTRO_X - MAO_REPOUSO_DX, MAO_REPOUSO_Y, CENTRO_X + MAO_REPOUSO_DX, MAO_REPOUSO_Y]


def _na_faixa_do_visor(x: float, y: float) -> bool:
    return VISOR_X0 < x < VISOR_X1 and VISOR_Y0 < y < VISOR_Y1


def _cruza_o_visor(x0: float, y0: float, x1: float, y1: float) -> bool:
    n = 16
    return any(_na_faixa_do_visor(x0 + (x1 - x0) * k / n, y0 + (y1 - y0) * k / n) for k in range(1, n))


def contornar(x: float, y: float, tx: float, ty: float) -> Ponto:
    """Para onde a mão mira agora para chegar a (tx, ty) sem passar na frente do visor: se o
    caminho reto atravessa, primeiro sai para o lado do alvo (por trás da cabeça ou por cima)
    e depois sobe ou desce por fora. Um alvo que já está na frente do visor é de propósito."""
    if _na_faixa_do_visor(tx, ty) or not _cruza_o_visor(x, y, tx, ty):
        return tx, ty
    if tx >= CENTRO_X:
        borda, fora = VISOR_X1 + VOLTA_FOLGA, x >= VISOR_X1
    else:
        borda, fora = VISOR_X0 - VOLTA_FOLGA, x <= VISOR_X0
    return (borda, ty) if fora else (borda, y)


def _ciclo_passo(f: float) -> tuple[float, float]:
    """(contato, impulso) de 0 a 1 na fase f do passo: contato no começo (pé no chão, desce),
    impulso depois (empurra e sobe); com ease, sem quina."""
    contato = math.sin(math.pi * min(1.0, f / 0.35)) if f < 0.35 else 0.0
    impulso = math.sin(math.pi * (f - 0.35) / 0.65) if f >= 0.35 else 0.0
    return contato, impulso


def _fator(por_quadro: float, dt: float) -> float:
    """Converte 'aproxima x por quadro a 30 fps' para qualquer dt."""
    return 1 - (1 - por_quadro) ** (dt * 30)


def _lim(v: float, lo: float = -1.0, hi: float = 1.0) -> float:
    return lo if v < lo else (hi if v > hi else v)


def _suave(x: float) -> float:
    x = _lim(x, 0.0, 1.0)
    return x * x * (3 - 2 * x)


def nivel_respiracao(f: float) -> float:
    """0 = vazio, 1 = cheio, na fração `f` (0-1) do ciclo: inspira rápida, expira mais
    longa, segura. Velocidade zero nas emendas: a aceleração da cabeça vira queda das
    antenas, e um tranco ali as faria saltar a cada respiro."""
    ins, exp_ = RESPIRA_FASES
    if f < ins:
        return _suave(1 - (1 - f / ins) ** 1.6)    # sobe cedo, chega devagar
    if f < ins + exp_:
        return 1 - _suave((f - ins) / exp_)
    return 0.0


class Animador:
    def __init__(self, rng: random.Random | None = None, humor: Humor = Humor.NORMAL):
        self._rng = rng or random.Random()
        self.t = 0.0
        self._troca = TrocaHumor(humor)
        self._gesto, self._gesto_fim, self._gesto_inicio = Gesto.NENHUM, 0.0, 0.0
        self._maos_cena: tuple[Ponto | None, Ponto | None] | None = None
        self._olhar = [0.0, 0.0]
        self._alvo = [0.0, 0.0]
        self._olhar_fixo_ate = 0.0
        self._olhadela_em, self._olhadela_espera = 0.0, 1.5
        self._seguir: Ponto | None = None
        self._piscando, self._inicio_piscar = False, 0.0
        self._lenta_inicio: float | None = None
        self._led_aceso_ate, self._led_aceso_dur = 0.0, 1.0
        self._espera_piscar = self._rng.uniform(1.2, 3.5)
        self._efeito, self._efeito_inicio, self._efeito_dur = Efeito.NENHUM, 0.0, 0.0
        self._prox_bocejo = self._rng.uniform(6, 12)
        self._bolha_inicio: float | None = None
        self._prox_bolha = self._rng.uniform(20, 40)
        self._pulo_inicio: float | None = None
        self._pulo_pousou = False
        self._toque: tuple[float, float] | None = None   # (início, lado) do toque na bola
        self._abaixar_ate = 0.0
        self._fase_passo = 0.0
        self._ultima_silaba: float | None = None
        self._maos = _maos_repouso()
        self._y_cab = self._vy_cab = self._v_virar = 0.0
        self._primeiro = True
        self._fase_helice = 0.0
        # respiração e antenas: um sorteio próprio, tirado do estado do rng sem gastá-lo
        # (o rng é o mesmo das cenas e falas; gastar um número mudaria as sequências delas)
        self._rng_idle = random.Random(hash(self._rng.getstate()[1]))
        self._resp_f, self._resp_dur = 0.0, self._rng_idle.uniform(*RESPIRA_S)
        self._desvio, self._desvio_alvo, self._desvio_prox = 0.0, 0.0, 0.0
        self.corar = False
        self.helice = False
        self.no_chao = True                 # quem sabe é o mundo; o Comportamento avisa a cada quadro
        self.gravidade = (0.0, 1.0)         # o "para baixo" no corpo girado (o Comportamento avisa)
        self.antenas_deitadas = False       # de ponta-cabeça no chão: as antenas deitam para fora
        self.ajuste: Callable[[Rosto], None] | None = None
        self.em_repouso = False
        self._molas_no_rosto(humor)

    # ------------------------------------------------------------ estado
    @property
    def humor(self) -> Humor:
        return self._troca.atual

    @property
    def humor_alvo(self) -> Humor:
        return self._troca.alvo()

    @property
    def efeito_ativo(self) -> Efeito:
        return self._efeito

    @property
    def gesto_ativo(self) -> Gesto:
        return self._gesto

    def _molas_no_rosto(self, h: Humor) -> None:
        r = rosto_do_humor(h)
        self._olho_m = [[Mola(getattr(r.olhos[l], c)) for c in OLHO_CAMPOS] for l in range(2)]
        self._virar_m, self._sx_m, self._sy_m, self._pop_m = Mola(r.virar), Mola(r.sx), Mola(r.sy), Mola(r.pop)
        self._queda_m = [Mola(r.queda_e), Mola(r.queda_d)]
        self._bal_m = [Mola(), Mola()]

    # ------------------------------------------------------------ comandos
    def definir(self, h: Humor) -> None:
        """Troca de humor escondida numa piscada (~140 ms)."""
        self._troca.pedir(h, self.t)

    def definir_ja(self, h: Humor) -> None:
        self._troca.ja(h)
        self._molas_no_rosto(h)
        self._olhadela_espera = 0.0

    def efeito(self, ef: Efeito, dur: float | None = None) -> None:
        self._efeito = ef
        self._efeito_inicio = self.t
        self._efeito_dur = dur if dur else EFEITO_DURACAO.get(ef, 0.0)

    def gesto(self, g: Gesto, dur: float) -> None:
        self._gesto, self._gesto_fim, self._gesto_inicio = g, self.t + dur, self.t

    def maos_cena(self, esq: Ponto | None, dir: Ponto | None) -> None:
        """Mãos comandadas por uma cena (segurar adereço). None = repouso."""
        self._maos_cena = None if esq is None and dir is None else (esq, dir)

    def olhar_para(self, x: float, y: float, segurar: float = OLHAR_FIXO_S) -> None:
        self._alvo = [_lim(x), _lim(y)]
        self._olhar_fixo_ate = self.t + segurar

    def seguir(self, alvo: Ponto | None) -> None:
        self._seguir = alvo

    def acender_led(self, segundos: float) -> None:
        """O LED das antenas acende e apaga uma vez, devagar."""
        self._led_aceso_ate, self._led_aceso_dur = self.t + segundos, segundos

    def girar_antenas(self, graus_s: float) -> None:
        """Empurra o balanço das antenas (a rodinha do mouse): a mola delas volta sozinha."""
        for m in self._bal_m:
            m.v += graus_s

    def piscar_devagar(self) -> None:
        """Fecha os olhos bem devagar e abre (a piscada lenta de quem está à vontade)."""
        self._lenta_inicio = self.t

    @property
    def piscando_devagar(self) -> bool:
        return self._lenta_inicio is not None

    def abaixar(self, segundos: float) -> None:
        """Agacha e segura (o avião passa por cima)."""
        self._abaixar_ate = self.t + segundos

    @property
    def abaixado(self) -> bool:
        return self.t < self._abaixar_ate

    def toque(self, lado: float) -> None:
        """Toque na bola com a mão do lado (+1 direita, -1 esquerda): antecipa e sobe.
        O contato é TOQUE_ANTECIPA_S depois de chamar."""
        self._toque = (self.t, 1.0 if lado >= 0 else -1.0)

    def pular(self) -> None:
        self._pulo_inicio, self._pulo_pousou = self.t, False

    def pousou(self, forca: float) -> None:
        """Achatamento do pouso: `forca` de 0 a 1 (uma queda alta é 1; passa disso, é teto)."""
        f = max(0.0, min(1.0, forca))
        self.impulso(POUSO_IMPULSO[0] * f, POUSO_IMPULSO[1] * f)

    def silaba(self) -> None:
        self._ultima_silaba = self.t

    def impulso(self, dsx: float, dsy: float) -> None:
        self._sx_m.v += dsx
        self._sy_m.v += dsy

    # ------------------------------------------------------------ passo
    def passo(self, dt: float, andando: float = 0.0, acel: Ponto = (0.0, 0.0)) -> Quadro:
        dt = max(1e-4, min(dt, 0.1))
        self.t += dt
        t = self.t
        rng = self._rng

        if self._gesto != Gesto.NENHUM and t >= self._gesto_fim:
            self._gesto = Gesto.NENHUM
        gesto = self._gesto

        # troca de humor (piscada que mascara a troca)
        antes = self._troca.atual
        fator_piscar = self._troca.tick(t)
        hm = self._troca.atual
        if hm != antes:
            self._olhadela_espera = 0.0

        # piscar
        if not self._troca.trocando and hm in PODE_PISCAR:
            if not self._piscando and t - self._inicio_piscar >= self._espera_piscar:
                self._piscando, self._inicio_piscar = True, t
            if self._piscando:
                f = (t - self._inicio_piscar) / (0.9 if hm == Humor.SONOLENTO else 0.15)
                if f >= 1:
                    self._piscando = False
                    self._inicio_piscar = t
                    self._espera_piscar = 0.09 if rng.randrange(6) == 0 else rng.uniform(2.2, 5.6)
                else:
                    fator_piscar = abs(1 - 2 * f)
        else:
            self._piscando = False
        if self._lenta_inicio is not None:          # piscada lenta: por cima da comum, sem mexer nela
            tl = t - self._lenta_inicio
            if tl >= sum(LENTA_S) or hm not in PODE_PISCAR:
                self._lenta_inicio = None
            else:
                fator_piscar = min(fator_piscar, _abertura_lenta(tl))

        # alvo do rosto: humor + vida do humor + efeito
        alvo = rosto_do_humor(hm)
        humor_vivo(hm, t, alvo)
        if hm == Humor.SONOLENTO and self._efeito == Efeito.NENHUM and t >= self._prox_bocejo:
            self.efeito(Efeito.BOCEJO)
            self._prox_bocejo = t + rng.uniform(9, 16)
        bolha_t = None
        if hm == Humor.DORMINDO:
            if self._bolha_inicio is None and t >= self._prox_bolha:
                self._bolha_inicio = t
            if self._bolha_inicio is not None:
                tb = t - self._bolha_inicio
                if tb >= BOLHA_ENCHE_S and self._efeito != Efeito.TREMOR:
                    self.efeito(Efeito.TREMOR, 0.2)
                if tb >= BOLHA_ENCHE_S + BOLHA_ESTOURO_S:
                    self._bolha_inicio = None
                    self._prox_bolha = t + rng.uniform(45, 90)
                else:
                    bolha_t = tb
        else:
            self._bolha_inicio = None

        olhar_efeito = None
        com_efeito = self._efeito != Efeito.NENHUM and t - self._efeito_inicio < self._efeito_dur
        if com_efeito:
            olhar_efeito = efeito_aplicar(self._efeito, t - self._efeito_inicio, self._efeito_dur, alvo)
        else:
            self._efeito = Efeito.NENHUM

        # olhar: passeia sozinho no ritmo do humor
        ritmo = ritmo_olhar(hm)
        mandado = t < self._olhar_fixo_ate
        if not mandado and t - self._olhadela_em >= self._olhadela_espera:
            self._alvo = list(sortear_olhar(ritmo, rng.uniform(-1, 1), rng.uniform(-1, 1), rng.random()))
            self._olhadela_em = t
            self._olhadela_espera = rng.uniform(ritmo.espera_min, ritmo.espera_max)
        ax, ay = self._alvo
        vel = 0.35 if mandado else ritmo.velocidade
        if self._seguir is not None and not mandado:
            ax, ay = self._seguir
            vel = 0.35
        if hm in (Humor.DORMINDO, Humor.DESLIGADO):     # desligado: a cabeça não segue nada
            ax, ay = 0.0, 0.5
        if gesto == Gesto.COCAR:
            ax, ay, vel = 0.6, -0.8, 0.35
        if olhar_efeito is not None:
            (ax, ay), vel = olhar_efeito, 0.35
        k = _fator(vel, dt)
        self._olhar[0] += (ax - self._olhar[0]) * k
        self._olhar[1] += (ay - self._olhar[1]) * k

        # cabeça orienta: caminho e olhar
        if abs(andando) > 0.05:
            alvo.virar += 0.45 * andando
        alvo.virar += self._olhar[0] * 0.3
        if gesto == Gesto.DANCAR:
            alvo.virar = math.sin(t * 4) * 0.5
        if gesto == Gesto.COCAR:
            alvo.virar -= 0.25
        alvo.virar = _lim(alvo.virar)
        if self.helice:
            alvo.queda_e = alvo.queda_d = -1
        if self.ajuste is not None:
            self.ajuste(alvo)

        # pulinho e passo mexem na escala (a mola leva até lá; o pouso é um impulso)
        fase_pulo = self._fase_pulo(t)
        abaixado = t < self._abaixar_ate
        if abaixado:
            alvo.sx, alvo.sy = alvo.sx * ABAIXA[0], alvo.sy * ABAIXA[1]
        if fase_pulo == "agacha":
            alvo.sx, alvo.sy = alvo.sx * PULO_AGACHA[0], alvo.sy * PULO_AGACHA[1]
        elif fase_pulo == "sobe":
            alvo.sx, alvo.sy = alvo.sx * PULO_ESTICA[0], alvo.sy * PULO_ESTICA[1]
        elif fase_pulo == "pousa" and not self._pulo_pousou:
            self._pulo_pousou = True
            self.pousou(PULO_FORCA)
        rapidez = min(1.0, abs(andando))
        passo_bob = 0.0
        if rapidez > 0.05:
            self._fase_passo = (self._fase_passo + dt * PASSO_HZ * rapidez) % 1.0
            contato, impulso = _ciclo_passo(self._fase_passo)
            alvo.sx *= 1 + (PASSO_CONTATO_SX - 1) * contato * rapidez
            alvo.sy *= 1 + (PASSO_IMPULSO_SY - 1) * impulso * rapidez
            passo_bob = (PASSO_DESCE_U * contato - PASSO_SOBE_U * impulso) * rapidez

        # molas
        parado = True
        rosto = Rosto()
        for l in range(2):
            o_alvo, o_saida = alvo.olhos[l], rosto.olhos[l]
            for i, campo in enumerate(OLHO_CAMPOS):
                a = getattr(o_alvo, campo)
                m = self._olho_m[l][i]
                mola_passo(m, a, dt, *MOLA_OLHO)
                parado &= mola_parada(m, a)
                setattr(o_saida, campo, m.x)
            o_saida.forma, o_saida.brilho, o_saida.giro = o_alvo.forma, o_alvo.brilho, o_alvo.giro
        virar_antes = self._virar_m.x
        for m, a, (fz, am) in ((self._virar_m, alvo.virar, MOLA_VIRAR), (self._sx_m, alvo.sx, MOLA_CAB),
                               (self._sy_m, alvo.sy, MOLA_CAB), (self._pop_m, alvo.pop, MOLA_POP)):
            mola_passo(m, a, dt, fz, am)
            parado &= mola_parada(m, a)
        rosto.virar, rosto.sx, rosto.sy = self._virar_m.x, self._sx_m.x, self._sy_m.x
        rosto.pop = max(0.0, self._pop_m.x)

        # mãos: só aparecem quando agem
        alvo_maos = self._alvo_maos(hm, gesto, t)
        km = _fator(0.3, dt)
        for i in (0, 2):
            if self._maos_cena is None:              # a cena escolhe o caminho dela
                mx, my = contornar(self._maos[i], self._maos[i + 1], alvo_maos[i], alvo_maos[i + 1])
            else:
                mx, my = alvo_maos[i], alvo_maos[i + 1]
            self._maos[i] += (mx - self._maos[i]) * km
            self._maos[i + 1] += (my - self._maos[i + 1]) * km
        maos_quietas = all(abs(self._maos[i] - alvo_maos[i]) < 0.05 for i in (1, 3))

        # LED das antenas
        led = self._led(hm, t)
        cor = {Humor.CORACAO: COR_ROSA, Humor.INDISPOSTO: COR_OLHOS_INDISPOSTO}.get(hm, COR_OLHOS)
        if gesto == Gesto.DANCAR:                   # sobe a 1,0 no tempo da batida do corpo
            led = max(led, 0.6 + 0.4 * (0.5 + 0.5 * math.sin(t * 8)))
        if t < self._led_aceso_ate:                 # acende e apaga devagar (sem piscar de alarme)
            led = max(led, math.sin(math.pi * (1 - (self._led_aceso_ate - t) / self._led_aceso_dur)))

        # falando: cada sílaba acende o LED e aperta os olhos
        abertura = fator_piscar
        falando = self._ultima_silaba is not None and t - self._ultima_silaba < 0.4
        if self._ultima_silaba is not None and t - self._ultima_silaba < 0.12:
            fs = 1 - (t - self._ultima_silaba) / 0.12
            led = max(led, fs)
            if hm not in (Humor.FELIZ, Humor.CORACAO):
                abertura *= 1 - 0.18 * fs

        # respiração, passinhos, quicar e pulo (em u)
        self._resp_f += dt / (ZZZ_CICLO_S if hm == Humor.DORMINDO else self._resp_dur)
        if self._resp_f >= 1:
            self._resp_f %= 1.0
            self._resp_dur = self._rng_idle.uniform(*RESPIRA_S)
        bob = RESPIRA_U * (1 - 2 * nivel_respiracao(self._resp_f))
        if hm in (Humor.PEGO, Humor.DESLIGADO):    # desligado: nem respira
            bob = 0.0
        bob += passo_bob
        if hm == Humor.ANIMADO:
            bob = -abs(math.sin(t * math.pi / 0.55)) * 1.0
        if gesto in (Gesto.DANCAR, Gesto.COMEMORAR):
            bob = -abs(math.sin(t * 8)) * 1.5
        if fase_pulo == "agacha":
            k = min(1.0, (t - self._pulo_inicio) / PULO_ANTECIPA_S)
            bob = max(bob, 0.0) + PULO_AGACHA_U * math.sin(k * math.pi / 2)
        elif fase_pulo in ("sobe", "desce"):
            h = (t - self._pulo_inicio - PULO_ANTECIPA_S) / PULO_S
            bob -= (1.0 - abs(2.0 * h - 1.0) ** PULO_TOPO) * PULO_U
        elif fase_pulo == "pousa":
            self._pulo_inicio = None
        if abaixado:
            bob = max(bob, 0.0) + ABAIXA_U

        # antenas com inércia: atrasam quando a cabeça (ou o corpo) acelera
        vy = 0.0 if self._primeiro else (bob - self._y_cab) / dt
        a_y = 0.0 if self._primeiro else (vy - self._vy_cab) / dt
        vv = 0.0 if self._primeiro else (self._virar_m.x - virar_antes) / dt
        a_v = 0.0 if self._primeiro else (vv - self._v_virar) / dt
        self._y_cab, self._vy_cab, self._v_virar = bob, vy, vv
        self._primeiro = False
        a_y = _lim(a_y + acel[1], -400.0, 400.0)
        a_v = _lim(a_v, -60.0, 60.0)
        a_x = _lim(acel[0], -400.0, 400.0)
        quedas_alvo = (alvo.queda_e, alvo.queda_d)
        if self.antenas_deitadas:
            quedas_alvo = (ANT_DEITADAS, ANT_DEITADAS)
        if t >= self._desvio_prox:
            self._desvio_alvo = self._rng_idle.uniform(-1, 1) * ANT_DESVIO_GRAUS
            self._desvio_prox = t + self._rng_idle.uniform(*ANT_DESVIO_S)
        self._desvio += (self._desvio_alvo - self._desvio) * _fator(0.04, dt)
        bal_base = self._desvio + (math.sin(t * 8) * 18 if gesto == Gesto.DANCAR else 0)
        bal_base += ANT_GRAVIDADE_GRAUS * self.gravidade[0]      # girado: pendem para o chão
        for s in range(2):
            self._queda_m[s].v += -a_y * INERCIA_QUEDA * dt
            self._bal_m[s].v += (-a_v * INERCIA_BAL - a_x * INERCIA_BAL_CORPO) * dt
            mola_passo(self._queda_m[s], quedas_alvo[s], dt, *MOLA_ANT)
            mola_passo(self._bal_m[s], bal_base, dt, *MOLA_BAL)
        rosto.queda_e = _lim(self._queda_m[0].x, -1.1, 1.3)
        rosto.queda_d = _lim(self._queda_m[1].x, -1.1, 1.3)

        if self.helice:
            self._fase_helice += 18 * dt
            helice = max(self._fase_helice, 1e-3)
        else:
            self._fase_helice = 0.0
            helice = 0.0

        self.em_repouso = (parado and maos_quietas and not falando and not com_efeito
                           and bolha_t is None and not self._troca.trocando and not self._piscando
                           and self._pulo_inicio is None and gesto == Gesto.NENHUM
                           and hm != Humor.ANIMADO and abs(andando) < 0.02 and not self.helice
                           and abs(self._olhar[0] - ax) < 0.02 and abs(self._olhar[1] - ay) < 0.02)

        ef_t = t - self._efeito_inicio
        return Quadro(
            humor=hm, abertura=abertura, olhar=(self._olhar[0], self._olhar[1]), rosto=rosto,
            balanco=(self._bal_m[0].x, self._bal_m[1].x), led=led, cor_olhos=cor,
            maos=((self._maos[0], self._maos[1]), (self._maos[2], self._maos[3])),
            corar=self.corar or hm in CORAR, bob=bob, helice=helice, t=t, no_chao=self.no_chao,
            coracoes_t=ef_t if com_efeito and self._efeito == Efeito.CORACOES else None,
            notas_t=ef_t if com_efeito and self._efeito == Efeito.BALANCO else None,
            bolha_t=bolha_t, falando=falando,
        )

    def _fase_pulo(self, t: float) -> str:
        """'' (sem pulo), 'agacha', 'sobe', 'desce' ou 'pousa' (o quadro em que toca o chão)."""
        if self._pulo_inicio is None:
            return ""
        dt_p = t - self._pulo_inicio
        if dt_p < PULO_ANTECIPA_S:
            return "agacha"
        h = (dt_p - PULO_ANTECIPA_S) / PULO_S
        if h >= 1.0:
            return "pousa"
        return "sobe" if h < 0.4 else "desce"

    def _alvo_maos(self, hm: Humor, g: Gesto, t: float) -> list[float]:
        eX, eY, dX, dY = _maos_repouso()
        respira = 0.0 if hm == Humor.PEGO else math.sin(t * 2.0) * 0.15
        eY += respira
        dY -= respira
        s = math.sin
        if g == Gesto.ACENAR:
            dt_g = t - self._gesto_inicio
            if dt_g < ACENO_ANTECIPA_S:                         # antecipação: desce um pouco
                dY += ACENO_DESCE_U
            else:
                ang = ACENO_ANG + ACENO_ABRE * s((dt_g - ACENO_ANTECIPA_S) * ACENO_FREQ)
                dX = ACENO_PIVO[0] + math.cos(ang) * ACENO_RAIO
                dY = ACENO_PIVO[1] - math.sin(ang) * ACENO_RAIO
        elif g == Gesto.COMEMORAR:
            eX, eY, dX, dY = 1.8, 5.2 + s(t * 16) * 0.8, 24.2, 5.2 - s(t * 16) * 0.8
        elif g == Gesto.COCAR:
            eX, eY = 5.8 + s(t * 22) * 0.7, 7.6
        elif g == Gesto.DANCAR:
            eX, eY, dX, dY = 0.4, 13 + s(t * 8) * 7, 25.6, 13 - s(t * 8) * 7     # pelos lados
        elif g == Gesto.CINTURA:
            eX, eY, dX, dY = 1.6, 20.6, 24.4, 20.6
        elif g == Gesto.CRUZAR:
            eX, eY, dX, dY = 14.3, 21.6, 11.7, 21.6
        elif g == Gesto.ESFREGAR:
            eX, eY = 11.4 + s(t * 18) * 0.5, 21.4 + math.cos(t * 18) * 0.25
            dX, dY = 14.6 - s(t * 18) * 0.5, 21.4 - math.cos(t * 18) * 0.25
        elif g == Gesto.ROSTO:
            eX, eY, dX, dY = 3.8, 18.8, 22.2, 18.8
        elif g == Gesto.SEGREDO:
            dX, dY = 24.3, 15.5
        elif g == Gesto.ESCONDER:
            eY = dY = CAB_BASE - 1.0
        elif g == Gesto.PENDER:
            eX, dX, eY, dY = 9.0, 17.0, CAB_BASE + 1.3, CAB_BASE + 1.3
        elif g == Gesto.PENDURADO:
            eX, eY, dX, dY = 1.0, 6.6 + s(t * 5) * 0.4, 25.0, 6.6 - s(t * 5) * 0.4  # acima dos cantos
        if self._toque is not None:
            dt_t, lado = t - self._toque[0], self._toque[1]
            if dt_t >= TOQUE_S:
                self._toque = None
            else:
                if dt_t < TOQUE_ANTECIPA_S:
                    f = _suave(dt_t / TOQUE_ANTECIPA_S)
                    ox, oy = -TOQUE_RECUA_U[0] * f, TOQUE_RECUA_U[1] * f
                else:
                    f = math.sin(math.pi * (dt_t - TOQUE_ANTECIPA_S) / (TOQUE_S - TOQUE_ANTECIPA_S))
                    ox, oy = TOQUE_SOBE_U[0] * f, -TOQUE_SOBE_U[1] * f
                if lado > 0:
                    dX, dY = dX + ox, dY + oy
                else:
                    eX, eY = eX - ox, eY + oy
        if self._maos_cena is not None:
            esq, dir_ = self._maos_cena
            if esq is not None:
                eX, eY = esq
            if dir_ is not None:
                dX, dY = dir_
        if hm == Humor.DORMINDO and self._maos_cena is None:
            eY = dY = MAO_REPOUSO_Y + 0.4
        return [eX, eY, dX, dY]

    def _led(self, hm: Humor, t: float) -> float:
        s = math.sin
        if hm == Humor.ATENTO:
            return 0.9
        if hm == Humor.ANIMADO:
            return 0.85
        if hm == Humor.DORMINDO:
            return 0.12 + 0.12 * s(t * 1.5)
        if hm == Humor.ERRO:                        # tonto: fixo e baixo, nada de alarme
            return 0.25
        if hm == Humor.ENTEDIADO:
            return 0.1
        if hm == Humor.DESLIGADO:                   # a primeira vez: só a cena acende
            return 0.0
        if hm == Humor.SONOLENTO:
            return 0.2 + 0.1 * s(t * 1.2)
        if hm == Humor.PENSANDO:                    # uma piscada lenta a cada 2 s
            f = math.fmod(t, 2.0)
            return 0.3 + (0.3 * s(math.pi * f / 0.7) if f < 0.7 else 0.0)
        if hm == Humor.INDISPOSTO:
            return 0.2
        return 0.6                                  # em repouso o LED não pulsa
