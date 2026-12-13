"""Cenas de entrada: como ele chega na abertura do app (o sorteio de qual é `entradas.py`).

Cada entrada é um `Evento` fora do `CATALOGO` (o diretor nunca sorteia), registrada com
`@cena` no mesmo `CENAS` do `cenas.py`. O `Comportamento.abrir(id)` põe a cena para rodar e o
diretor espera ela acabar. Cada uma termina com ele no chão, visível e livre; a fala, quando
há, sai no fim (com o corpo já parado) e a cena espera ela acabar, como as outras.

Cancelada no meio (clique que pula, tela cheia, reunião), toda entrada termina limpa: no chão,
visível, sem fala e sem pose pela metade (`pular`). Quem cancelou decide o resto (a tela cheia
esconde de novo; o clique não vira cutucada).

Variação dentro da mesma entrada (regra 6 do plano): lugar, lado, pausas e olhares
sorteados; a fala é sorteada entre as do gatilho e nem sempre sai.

Python puro: só o roteiro. O Qt desenha o que o `Comportamento` devolve.
"""
from __future__ import annotations

import math

from .aderecos import AviaoGigante, BalaoFesta, RelogioPonto
from .cenas import LIVRO_MAOS, _ate, _olho_grande, _olhar_cursor, ate_chegar, ate_parar_de_falar, ate_pousar, cena as _cena, quadro, segundos
from .diretor import Evento as E
from .animacao import LENTA_S
from .rosto import CENTRO_X, EFEITO_DURACAO, QUADRO_U, Efeito, Humor, rosto_do_humor

# a fala de quando ele sai da caixa de cada ocasião (a da versão nova é a `atualizou`, pela
# `versao_nova`); a que não está aqui diz a `caixa` de sempre
FALA_DA_CAIXA = {"caixa_correio": "entrada_correio", "caixa_aniversario": "entrada_aniversario"}

EVENTOS: dict[str, E] = {
    "subir": E.ENTRADA_SUBIR,
    "acordar": E.ENTRADA_ACORDAR,
    "espiar": E.ENTRADA_ESPIAR,
    "descer": E.ENTRADA_DESCER,
    "rapida": E.ENTRADA_RAPIDA,
    "fininho": E.ENTRADA_FININHO,
    "tropecao": E.ENTRADA_TROPECAO,
    "aquecimento": E.ENTRADA_AQUECIMENTO,
    "varrendo": E.ENTRADA_VARRENDO,
    "pericia": E.ENTRADA_PERICIA,
    "lendo": E.ENTRADA_LENDO,
    "cobertor": E.ENTRADA_COBERTOR,
    "noite": E.ENTRADA_NOITE,
    "ponto": E.ENTRADA_PONTO,
    "skate": E.ENTRADA_SKATE,
    "pipa": E.ENTRADA_PIPA,
    "balao": E.ENTRADA_BALAO,
    "aviao": E.ENTRADA_AVIAO,
    "primeira_vez": E.ENTRADA_PRIMEIRA,         # o fim da primeira vez (não vem do sorteio)
}


CENAS_ENTRADA = frozenset(EVENTOS.values())


def pular(ator) -> None:
    """O fim limpo de qualquer entrada: no chão onde está, visível, calado, em pé."""
    m = ator.mundo
    if m.estado != "chao" or m.no_ar:
        m.colocar(m.x)
    m.parar()
    m.sumir(0.0, ja=True)
    ator.animador.abaixar(0.0)
    locutor = getattr(ator, "locutor", None)
    if locutor is not None:
        locutor.calar()


def cena(ev: E):
    """Registra a entrada no `CENAS`; cancelada no meio, ela acaba com o `pular`."""
    def registrar(f):
        def rodar(ator):
            terminou = False
            try:
                yield from f(ator)
                terminou = True
            finally:
                if not terminou:
                    pular(ator)
        rodar.__name__ = rodar.__qualname__ = f.__name__
        _cena(ev)(rodar)
        return f
    return registrar


def x_meio(ator) -> float:
    """Um x sorteado no terço do meio da área."""
    x0, larg = ator.area[0], ator.area[2]
    return x0 + larg * (1 + ator.rng.random()) / 3


def _talvez(ator, gatilho: str, em: int, vezes: int = 1):
    """`vezes` em `em`, a fala do gatilho; espera ela acabar. Depois de dias fora, a fala da
    entrada fica para o reencontro (o `Comportamento` diz no fim da entrada)."""
    if ator.reencontro_dias:
        return
    if ator.rng.randrange(em) < vezes and ator.dizer(gatilho):
        yield ate_parar_de_falar(10.0)


def _da_borda(ator, sentido: float | None = None) -> tuple[float, str, float]:
    """Põe ele escondido além de uma borda lateral (sorteada, se `sentido` é None). Devolve o
    sentido em que ele entra (+1: para a direita, vindo da esquerda), o nome do lado do
    `sumir` e o x da borda."""
    if sentido is None:
        sentido = ator.rng.choice((-1.0, 1.0))
    nome = "esquerda" if sentido > 0 else "direita"
    m = ator.mundo
    m.colocar(ator.area[0] if sentido > 0 else ator.area[0] + ator.area[2])
    m.sumir(1.0, nome, ja=True)
    return sentido, nome, m.x


def _entrar(ator, limite: float = 1.5):
    """Sai de trás da borda (o `sumir` lateral volta a 0)."""
    m = ator.mundo
    m.sumir(0.0)
    yield from _ate(ator, lambda: m.sumir_valor < 0.08, limite)


# ------------------------------------------------------------------ normais
@cena(E.ENTRADA_SUBIR)
def _subir(ator):
    """Sobe pela borda de baixo (o `_chegar("abrir")` de sempre), num x do terço do meio."""
    a, m, rng = ator.animador, ator.mundo, ator.rng
    m.colocar(x_meio(ator))
    m.sumir(1.0, "baixo", ja=True)
    try:
        yield segundos(rng.uniform(0.15, 0.5))
        a.olhar_para(rng.uniform(-0.5, 0.5), -0.3, 1.0)
        m.sumir(0.0)
        yield from _ate(ator, lambda: m.sumir_valor < 0.08, 2.0)
        a.pular()
        yield segundos(0.3)
    finally:
        m.sumir(0.0)
    yield from _talvez(ator, "abrir", 2)


