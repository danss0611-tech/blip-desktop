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

from .cenas import _ate, ate_chegar, ate_parar_de_falar, ate_pousar, cena as _cena, segundos
from .diretor import Evento as E
from .rosto import Efeito, Humor

EVENTOS: dict[str, E] = {
    "subir": E.ENTRADA_SUBIR,
    "acordar": E.ENTRADA_ACORDAR,
    "espiar": E.ENTRADA_ESPIAR,
    "descer": E.ENTRADA_DESCER,
    "rapida": E.ENTRADA_RAPIDA,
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


def _talvez(ator, gatilho: str, em: int):
    """1 em `em` vezes, a fala do gatilho; espera ela acabar."""
    if ator.rng.randrange(em) == 0 and ator.dizer(gatilho):
        yield ate_parar_de_falar(10.0)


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


@cena(E.ENTRADA_PRIMEIRA)
def _primeira(ator):
    """O fim da primeira vez: ele acabou de pular para fora da caixa (o `Comportamento` lança),
    pousa, se espreguiça, pisca devagar e diz que acordou."""
    a, m, rng = ator.animador, ator.mundo, ator.rng
    yield ate_pousar(4.0)
    yield segundos(0.3)
    a.efeito(Efeito.ESTICAR)
    yield segundos(0.7)
    a.olhar_para(rng.choice((-0.5, 0.5)), -0.2, 1.0)
    a.piscar_devagar()
    yield segundos(1.1)
    if ator.dizer("primeira_acordou"):
        yield ate_parar_de_falar(10.0)


@cena(E.ENTRADA_RAPIDA)
def _rapida(ator):
    """Reabriu há pouco: aparece no lugar com uma piscada, sem fala."""
    a, m = ator.animador, ator.mundo
    m.colocar(x_meio(ator))
    m.sumir(0.0, ja=True)
    a.acender_led(0.6)
    a.piscar_devagar()
    yield segundos(0.8)
