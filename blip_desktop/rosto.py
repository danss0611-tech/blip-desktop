"""Rosto do Blip: humores, olhos, efeitos e troca por piscada.

Porte direto de mascote_regras.cpp / mascote.h do aparelho, com os mesmos
números (tempos em segundos). Também guarda a geometria do quadro de 26 x 26 u,
usada pelo desenho, pela animação e pelo mundo.
"""
from __future__ import annotations

import math
from dataclasses import dataclass, field, fields
from enum import Enum, auto

# ---------- geometria do quadro (mascote.cpp) ----------
QUADRO_U = 26.0
CAB_Y, CAB_L, CAB_A, CAB_R = 8.0, 22.0, 15.0, 4.0
CAB_BASE = CAB_Y + CAB_A                 # 23: achatar/esticar ancora aqui
BORDA = 0.9
CENTRO_X = 13.0
OLHO_Y = CAB_Y + CAB_A / 2               # centro do visor
OLHAR_AX, OLHAR_AY = 2.4, 1.6
OLHO_ESC = 1.85                          # olho 1,85x a "unidade de olho"
ANT_DX, ANT_LEN = 5.5, 5.0
BASE_U = 25.0                            # linha dos "pés" (ponta das mãos em repouso)
MAO_R = 2.1                              # patinha: a 1,5 lia como rodinha
MAO_REPOUSO_DX, MAO_REPOUSO_Y = 4.5, BASE_U - MAO_R   # metade atrás da base da cabeça


class Humor(Enum):
    NORMAL = auto()
    PISCANDO = auto()
    FELIZ = auto()
    DORMINDO = auto()
    TRISTE = auto()
    ATENTO = auto()
    ERRO = auto()
    SURPRESO = auto()
    BRAVO = auto()
    CORACAO = auto()
    BRILHO = auto()
    CONFUSO = auto()
    PISCADELA = auto()
    CARREGANDO = auto()   # atualizando: uma rodinha só no meio do visor, no lugar dos olhos
    ENTEDIADO = auto()
    SONOLENTO = auto()
    ANIMADO = auto()
    INDISPOSTO = auto()
    PENSANDO = auto()
    ORGULHOSO = auto()
    TRAMANDO = auto()
    RECUSANDO = auto()
    PEGO = auto()
    PERGUNTA = auto()
    ENCANTADO = auto()
    SEGREDO = auto()
    DESLIGADO = auto()    # a primeira vez, na caixa: visor apagado, sem olhos, antenas caídas


class Forma(Enum):
    PILULA = auto()
    ARCO = auto()        # ^  (feliz)
    CURVA = auto()       # ‿  (dormindo)
    CORACAO = auto()
    ESPIRAL = auto()     # @ (tonto): espiral na cor dos olhos, no lugar do X vermelho
    NENHUM = auto()      # olho que não aparece
    CARREGANDO = auto()  # rodinha de carregamento (arco de 270° girando)
    REDONDO = auto()     # o o  (surpreso): pílula de cantos inteiros, pisca como ela
    CONTENTE = auto()    # ‿ aceso (orgulhoso): a curva do sono, na cor cheia dos olhos


class Efeito(Enum):
    NENHUM = auto()
    MENEIO = auto()      # "não, não, não"
    SUSTO = auto()       # encolhe, estica, olhos saltam
    SUSPIRO = auto()     # alívio
    BOCEJO = auto()
    TREMOR = auto()
    REVIRAR = auto()     # um olho gira, depois suspira (cedendo)
    MURCHAR = auto()
    ESTICAR = auto()     # exclamação
    BALANCO = auto()     # cantarolar
    ASSOBIO = auto()
    CORACOES = auto()    # carinho
    EMBALO = auto()      # balança devagar, olhos meio fechados, quieto (sem nota)


@dataclass
class Olho:                 # medidas em "unidade de olho" (olho normal = 3 x 4)
    w: float = 3.0
    h: float = 4.0
    palp_cima: float = 0.0
    inclina: float = 0.0    # + cai pra dentro (bravo), - pra fora (triste)
    palp_baixo: float = 0.0
    dx: float = 0.0
    dy: float = 0.0
    forma: Forma = Forma.PILULA
    brilho: int = 0         # pontos de brilho no olho (0, 1 ou 2; True conta 1)
    giro: float = 0.0       # rad: ângulo da rodinha (não interpola)


OLHO_CAMPOS = ("w", "h", "palp_cima", "inclina", "palp_baixo", "dx", "dy")