@cena(E.ENTRADA_ACORDAR)
def _acordar(ator):
    """Já está no lugar, abaixado e dormindo; o LED acende, ele pisca devagar, se espreguiça e
    levanta."""
    a, m, rng = ator.animador, ator.mundo, ator.rng
    m.colocar(x_meio(ator))
    m.sumir(0.0, ja=True)
    dorme = rng.uniform(0.7, 1.3)
    a.abaixar(dorme + 1.6)
    ator.reagir(Humor.DORMINDO, dorme)
    yield segundos(dorme)
    a.acender_led(1.2)
    ator.reagir(Humor.SONOLENTO, 1.4)
    yield segundos(0.5)
    a.piscar_devagar()
    yield segundos(rng.uniform(0.8, 1.1))
    a.efeito(Efeito.ESTICAR)
    yield segundos(0.6)
    a.olhar_para(rng.choice((-0.6, 0.6)), -0.1, 0.8)
    yield segundos(0.3)
    yield from _talvez(ator, "entrada_acordar", 3)


@cena(E.ENTRADA_ESPIAR)
def _espiar(ator):
    """Espia da borda lateral (lado sorteado) e entra andando até um x sorteado."""
    a, m, rng, lado = ator.animador, ator.mundo, ator.rng, ator.lado
    sentido = rng.choice((-1.0, 1.0))                 # -1: vem da esquerda
    nome = "esquerda" if sentido < 0 else "direita"
    m.colocar(ator.area[0] if sentido < 0 else ator.area[0] + ator.area[2])
    borda = m.x
    m.sumir(1.0, nome, ja=True)
    try:
        yield segundos(rng.uniform(0.2, 0.5))
        m.sumir(rng.uniform(0.45, 0.6), nome)          # espia
        a.olhar_para(-sentido * 0.8, rng.uniform(-0.25, 0.15), 1.6)
        yield segundos(rng.uniform(0.6, 1.1))
        m.sumir(0.0)
        yield from _ate(ator, lambda: m.sumir_valor < 0.08, 1.5)
        m.andar_para(borda - sentido * rng.uniform(1.0, 2.2) * lado)
        a.olhar_para(-sentido, 0.0, 2.0)
        yield ate_chegar(5.0)
    finally:
        m.sumir(0.0)
        m.parar()


@cena(E.ENTRADA_DESCER)
def _descer(ator):
    """Desce de hélice do alto, devagar, e pousa."""
    a, m, rng, lado = ator.animador, ator.mundo, ator.rng, ator.lado
    x = x_meio(ator)
    m.colocar(x)
    m.sumir(0.0, ja=True)
    m.y = ator.area[1] - 1.2 * lado                    # começa fora, acima da borda de cima
    m.voar_para(x + rng.uniform(-1.5, 1.5) * lado, ator.area[1] + ator.area[3])
    try:
        a.olhar_para(rng.uniform(-0.3, 0.3), 0.8, 3.0)   # olha onde vai pousar
        yield ate_pousar(8.0)
        yield segundos(0.3)
    finally:
        m.encerrar_voo()
    yield from _talvez(ator, "entrada_descer", 3)


# ------------------------------------------------------------------ especiais, lote 1
@cena(E.ENTRADA_FININHO)
def _fininho(ator):
    """Entra pela lateral na ponta dos pés (devagar, abaixado), olha para os dois lados, se
    ajeita e fica parado como se sempre estivesse ali. Pensa, 2 em 3."""
    a, m, rng, lado = ator.animador, ator.mundo, ator.rng, ator.lado
    sentido, _nome, borda = _da_borda(ator)
    try:
        yield segundos(rng.uniform(0.2, 0.6))
        a.abaixar(30.0)                                # corpo baixo o caminho todo
        a.olhar_para(sentido, 0.0, 1.0)
        yield from _entrar(ator)
        m.andar_para(borda + sentido * rng.uniform(1.4, 2.0) * lado, devagar=True)
        t0 = ator.agora
        while not m.chegou and ator.agora - t0 < 9.0:   # olha para trás de vez em quando
            a.olhar_para(-sentido if int((ator.agora - t0) / 1.3) % 2 else sentido, 0.0, 0.4)
            yield quadro()
        m.parar()
        for s in (-1.0, 1.0) if rng.randrange(2) else (1.0, -1.0):
            a.olhar_para(s, 0.0, 0.6)
            yield segundos(0.55)
        a.abaixar(0.0)                                 # se ajeita: em pé, cara de quem sempre esteve
        a.olhar_para(0.0, 0.0, 1.0)
        yield segundos(0.5)
    finally:
        a.abaixar(0.0)
        m.sumir(0.0)
        m.parar()
    yield from _talvez(ator, "entrada_fininho", 3, 2)


TROPECO_GIRO = 6.0          # rad/s: o tropeço gira para a frente (cai de lado, às vezes de ponta-cabeça)
TROPECO_DEITADO_S = 0.8     # caído, tonto, antes de levantar