@dataclass
class Rosto:
    olhos: list[Olho] = field(default_factory=lambda: [Olho(), Olho()])
    virar: float = 0.0
    sx: float = 1.0
    sy: float = 1.0
    pop: float = 0.0
    queda_e: float = 0.0
    queda_d: float = 0.0


def base_antena_u(R: Rosto, s: int) -> tuple[float, float]:
    """Onde a antena do lado `s` (-1 esquerda, 1 direita) sai da cabeça, em u do quadro."""
    return CENTRO_X + s * ANT_DX * R.sx + R.virar * 1.0, CAB_BASE - CAB_A * R.sy + 0.4


def ponta_antena_u(R: Rosto, balanco: float, s: int, antenas: float = 1.0) -> tuple[float, float]:
    """A ponta da antena (o LED), em u do quadro: o desenho e o clique usam a mesma conta.
    `balanco` em graus (Quadro.balanco do lado); `antenas` < 1 encolhe (chapéu), > 1 estica."""
    bx, by = base_antena_u(R, s)
    queda = R.queda_e if s < 0 else R.queda_d
    ang = math.radians(s * (18 + queda * 55) + balanco)
    comp = (ANT_LEN - max(0.0, queda) * 0.7) * antenas
    return bx + comp * math.sin(ang), by - comp * math.cos(ang)


def _ambos(r: Rosto, **kw) -> None:
    for o in r.olhos:
        for k, v in kw.items():
            setattr(o, k, v)


def _queda(r: Rosto, q: float) -> None:
    r.queda_e = r.queda_d = q


OLHO_DX = 4.7   # meia distância entre os olhos (u)
VIRAR_DX = 2.2  # quanto o meio do rosto anda com a cabeça toda virada (u)
RODINHA_W = 4.0  # a rodinha de carregamento, em unidade de olho (o olho normal é 3 x 4)


def rosto_do_humor(h: Humor) -> Rosto:
    r = Rosto()
    H = Humor
    if h == H.PISCANDO:
        _ambos(r, palp_cima=1)
    elif h == H.FELIZ:
        _ambos(r, forma=Forma.ARCO); r.sx, r.sy = 1.03, 0.97; _queda(r, -0.5)
    elif h == H.DORMINDO:
        _ambos(r, forma=Forma.CURVA, h=2.4, dy=0.6); r.virar, r.sy = 0.15, 0.95; _queda(r, 1)
    elif h == H.TRISTE:                 # pequenos e baixos, canto de dentro levantado
        _ambos(r, w=2.7, h=3.3, dy=0.8, palp_cima=0.2, inclina=-0.9); r.sy = 0.94; _queda(r, 1.1)
    elif h == H.ATENTO:                 # um pouco maiores e mais altos, antenas eretas
        _ambos(r, w=3.2, h=4.9, dy=-0.5); r.sx, r.sy = 0.98, 1.04; _queda(r, -0.33)
    elif h == H.ERRO:
        # "tonto", não "falha": espirais de tamanhos diferentes, cabeça torta, antenas tortas
        _ambos(r, forma=Forma.ESPIRAL, w=3.6, h=3.6); r.olhos[1].w = r.olhos[1].h = 2.9
        r.virar = -0.15; r.queda_e, r.queda_d = 0.9, -0.4
    elif h == H.SURPRESO:               # "o o": redondos e menores, cabeça esticada
        _ambos(r, forma=Forma.REDONDO, w=3.2, h=3.2); r.sx, r.sy = 0.96, 1.08; _queda(r, -0.33)
    elif h == H.BRAVO:
        _ambos(r, h=3.6, palp_cima=0.3, inclina=1); r.sx, r.sy = 1.06, 0.94
    elif h == H.CORACAO:
        _ambos(r, forma=Forma.CORACAO); _queda(r, -0.5)
    elif h in (H.BRILHO, H.ENCANTADO):  # fundidos: grandes, dois brilhos e corar
        _ambos(r, w=3.8, h=4.8, brilho=2); r.sy = 1.05; _queda(r, -1)
    elif h == H.CONFUSO:
        o = r.olhos[0]; o.w, o.h, o.dy = 2.0, 2.4, 0.6
        r.virar, r.queda_e, r.queda_d = -0.2, -0.3, 0.6
    elif h == H.PISCADELA:
        r.olhos[1].forma = Forma.ARCO
    elif h == H.ENTEDIADO:              # pálpebra reta e baixa, olhando de lado
        _ambos(r, palp_cima=0.6, dx=0.7, dy=0.2); r.virar, r.sy = 0.55, 0.97
        r.queda_e, r.queda_d = -0.6, 0.8                                 # caídas para o mesmo lado
    elif h == H.SONOLENTO:              # pálpebras pesadas, cabeça afundada, antenas caídas
        _ambos(r, palp_cima=0.72, palp_baixo=0.12, dy=0.4); r.sy = 0.93; _queda(r, 1)
    elif h == H.ANIMADO:                # ^ ^ maiores que os do feliz (e o quique)
        _ambos(r, forma=Forma.ARCO, w=3.8, h=4.3, dy=-0.2); r.sx, r.sy = 1.02, 1.03; _queda(r, -0.7)
    elif h == H.INDISPOSTO:             # menores, cor apagada (animacao), antenas murchas tortas
        _ambos(r, w=2.5, h=3.1, dy=0.4); r.sy, r.virar = 0.96, -0.15
        r.olhos[0].h, r.olhos[0].dy = 2.7, 0.6                          # um olho mais caído
        r.queda_e, r.queda_d = 1.2, 0.35
    elif h == H.PENSANDO:
        o = r.olhos[0]; o.w, o.h, o.dy = 2.6, 3.4, -0.2
        r.virar, r.queda_e, r.queda_d = 0.3, -0.2, 0.2
    elif h == H.ORGULHOSO:              # olhos fechados em arco (contente consigo), queixo erguido
        _ambos(r, forma=Forma.CONTENTE, w=3.6, h=3.6, dy=-0.9)
        r.virar, r.sy = 0.2, 1.05; _queda(r, 0.35)
    elif h == H.TRAMANDO:
        _ambos(r, palp_cima=0.4, inclina=0.7, palp_baixo=0.3)
        r.virar, r.sx, r.sy = 0.3, 1.06, 0.94; _queda(r, 0.3)
    elif h == H.RECUSANDO:              # olhos fechados retos, cara virada, antenas para o outro lado
        _ambos(r, w=3.0, h=0.8, dx=0.7, dy=-0.2)
        r.virar, r.sy = 0.8, 1.03
        r.queda_e, r.queda_d = 0.9, -0.7
    elif h == H.PEGO:                   # olhos grandes e altos, cabeça encolhida
        _ambos(r, w=3.6, h=4.6, dy=-0.35); r.sx, r.sy = 1.04, 0.94; _queda(r, 0.35)
    elif h == H.PERGUNTA:
        a, b = r.olhos
        a.w, a.h, a.dy = 2.8, 3.6, 0.1
        b.w, b.h, b.dy = 3.3, 4.5, -0.2
        r.virar, r.queda_e, r.queda_d = 0.15, 0.2, -0.4
    elif h == H.SEGREDO:
        _ambos(r, palp_cima=0.25, inclina=0.3); r.virar = 0.45; _queda(r, 0.2)
    elif h == H.CARREGANDO:             # uma rodinha só, no meio do visor: o outro olho some
        a, b = r.olhos
        a.forma, a.w, a.h = Forma.CARREGANDO, RODINHA_W, RODINHA_W
        b.forma = Forma.NENHUM
    elif h == H.DESLIGADO:
        _ambos(r, forma=Forma.NENHUM); r.sy = 0.97; _queda(r, 1.1)
    return r


def copiar_rosto(r: Rosto) -> Rosto:
    return Rosto([Olho(**{f.name: getattr(o, f.name) for f in fields(Olho)}) for o in r.olhos],
                 r.virar, r.sx, r.sy, r.pop, r.queda_e, r.queda_d)


def _lim01(v: float) -> float:
    return 0.0 if v < 0 else (1.0 if v > 1 else v)


def palp_cobre(palp: float, inclina: float, lado_de_dentro: bool) -> float:
    return _lim01(palp + (inclina if lado_de_dentro else -inclina) * 0.3)


def olho_virado(lado: int, virar: float) -> tuple[float, float]:
    """Cabeça virada: centro x do olho (u, a partir do meio do visor) e escala."""
    a = abs(virar)
    cx = lado * OLHO_DX * (1 - 0.25 * a) + virar * VIRAR_DX
    longe = virar != 0 and ((lado > 0) == (virar > 0))
    return cx, (1 - 0.3 * a) if longe else (1 + 0.15 * a)


# ---------- efeitos com tempo ----------
EFEITO_DURACAO: dict[Efeito, float] = {
    Efeito.MENEIO: 1.4, Efeito.SUSTO: 0.75, Efeito.SUSPIRO: 1.0, Efeito.BOCEJO: 1.6,
    Efeito.TREMOR: 0.6, Efeito.REVIRAR: 1.5, Efeito.MURCHAR: 2.5, Efeito.ESTICAR: 0.5,
    Efeito.BALANCO: 3.0, Efeito.ASSOBIO: 2.5, Efeito.CORACOES: 2.6, Efeito.EMBALO: 3.2,
    Efeito.NENHUM: 0.0,
}