@cena(E.ENTRADA_TROPECAO)
def _tropecao(ator):
    """Entra andando normal pela lateral, tropeça e cai girando para a frente (o giro no
    próprio eixo: bate, rola e para deitado, olhos tontos), levanta e olha para o cursor:
    "não viu nada". Se rolar e parar em pé, só fica tonto um instante."""
    a, m, rng, lado = ator.animador, ator.mundo, ator.rng, ator.lado
    sentido, _nome, borda = _da_borda(ator)
    try:
        yield segundos(rng.uniform(0.2, 0.5))
        a.olhar_para(sentido, 0.0, 3.0)
        yield from _entrar(ator)
        m.andar_para(borda + sentido * 4 * lado)
        alvo = borda + sentido * rng.uniform(1.1, 1.8) * lado
        yield from _ate(ator, lambda: abs(m.x - borda) >= abs(alvo - borda), 4.0)
        m.parar()
        m.tombar(sentido * 130 * ator.k, -260 * ator.k, sentido * TROPECO_GIRO)   # o pé enganchou
        a.efeito(Efeito.SUSTO)
        yield from _ate(ator, lambda: m.deitado or m.estado == "chao", 4.0)
        m.levantar_em(TROPECO_DEITADO_S)                  # deitado, tonto (a cara é do tombo)
        ator.reagir(Humor.ERRO, TROPECO_DEITADO_S)
        yield from _ate(ator, lambda: m.estado == "chao", 3.0)
        ator.reagir(Humor.ATENTO, 2.5)
        _olhar_cursor(ator, 2.0)
        yield segundos(0.3)
    finally:
        m.sumir(0.0)
        m.parar()
    yield from _talvez(ator, "entrada_tropecao", 3, 2)


@cena(E.ENTRADA_AQUECIMENTO)
def _aquecimento(ator):
    """Sobe pela borda de baixo, alonga (estica, braços para cima, para cada lado), sacode os
    braços como quem vai pegar no pesado e senta. A fala, se sair, só com ele sentado."""
    a, m, rng = ator.animador, ator.mundo, ator.rng
    m.colocar(x_meio(ator))
    m.sumir(1.0, "baixo", ja=True)
    try:
        yield segundos(rng.uniform(0.15, 0.4))
        m.sumir(0.0)
        yield from _ate(ator, lambda: m.sumir_valor < 0.08, 2.0)
        yield segundos(0.3)
        a.efeito(Efeito.ESTICAR)                          # o _espreguicar
        yield segundos(0.6)
        a.maos_cena((5.0, 6.0), (21.0, 6.0))             # braços para cima
        a.olhar_para(0.0, -0.8, 1.0)
        yield segundos(0.7)
        lados = (-1.0, 1.0) if rng.randrange(2) else (1.0, -1.0)
        for s in lados:                                   # para um lado, para o outro
            alto, baixo = (21.0, 5.5), (6.0, 21.5)
            a.maos_cena(baixo if s > 0 else alto, alto if s > 0 else baixo)
            a.olhar_para(-s * 0.7, -0.4, 0.7)
            yield segundos(0.6)
        t0 = ator.agora
        while ator.agora - t0 < rng.uniform(0.9, 1.3):  # sacode os braços
            f = math.sin((ator.agora - t0) * 22.0)
            a.maos_cena((3.0, 20.5 + 1.6 * f), (23.0, 20.5 - 1.6 * f))
            yield quadro()
        a.maos_cena(None, None)
        a.olhar_para(0.0, 0.0, 0.5)
        yield segundos(0.4)
        a.abaixar(12.0)                                   # senta
        yield segundos(0.6)
        if rng.randrange(3) < 2 and ator.dizer("entrada_aquecimento"):
            yield ate_parar_de_falar(10.0)
        else:
            yield segundos(0.8)
    finally:
        a.maos_cena(None, None)
        a.abaixar(0.0)
        m.sumir(0.0)


def _falando(ator) -> bool:
    return ator.locutor.ativo


@cena(E.ENTRADA_VARRENDO)
def _varrendo(ator):
    """Entra do canto varrendo (a vassoura da cena `_vassoura`), varre uns passos, para, olha
    para o cursor, volta a varrer e pensa. A vassoura some com um pop no fim."""
    a, m, rng, lado = ator.animador, ator.mundo, ator.rng, ator.lado
    sentido, _nome, borda = _da_borda(ator)
    est = ator.segurar("vassoura", "dir", ja=True, po=0.0, varre=0.0)
    a.maos_cena(None, (22.0, 16.2))

    def varrer(t0):
        est["varre"] = 0.32 * math.sin((ator.agora - t0) * 8.0)
    try:
        yield segundos(rng.uniform(0.2, 0.4))
        a.olhar_para(sentido * 0.3, 0.7, 12.0)
        m.sumir(0.0)
        m.andar_para(borda + sentido * rng.uniform(2.0, 3.0) * lado)
        est["po"] = 1.0
        t0 = ator.agora
        while not m.chegou and ator.agora - t0 < 6.0:
            varrer(t0)
            yield quadro()
        m.parar()
        est["po"], est["varre"] = 0.0, 0.0
        _olhar_cursor(ator, 1.2)
        yield segundos(rng.uniform(0.9, 1.3))
        a.olhar_para(sentido * 0.3, 0.7, 12.0)
        est["po"] = 1.0
        pensou = rng.randrange(3) < 2 and ator.dizer("entrada_varrendo")
        t0 = ator.agora
        while ator.agora - t0 < 10.0 and (ator.agora - t0 < 1.2 or (pensou and _falando(ator))):
            varrer(t0)
            yield quadro()
        est["po"], est["varre"] = 0.0, 0.0
        ator.guardar()
        a.maos_cena(None, None)
        yield segundos(0.4)
    finally:
        m.sumir(0.0)
        m.parar()


@cena(E.ENTRADA_PERICIA)
def _pericia(ator):
    """Entra examinando o chão com a lupa (a da cena `_lupa`), devagar, parando para olhar, e
    pensa. Brinca de detetive: não afirma que leu nada."""
    a, m, rng, lado = ator.animador, ator.mundo, ator.rng, ator.lado
    sentido, _nome, borda = _da_borda(ator)
    ator.segurar("lupa", "dir", ja=True)
    a.maos_cena(None, (23.4, 21.3))
    a.ajuste = _olho_grande
    try:
        yield segundos(rng.uniform(0.2, 0.5))
        a.olhar_para(sentido * 0.3, 0.8, 3.0)
        yield from _entrar(ator)
        for _ in range(rng.choice((2, 3))):
            m.andar_para(m.x + sentido * rng.uniform(0.6, 1.0) * lado, devagar=True)
            yield ate_chegar(5.0)
            for dx in (-0.4, 0.4) if rng.randrange(2) else (0.4, -0.4):
                a.olhar_para(dx, rng.uniform(0.6, 0.9), 0.7)
                yield segundos(rng.uniform(0.45, 0.7))
        yield from _talvez(ator, "entrada_pericia", 3, 2)
        a.ajuste = None
        ator.guardar()
        a.maos_cena(None, None)
        yield segundos(0.4)
    finally:
        a.ajuste = None
        m.sumir(0.0)
        m.parar()