DOIS_PI = 2 * math.pi
RODINHA_HZ = 1.2                         # voltas por segundo da rodinha de carregamento


def _misturar(a: float, b: float, f: float) -> float:
    return a + (b - a) * _lim01(f)


def efeito_aplicar(ef: Efeito, ts: float, dur: float, r: Rosto) -> tuple[float, float] | None:
    """Aplica o efeito no instante ts sobre o alvo do rosto. Devolve o olhar
    mandado pelo efeito (ou None)."""
    f = _lim01(ts / dur) if dur > 0 else 0.0
    s = math.sin(math.pi * f)
    if ef == Efeito.MENEIO:
        r.virar += 0.6 * math.sin(ts * DOIS_PI * 2.0)
    elif ef == Efeito.SUSTO:
        if ts < 0.18:
            r.sy *= 0.86; r.sx *= 1.07
        elif ts < 0.75:
            r.sy *= 1.12; r.sx *= 0.93; r.pop = 1
            r.queda_e = r.queda_d = -1
    elif ef == Efeito.SUSPIRO:
        r.sy *= 1 - 0.06 * s
        r.queda_e += 0.5 * s; r.queda_d += 0.5 * s
        for o in r.olhos:
            o.palp_cima = max(o.palp_cima, 0.35 * s)
    elif ef == Efeito.BOCEJO:
        for o in r.olhos:
            o.palp_cima = max(o.palp_cima, 0.95 * s)
            o.palp_baixo = max(o.palp_baixo, 0.3 * s)
        r.sy *= 1 + 0.07 * s
        return 0.0, -0.6 * s
    elif ef == Efeito.TREMOR:
        r.virar += 0.05 * math.sin(ts * DOIS_PI * 11)
        r.sx *= 1 + 0.01 * math.sin(ts * DOIS_PI * 13)
    elif ef == Efeito.REVIRAR:
        if ts < 0.9:
            a = DOIS_PI * ts / 0.9
            r.olhos[1].dx += 0.7 * math.sin(a)
            r.olhos[1].dy += -0.7 * math.cos(a)
        else:
            s2 = math.sin(math.pi * _lim01((ts - 0.9) / 0.6))
            r.sy *= 1 - 0.05 * s2
    elif ef == Efeito.MURCHAR:
        r.queda_e = _misturar(r.queda_e, 1, ts / 0.6)
        r.queda_d = _misturar(r.queda_d, 1, (ts - 0.25) / 0.6)
        r.sy *= 1 - 0.08 * _lim01(ts / 1.2)
    elif ef == Efeito.ESTICAR:
        r.sy *= 1 + 0.12 * s; r.sx *= 1 - 0.05 * s
    elif ef == Efeito.BALANCO:
        r.virar += 0.3 * math.sin(ts * DOIS_PI * 1.0)
    elif ef == Efeito.EMBALO:
        r.virar += 0.2 * s * math.sin(ts * DOIS_PI * 0.6)
        for o in r.olhos:
            o.palp_cima = max(o.palp_cima, 0.35 * s)
    elif ef == Efeito.ASSOBIO:
        r.queda_e = -0.5 + 0.5 * math.sin(ts * DOIS_PI * 1.5)
        r.queda_d = -0.5 + 0.5 * math.sin(ts * DOIS_PI * 1.5 + math.pi)
        return 0.0, -0.8
    return None


def humor_vivo(h: Humor, t: float, r: Rosto) -> None:
    """Movimento que o humor tem sozinho."""
    if h == Humor.BRAVO:
        r.virar += 0.03 * math.sin(t * DOIS_PI * 12)                     # tremor contido
    elif h == Humor.SONOLENTO:
        r.sy *= 1 - 0.03 * (0.5 + 0.5 * math.sin(t * DOIS_PI / 4.0))     # cochila
    elif h == Humor.ENTEDIADO:
        r.virar += 0.12 * math.sin(t * 0.6)                              # tomba de lado
    elif h == Humor.CARREGANDO:
        r.olhos[0].giro = t * DOIS_PI * RODINHA_HZ                       # rodinha girando


# ---------- ritmo do olhar ----------
@dataclass(frozen=True)
class RitmoOlhar:
    espera_min: float
    espera_max: float
    ampl_x: float
    ampl_y: float
    base_y: float
    chance_centro: int
    velocidade: float      # fator de aproximação por quadro a 30 fps


_RITMOS = {
    Humor.ANIMADO: RitmoOlhar(0.45, 1.5, 1.0, 0.7, -0.1, 4, 0.50),
    Humor.ATENTO: RitmoOlhar(1.8, 3.8, 0.5, 0.2, -0.2, 2, 0.25),
    Humor.ENTEDIADO: RitmoOlhar(2.6, 6.0, 1.0, 0.2, 0.5, 0, 0.10),
    Humor.SONOLENTO: RitmoOlhar(3.0, 7.0, 0.4, 0.15, 0.5, 2, 0.06),
    Humor.BRAVO: RitmoOlhar(1.2, 2.6, 0.4, 0.1, 0.1, 0, 0.60),
    Humor.TRISTE: RitmoOlhar(2.5, 5.5, 0.6, 0.15, 0.6, 0, 0.12),
    Humor.CONFUSO: RitmoOlhar(0.6, 1.4, 1.0, 0.4, -0.2, 0, 0.45),
    Humor.SURPRESO: RitmoOlhar(2.0, 4.0, 0.15, 0.1, 0.0, 1, 0.60),
    Humor.PENSANDO: RitmoOlhar(2.5, 5.0, 0.3, 0.2, -0.7, 0, 0.15),
    Humor.TRAMANDO: RitmoOlhar(1.5, 3.0, 0.8, 0.1, 0.1, 0, 0.30),
    Humor.ORGULHOSO: RitmoOlhar(2.5, 5.0, 0.4, 0.1, -0.4, 0, 0.20),
    Humor.RECUSANDO: RitmoOlhar(3.0, 6.0, 0.2, 0.1, -0.3, 0, 0.12),
    Humor.PEGO: RitmoOlhar(60.0, 60.0, 0.0, 0.0, -0.8, 1, 0.50),
    Humor.INDISPOSTO: RitmoOlhar(3.0, 6.5, 0.5, 0.1, 0.4, 0, 0.08),
}
_RITMO_PADRAO = RitmoOlhar(0.9, 3.2, 1.0, 0.6, 0.0, 3, 0.35)


def ritmo_olhar(h: Humor) -> RitmoOlhar:
    return _RITMOS.get(h, _RITMO_PADRAO)


def _lim(v: float) -> float:
    return -1.0 if v < -1 else (1.0 if v > 1 else v)


def sortear_olhar(r: RitmoOlhar, rx: float, ry: float, rcentro: float) -> tuple[float, float]:
    if r.chance_centro and rcentro < 1.0 / r.chance_centro:
        return 0, r.base_y
    return _lim(rx * r.ampl_x), _lim(r.base_y + ry * r.ampl_y)


# ---------- troca de humor mascarada por piscada ----------
TROCA_S = 0.14


class TrocaHumor:
    def __init__(self, h: Humor):
        self.atual = self.pendente = h
        self.trocando = False
        self.inicio = 0.0

    def ja(self, h: Humor) -> None:
        self.atual = self.pendente = h
        self.trocando = False

    def alvo(self) -> Humor:
        return self.pendente if self.trocando else self.atual

    def pedir(self, h: Humor, agora: float) -> None:
        if self.alvo() == h:
            return
        fechando = self.trocando and agora - self.inicio < TROCA_S / 2
        self.pendente = h
        if fechando:              # ainda fechando: troca no meio, como previsto
            return
        if self.atual == h:       # já abrindo com o pedido de antes: volta sem piscar
            self.trocando = False
            return
        self.trocando = True
        self.inicio = agora

    def tick(self, agora: float) -> float:
        """Avança a troca; devolve o fator da pálpebra (1 = aberto, 0 = fechado)."""
        if not self.trocando:
            return 1.0
        f = (agora - self.inicio) / TROCA_S
        if f >= 0.5:
            self.atual = self.pendente
        if f >= 1:
            self.trocando = False
            return 1.0
        return 1 - 2 * f if f < 0.5 else 2 * f - 1


PODE_PISCAR = frozenset({
    Humor.NORMAL, Humor.ATENTO, Humor.SURPRESO, Humor.BRILHO, Humor.TRISTE, Humor.BRAVO,
    Humor.CONFUSO, Humor.ENTEDIADO, Humor.SONOLENTO, Humor.ANIMADO, Humor.INDISPOSTO,
    Humor.PENSANDO, Humor.ORGULHOSO, Humor.TRAMANDO, Humor.RECUSANDO, Humor.PERGUNTA,
    Humor.ENCANTADO, Humor.SEGREDO,
})