LIVRO_NA_CARA = ((6.6, 16.6), (19.4, 16.6))      # o livro na frente do visor: não vê o caminho


@cena(E.ENTRADA_LENDO)
def _lendo(ator):
    """Sobe perto de uma borda lateral (sorteada) lendo, com o livro na frente do rosto, anda
    até bater na borda, abaixa o livro, olha em volta, vira e continua lendo uns passos;
    guarda o livro. Às vezes um pensamento curto."""
    a, m, rng, lado = ator.animador, ator.mundo, ator.rng, ator.lado
    sentido = rng.choice((-1.0, 1.0))                  # para onde ele anda (e bate)
    lo, hi = m.limites_x()
    parede = hi if sentido > 0 else lo
    m.colocar(parede - sentido * rng.uniform(1.8, 2.6) * lado)
    m.sumir(1.0, "baixo", ja=True)
    est = ator.segurar("livro", "ambas", ja=True, pagina=0.0)
    a.maos_cena(*LIVRO_NA_CARA)

    def ler(t0):
        f = math.fmod(ator.agora - t0, 1.0)
        a.olhar_para(-0.55 if f < 0.2 else 0.55, 0.3, 0.3)
    try:
        yield segundos(rng.uniform(0.15, 0.4))
        m.sumir(0.0)
        yield from _ate(ator, lambda: m.sumir_valor < 0.08, 2.0)
        m.andar_para(parede + sentido * lado)          # vai até onde dá: a borda
        t0 = ator.agora
        while not m.chegou and ator.agora - t0 < 7.0:
            ler(t0)
            yield quadro()
        m.parar()
        a.efeito(Efeito.SUSTO)                         # bateu
        ator.reagir(Humor.SURPRESO, 0.8)
        a.maos_cena(*LIVRO_MAOS)                       # abaixa o livro
        yield segundos(0.5)
        for s in (sentido, -sentido):                  # olha em volta
            a.olhar_para(s * 0.8, -0.1, 0.7)
            yield segundos(0.6)
        a.maos_cena(*LIVRO_NA_CARA)
        m.andar_para(m.x - sentido * rng.uniform(1.0, 1.6) * lado)
        t0 = ator.agora
        while not m.chegou and ator.agora - t0 < 5.0:
            ler(t0)
            yield quadro()
        m.parar()
        if rng.randrange(2) and ator.dizer("entrada_lendo"):
            yield ate_parar_de_falar(10.0)
        est["aberto"] = False
        a.maos_cena(*LIVRO_MAOS)
        yield segundos(0.3)
        ator.guardar()
        a.maos_cena(None, None)
        yield segundos(0.3)
    finally:
        m.sumir(0.0)
        m.parar()


MAO_COBERTOR = (21.6, 21.0)      # a mesma do desenho (desenho_aderecos.MAO_COBERTOR)


@cena(E.ENTRADA_COBERTOR)
def _cobertor(ator):
    """Só de manhã. Enrolado no cobertor, com o café, cara de sono: sai do canto (lado sorteado)
    ou desce de hélice (sorteio), para, olha para o cursor e diz que só está passando; segue e
    some pela borda de baixo. Volta logo, sem cobertor e sem café, espiando da lateral."""
    a, m, rng, lado = ator.animador, ator.mundo, ator.rng, ator.lado
    a.maos_cena(None, MAO_COBERTOR)
    try:
        if rng.randrange(2):                           # do canto
            sentido, _nome, borda = _da_borda(ator)
            ator.segurar("cobertor", "dir", ja=True, cafe=True)
            ator.reagir(Humor.SONOLENTO, 12.0)
            yield segundos(rng.uniform(0.3, 0.5))
            a.olhar_para(sentido, 0.1, 6.0)
            yield from _entrar(ator)
            m.andar_para(borda + sentido * rng.uniform(2.2, 3.0) * lado)
            yield ate_chegar(6.0)
        else:                                          # de hélice, do alto
            sentido = rng.choice((-1.0, 1.0))
            x = x_meio(ator)
            m.colocar(x)
            m.sumir(0.0, ja=True)
            m.y = ator.area[1] - 1.2 * lado
            ator.segurar("cobertor", "dir", ja=True, cafe=True)
            ator.reagir(Humor.SONOLENTO, 12.0)
            m.voar_para(x + rng.uniform(-1.0, 1.0) * lado, ator.area[1] + ator.area[3])
            a.olhar_para(0.0, 0.8, 6.0)
            yield ate_pousar(8.0)
            m.encerrar_voo()
        m.parar()
        _olhar_cursor(ator, 4.0)
        yield segundos(0.5)
        if rng.randrange(3) < 2 and ator.dizer("entrada_cobertor"):   # ele está mesmo só passando
            yield ate_parar_de_falar(10.0)
        else:
            yield segundos(1.0)
        a.olhar_para(sentido, 0.2, 3.0)
        m.andar_para(m.x + sentido * 1.5 * lado)
        m.sumir(1.0, "baixo")                          # segue e desce pela borda de baixo
        yield from _ate(ator, lambda: m.sumido, 3.0)
        m.parar()
        ator.largar()                                  # escondido: tira sem pop
        a.maos_cena(None, None)
        ator.reagir(Humor.NORMAL, 0.1)
        yield segundos(rng.uniform(0.6, 1.2))
    finally:
        m.encerrar_voo()
        m.sumir(0.0)
        m.parar()
    yield from _espiar(ator)


@cena(E.ENTRADA_NOITE)
def _noite(ator):
    """Noite ou madrugada: entra devagar pela lateral com a caneca, boceja, senta. Às vezes
    comenta o turno (sem "você ainda aqui": pode ser a primeira abertura da noite)."""
    a, m, rng, lado = ator.animador, ator.mundo, ator.rng, ator.lado
    sentido, _nome, borda = _da_borda(ator)
    ator.segurar("cafe", "dir", ja=True)
    a.maos_cena(None, (25.0, 20.5))
    try:
        yield segundos(rng.uniform(0.3, 0.6))
        a.olhar_para(sentido, 0.2, 8.0)
        ator.reagir(Humor.SONOLENTO, 10.0)
        yield from _entrar(ator)
        m.andar_para(borda + sentido * rng.uniform(1.2, 1.6) * lado, devagar=True)
        yield ate_chegar(8.0)
        m.parar()
        a.efeito(Efeito.BOCEJO)
        yield segundos(1.7)
        a.abaixar(30.0)                                # senta
        a.olhar_para(0.0, 0.1, 2.0)
        yield segundos(0.6)
        yield from _talvez(ator, "entrada_noite", 3, 2)
        yield segundos(0.4)
        ator.guardar()
        a.maos_cena(None, None)
        yield segundos(0.4)
    finally:
        a.abaixar(0.0)
        m.sumir(0.0)
        m.parar()


PONTO_MAO_U = 14.6        # do centro dele até a fenda do relógio (a mão estendida), em u
PONTO_FENDA_Y = 25.0 - (RelogioPonto.MEIA_H - RelogioPonto.FENDA_Y)   # a altura da fenda no quadro dele


def _mao_estendida(sentido: float, y: float) -> tuple:
    """`maos_cena` com a mão do lado `sentido` estendida até (CENTRO + PONTO_MAO_U, y)."""
    ponto = (CENTRO_X + sentido * PONTO_MAO_U, y)
    return (None, ponto) if sentido > 0 else (ponto, None)


@cena(E.ENTRADA_PONTO)
def _ponto(ator):
    """Só de manhã. Um relógio de ponto aparece no chão perto de um canto (pop); ele entra
    por aquele lado, para diante dele, tira o cartão, enfia, *tec* (o relógio dá um tranco),
    guarda o cartão e o relógio some. 1 em 2, a fala, orgulhoso."""
    a, m, rng, lado = ator.animador, ator.mundo, ator.rng, ator.lado
    u = lado / QUADRO_U
    sentido, _nome, borda = _da_borda(ator)
    lo, hi = m.limites_x()
    parada = borda + sentido * rng.uniform(1.6, 2.4) * lado
    parada = min(max(parada, lo + 0.6 * lado), hi - 0.6 * lado)
    centro = parada + sentido * (PONTO_MAO_U - RelogioPonto.FENDA_X) * u     # a fenda fica do lado dele
    relogio = RelogioPonto(centro, ator.area[1] + ator.area[3], u, ator.k, lado=sentido)
    ident = None
    qual = "dir" if sentido > 0 else "esq"
    try:
        yield segundos(rng.uniform(0.2, 0.4))
        ident = ator.soltar(relogio)                   # aparece com pop
        yield segundos(0.5)
        a.olhar_para(sentido, 0.3, 8.0)
        yield from _entrar(ator)
        m.andar_para(parada)
        yield ate_chegar(8.0)
        m.parar()
        a.olhar_para(sentido * 0.7, 0.4, 4.0)
        yield segundos(0.3)
        ator.segurar("cartao", qual)                   # tira o cartão
        a.maos_cena(*_mao_estendida(sentido * 0.7, 15.0))
        yield segundos(0.5)
        a.maos_cena(*_mao_estendida(sentido, PONTO_FENDA_Y - 4.0))   # leva até a fenda...
        yield segundos(0.4)
        a.maos_cena(*_mao_estendida(sentido, PONTO_FENDA_Y))         # ...e enfia
        yield segundos(0.3)
        relogio.bater()                                # tec
        a.efeito(Efeito.SUSTO)
        yield segundos(0.5)
        a.maos_cena(*_mao_estendida(sentido * 0.7, 16.0))
        yield segundos(0.3)
        ator.guardar()                                 # pop
        a.maos_cena(None, None)
        a.olhar_para(0.0, 0.1, 3.0)
        yield segundos(0.3)
        if rng.randrange(2) and ator.dizer("entrada_ponto"):
            yield ate_parar_de_falar(10.0)
        ator.sumir_solto(ident)
        ident = None
        yield segundos(0.5)
    finally:
        if ident is not None:
            ator.sumir_solto(ident)
        m.sumir(0.0)
        m.parar()


MAO_SKATE_CAFE = (22.4, 18.6)    # a mesma do desenho (desenho_aderecos.MAO_SKATE_CAFE)


@cena(E.ENTRADA_SKATE)
def _skate_entrada(ator):
    """Só de manhã. Entra de skate (o da cena, não o da pessoa) pela lateral, rápido, com o
    café na mão; derrapa para frear (a tábua inclina, o café balança sem derramar), desce e o
    skate some com um pop. Fica com o café para a fala e guarda depois."""
    a, m, rng, lado = ator.animador, ator.mundo, ator.rng, ator.lado
    sentido, _nome, borda = _da_borda(ator)
    m.altura_extra = ator.altura_skate
    m.colocar(m.x)
    est = ator.segurar("skate_cafe", "pes", ja=True, rodas=0.0)
    a.maos_cena(None, MAO_SKATE_CAFE)
    u = lado / QUADRO_U
    try:
        yield segundos(rng.uniform(0.2, 0.4))
        ator.reagir(Humor.ANIMADO, 6.0)
        a.olhar_para(sentido * 0.7, 0.15, 6.0)
        m.sumir(0.0)
        m.andar_para(borda + sentido * rng.uniform(3.0, 4.5) * lado, rapido=True)
        ultimo, t0 = ator.agora, ator.agora
        while not m.chegou and ator.agora - t0 < 6.0:
            est["rodas"] = est.get("rodas", 0.0) + m.vx * (ator.agora - ultimo) / (0.9 * u)
            ultimo = ator.agora
            yield quadro()
        m.parar()
        t0 = ator.agora                                # derrapa
        a.efeito(Efeito.SUSTO)
        while ator.agora - t0 < 0.8:
            d = ator.agora - t0
            est["inclina"] = -0.16 * sentido * math.exp(-d * 5.0)
            est["cafe_inclina"] = 0.45 * math.sin(d * 16.0) * math.exp(-d * 4.0)
            yield quadro()
        est["inclina"] = est["cafe_inclina"] = 0.0
        yield segundos(0.3)
        m.altura_extra = 0.0                           # desce...
        m.saltar(sentido * 30.0 * ator.k, -160.0 * ator.k)
        ator.segurar("cafe", "dir", ja=True)           # ...o skate some, o café fica
        a.maos_cena(None, (25.0, 20.5))
        yield ate_pousar(2.0)
        a.olhar_para(0.0, 0.1, 3.0)
        yield from _talvez(ator, "entrada_skate", 3, 2)
        yield segundos(0.3)
        ator.guardar()
        a.maos_cena(None, None)
        yield segundos(0.3)
    finally:
        m.altura_extra = 0.0
        if m.estado == "chao":
            m.colocar(m.x)
        m.sumir(0.0)
        m.parar()


def _descer_do_alto(ator, x: float, dura: float, balanca: float, quando=None):
    """Desce do alto da área até o chão em `dura` s, sem hélice: o chão dele (`altura_extra`)
    baixa aos poucos, com um balanço de lado de `balanca` lados. `quando(f, s)` roda a cada
    quadro (f: 0..1 da descida; s: o seno do balanço)."""
    m, lado = ator.mundo, ator.lado
    alto0 = ator.area[3] + 0.3 * lado                 # começa com os pés acima da borda de cima
    m.sumir(0.0, ja=True)                             # lá em cima ninguém vê: aparece já
    t0 = ator.agora
    while True:
        f = min(1.0, (ator.agora - t0) / dura)
        s = math.sin((ator.agora - t0) * 2.0)
        m.altura_extra = alto0 * (1.0 - f) ** 1.15
        m.colocar(x + s * balanca * lado * (1.0 - 0.7 * f))
        if quando is not None:
            quando(f, s)
        if f >= 1.0:
            break
        yield quadro()
    m.altura_extra = 0.0
    m.colocar(m.x)


@cena(E.ENTRADA_PIPA)
def _pipa_entrada(ator):
    """De manhã ou à tarde. Desce pendurado numa pipa grande, balançando, com sono; pousa de
    cara no chão (cara de erro rápida), levanta e a pipa some."""
    a, m, rng = ator.animador, ator.mundo, ator.rng
    x = x_meio(ator)
    est = ator.segurar("pipa_grande", "ambas", ja=True, t=0.0)
    a.maos_cena((10.5, 1.5), (15.5, 1.5))
    ator.reagir(Humor.SONOLENTO, 12.0)
    a.olhar_para(0.0, 0.8, 10.0)

    def balanco(f, s):
        est["inclina"] = -0.22 * s
        est["t"] = ator.agora
    try:
        yield from _descer_do_alto(ator, x, rng.uniform(5.0, 6.5), 0.6, balanco)
        est["inclina"] = 0.0
        a.efeito(Efeito.SUSTO)                         # de cara no chão
        a.abaixar(0.9)
        ator.reagir(Humor.ERRO, 0.8)
        yield segundos(0.9)
        ator.guardar()                                 # a pipa some
        a.maos_cena(None, None)
        a.abaixar(0.0)
        a.pular()
        yield segundos(0.5)
        ator.reagir(Humor.NORMAL, 0.1)
        a.olhar_para(0.0, 0.1, 3.0)
        yield from _talvez(ator, "entrada_pipa", 3, 2)
    finally:
        a.abaixar(0.0)
        m.altura_extra = 0.0
        m.colocar(m.x)
        m.parar()


BALAO_MAO = (17.6, 2.5)          # a mão de cima, com o barbante


@cena(E.ENTRADA_BALAO)
def _balao_entrada(ator):
    """Desce devagar segurando o balão de festa pelo barbante; pousa, solta, e o balão sobe e
    some pelo alto. Às vezes um pensamento olhando o balão ir."""
    a, m, rng, lado = ator.animador, ator.mundo, ator.rng, ator.lado
    x = x_meio(ator)
    est = ator.segurar("balao_fio", "dir", ja=True, t=0.0)
    a.maos_cena(None, BALAO_MAO)
    a.olhar_para(0.0, 0.8, 10.0)
    ident = None

    def balanco(f, s):
        est["inclina"] = -0.12 * s
        est["t"] = ator.agora
    try:
        yield from _descer_do_alto(ator, x, rng.uniform(6.0, 7.5), 0.35, balanco)
        yield segundos(0.5)
        gx, gy = ator.ponto_da_mao("dir")
        u = lado / QUADRO_U
        balao = BalaoFesta(gx, gy - (3.4 * 1.15 + 0.7 + 5.0) * u, u, ator.k)
        ator.largar()                                  # solta: o mesmo balão segue sozinho
        ident = ator.soltar(balao)
        a.maos_cena(None, None)
        t0 = ator.agora
        pensou = rng.randrange(2) and ator.dizer("entrada_balao")
        while ator.agora - t0 < 2.2 or (pensou and ator.locutor.ativo and ator.agora - t0 < 10.0):
            ator.olhar_ponto(balao.x, balao.y, 0.3)
            yield quadro()
        ator.sumir_solto(ident)                        # some pelo alto
        ident = None
        a.olhar_para(0.0, 0.1, 2.0)
        yield segundos(0.5)
    finally:
        if ident is not None:
            ator.sumir_solto(ident)
        m.altura_extra = 0.0
        m.colocar(m.x)
        m.parar()


AVIAO_MONITOR_S = 3.0      # quanto o avião leva para cruzar um monitor
AVIAO_FORA_L = 2.0         # de onde ele vem e até onde vai, além da borda (em lados)


def _no_assento(m, x_v: float, lado: float) -> None:
    """Põe ele no x `x_v` do avião. O mundo não deixa passar do limite da área: o que passa
    vira um `sumir` lateral (o desenho sai pela borda, cortado nela)."""
    lo, hi = m.limites_x()
    x = min(max(x_v, lo), hi)
    m.colocar(x)
    d = x_v - x
    if d < 0:
        m.sumir(min(1.0, -d / lado), "esquerda", ja=True)
    elif d > 0:
        m.sumir(min(1.0, d / lado), "direita", ja=True)
    else:
        m.sumir(0.0, ja=True)


@cena(E.ENTRADA_AVIAO)
def _aviao_gigante(ator):
    """Atravessa a área de borda a borda sentado num avião de papel gigante (~3 s por monitor;
    com monitores lado a lado, começa no da ponta e passa por todos). No último o avião desce;
    perto do chão ele pula fora e o avião segue e sai pela borda. Às vezes pensa, sem grito."""
    a, m, rng, lado = ator.animador, ator.mundo, ator.rng, ator.lado
    u = lado / QUADRO_U
    sentido = rng.choice((-1.0, 1.0))
    ida = "direita" if sentido > 0 else "esquerda"
    volta = "esquerda" if sentido > 0 else "direita"
    for _ in range(8):                                 # escondido: vai para o monitor da ponta
        s = [v for v in m.saidas() if v[0] == volta]
        if not s:
            break
        m.definir_area(s[0][1], s[0][2])
    ax, ay, aw, ah = m.area
    y_voo = ay + 0.5 * ah
    x_v = ax - AVIAO_FORA_L * lado if sentido > 0 else ax + aw + AVIAO_FORA_L * lado
    aviao = AviaoGigante(x_v, y_voo, u, ator.k, sentido)
    ident = ator.soltar(aviao)
    ator.reagir(Humor.ENCANTADO, 30.0)
    a.olhar_para(sentido * 0.6, 0.0, 30.0)
    t0 = ant = ator.agora
    desceu, pensou, falou = False, False, False
    try:
        while ator.agora - t0 < 30.0:
            dt, ant = ator.agora - ant, ator.agora
            ax, ay, aw, ah = m.area
            x_v += sentido * aw / AVIAO_MONITOR_S * dt       # ~3 s por monitor, cada um com a sua largura
            chao = ay + ah
            fim = ax + aw if sentido > 0 else ax
            seguintes = [v for v in m.saidas() if v[0] == ida]
            if not desceu and seguintes and (x_v - fim) * sentido > 0:
                m.definir_area(seguintes[0][1], seguintes[0][2])   # passou para o vizinho
                continue
            ultimo = not seguintes
            andou = ((x_v - ax) if sentido > 0 else (ax + aw - x_v)) / aw
            g = min(1.0, max(0.0, (andou - 0.1) / 0.5)) if ultimo else 0.0
            g = g * g * (3 - 2 * g)
            alvo = min(max(y_voo, ay + 1.5 * lado), chao - 0.6 * lado)
            y = alvo + (chao - 0.35 * lado - alvo) * g
            aviao.x, aviao.y = x_v, y
            aviao.inclina = 0.12 if 0.0 < g < 1.0 else 0.0
            if not desceu:
                m.altura_extra = max(0.0, chao - y)
                _no_assento(m, x_v, lado)
                if g >= 1.0:                           # perto do chão: pula fora
                    desceu = True
                    m.altura_extra = 0.0
                    m.colocar(m.x)
                    m.sumir(0.0, ja=True)
                    m.saltar(sentido * 60.0 * ator.k, -240.0 * ator.k)
                    ator.reagir(Humor.FELIZ, 1.5)
                elif not pensou and m.sumir_valor == 0.0 and ator.agora - t0 > 1.2:
                    pensou = True
                    falou = bool(rng.randrange(2)) and ator.dizer("entrada_aviao")
            if desceu and (x_v - fim) * sentido > AVIAO_FORA_L * lado:
                break
            yield quadro()
        ator.sumir_solto(ident)
        ident = None
        yield ate_pousar(2.0)
        a.olhar_para(0.0, 0.1, 2.0)
        if falou:
            yield ate_parar_de_falar(8.0)
        yield segundos(0.3)
    finally:
        if ident is not None:
            ator.sumir_solto(ident)
        m.altura_extra = 0.0
        if m.estado == "chao":
            m.colocar(m.x)
        m.sumir(0.0)
        m.parar()


# A primeira vez: ele acorda devagar (sem rodinha: não está carregando nada, está acordando)
ACORDA_LED_S = 0.8            # só o LED acende; o visor ainda apagado
ACORDA_ABRE_S = 1.3           # os olhos abrem até a metade e as antenas sobem um pouco
ACORDA_GROGUE = (0.42, 0.38)  # (olhos, antenas) meio acordado: 0 fechado/caído, 1 aberto/em pé
ACORDA_COCHILO = 0.22         # as antenas caem um pouco de volta na piscada lenta
ACORDA_ATRASO_S = 0.3         # a antena direita vai atrás da esquerda
ACORDA_BOCEJO = (0.6, 0.7)    # (olhos, antenas) no fim do bocejo
ACORDA_DESPERTA_S = 0.35      # abre de vez e as antenas ficam em pé
OLHA_EM_VOLTA = ((0.95, -0.15, 1.0), (-0.95, -0.25, 1.0), (0.25, -0.95, 0.9))  # (x, y, s): lado, outro lado, alto
ANTENA_SENSOR = 45.0          # empurrão nas antenas a cada olhada (graus/s): sensores ligados


def _suave(f: float) -> float:
    f = min(1.0, max(0.0, f))
    return f * f * (3 - 2 * f)


def _acordando(est: dict):
    """Ajuste do rosto enquanto ele acorda: `olhos` 0 (fechados) a 1, `antena_e`/`antena_d` 0
    (caídas como desligado) a 1 (onde o humor manda). Com tudo em 1 não muda nada."""
    caida = rosto_do_humor(Humor.DESLIGADO).queda_e

    def ajuste(r) -> None:
        fechado = 1.0 - est["olhos"]
        for o in r.olhos:
            o.palp_cima = max(o.palp_cima, fechado)
            o.palp_baixo = max(o.palp_baixo, 0.2 * fechado)
        r.queda_e += (caida - r.queda_e) * (1.0 - est["antena_e"])
        r.queda_d += (caida - r.queda_d) * (1.0 - est["antena_d"])
        r.sy *= 1.0 - 0.04 * (1.0 - min(est["antena_e"], est["antena_d"]))
    return ajuste


def _levar(ator, est: dict, olhos: float, antenas: float, dur: float):
    """Leva olhos e antenas até os valores em `dur` s, a direita atrasada."""
    de = dict(est)
    atraso = min(ACORDA_ATRASO_S, 0.5 * dur)
    t0 = ator.agora
    while True:
        t = ator.agora - t0
        g, gd = _suave(t / dur), _suave((t - atraso) / dur)
        est["olhos"] = de["olhos"] + (olhos - de["olhos"]) * g
        est["antena_e"] = de["antena_e"] + (antenas - de["antena_e"]) * g
        est["antena_d"] = de["antena_d"] + (antenas - de["antena_d"]) * gd
        if gd >= 1.0:
            return
        yield quadro()


@cena(E.ENTRADA_PRIMEIRA)
def _primeira(ator):
    """O fim da primeira vez: o painel recolheu para dentro da cabeça e ele acorda devagar, ali
    no chão onde a caixa o deixou. O LED acende com o visor ainda apagado; os olhos abrem pela
    metade e as antenas sobem tortas; quase cochila de novo (piscada lenta), boceja se
    espreguiçando e desperta de vez. Aí acena feliz para a pessoa (`primeira_oi`), olha o lugar
    em volta, atento, com as antenas de sensor, e comenta (`primeira_olhou`)."""
    a, rng = ator.animador, ator.rng
    est = {"olhos": 0.0, "antena_e": 0.0, "antena_d": 0.0}
    ator.reagir(Humor.DESLIGADO, ACORDA_LED_S)        # antes do primeiro quadro: nada de olho aceso
    a.ajuste = _acordando(est)
    try:
        yield ate_pousar(4.0)
        a.acender_led(2 * ACORDA_LED_S)               # sobe devagar e assenta no LED de sempre
        yield segundos(ACORDA_LED_S)
        acordando = ACORDA_ABRE_S + sum(LENTA_S) + EFEITO_DURACAO[Efeito.BOCEJO] + ACORDA_DESPERTA_S + 1.0
        ator.reagir(Humor.NORMAL, acordando)          # a cara de sempre, por baixo das pálpebras
        a.olhar_para(0.0, 0.45, acordando)            # grogue: olha para baixo
        yield from _levar(ator, est, *ACORDA_GROGUE, ACORDA_ABRE_S)
        a.piscar_devagar()                            # quase dorme de novo
        yield from _levar(ator, est, ACORDA_GROGUE[0], ACORDA_COCHILO, LENTA_S[0] + LENTA_S[1])
        yield segundos(LENTA_S[2])
        a.efeito(Efeito.BOCEJO)                       # boceja se espreguiçando
        a.maos_cena((5.0, 6.0), (21.0, 6.0))
        yield from _levar(ator, est, *ACORDA_BOCEJO, EFEITO_DURACAO[Efeito.BOCEJO])
        a.maos_cena(None, None)
        a.efeito(Efeito.ESTICAR)                      # desperta de vez
        yield from _levar(ator, est, 1.0, 1.0, ACORDA_DESPERTA_S)
        a.ajuste = None
        a.olhar_para(0.0, 0.0, 0.6)
        yield segundos(0.5)

        _olhar_cursor(ator, 2.5)                      # oi: para a pessoa, feliz, acenando
        ator.expressao("acenando")
        ator.reagir(Humor.FELIZ, 2.5)
        if ator.dizer("primeira_oi"):
            yield ate_parar_de_falar(6.0)
        else:
            yield segundos(1.5)

        lado = rng.choice((-1.0, 1.0))                # olha o lugar em volta: atento, antenas de sensor
        ator.reagir(Humor.ATENTO, sum(s for _x, _y, s in OLHA_EM_VOLTA) + 0.3)
        for x, y, s in OLHA_EM_VOLTA:
            a.olhar_para(lado * x, y, s)
            a.girar_antenas(-lado * x * ANTENA_SENSOR)
            a.acender_led(0.5)
            yield segundos(s)
        yield segundos(0.3)
        ator.reagir(Humor.NORMAL, 0.1)                # comenta com a cara de sempre
        if ator.direcao_cursor() is None:
            a.olhar_para(0.0, 0.0, 3.0)
        else:
            _olhar_cursor(ator, 3.0)
        if ator.dizer("primeira_olhou"):
            yield ate_parar_de_falar(10.0)
    finally:
        a.ajuste = None
        a.maos_cena(None, None)


@cena(E.ENTRADA_RAPIDA)
def _rapida(ator):
    """Reabriu há pouco: aparece no lugar com uma piscada, sem fala."""
    a, m = ator.animador, ator.mundo
    m.colocar(x_meio(ator))
    m.sumir(0.0, ja=True)
    a.acender_led(0.6)
    a.piscar_devagar()
    yield segundos(0.8)
