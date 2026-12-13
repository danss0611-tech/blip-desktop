"""A primeira vez (plano `2026-12-13-entradas-e-primeira-vez`, Parte 2, repaginada): a caixa cai
uma vez, abre e joga ele para fora **desligado** (visor apagado, antenas caídas). Com o clique
(ou "Ligar o Blip" na bandeja) só o projetor liga: o feixe sobe da cabeça e abre um painel de
luz com a logo, a apresentação (texto neutro, não é ele falando) e as configurações. O painel
recolhe de volta para a cabeça e só então ele liga de verdade (a cena de acordar). Ele nunca
liga sozinho: sem clique, o LED pisca devagar e aparece "Clique para ligar".

    esperando → caixa_caindo → desligado → ligando → logo → apresentacao → opcoes
              → recolhendo → acordando → feito

Um sistema com `passo(dt, quieto)` que devolve avisos ("cair", "led", "ligou", "acordar");
o `Comportamento` só liga as pontas (a caixa, a cara, a cena de acordar) e a janela da
projeção (Qt) só desenha o estado e chama `ligar`, `avancar`, `pular` e `pronto`.

Python puro.
"""
from __future__ import annotations

ESTADOS = ("esperando", "caixa_caindo", "desligado", "ligando", "logo", "apresentacao", "opcoes",
           "recolhendo", "acordando", "feito")
LED_ESPERA_S = 4.0           # desligado no chão por isso: o LED pisca devagar e vem o convite
LED_CADA_S = 3.0             # uma piscada a cada 3 s; nada mais (sem balão, sem fala)
CONVITE_S = 0.6              # o "Clique para ligar" aparece devagar
LIGANDO_S = 0.9              # o LED acende e o feixe sobe da cabeça
ABRIR_S = 0.45               # o painel se abre na ponta do feixe (linha → retângulo)
LOGO_ANIM_S = 2.3            # a logo: acende, segura, some
LOGO_S = ABRIR_S + LOGO_ANIM_S
TELAS = 2                    # apresentação: 2 telas curtas; a 3ª bolinha são as configurações
RECOLHER_S = 0.55            # o painel fecha numa linha e o feixe desce de volta para a cabeça

_VISOR_APAGADO = frozenset({"esperando", "caixa_caindo", "desligado", "ligando", "logo", "apresentacao",
                            "opcoes", "recolhendo"})
_PROJETANDO = frozenset({"logo", "apresentacao", "opcoes", "recolhendo"})
_DURACAO = {"ligando": LIGANDO_S, "logo": LOGO_S, "recolhendo": RECOLHER_S}


class PrimeiraVez:
    def __init__(self):
        self.estado = "esperando"
        self.tela = 0                    # apresentação: 1..TELAS
        self._t = 0.0                    # no estado de agora
        self._ligar_pedido = False       # clicou com a caixa ainda fechada
        self._led_em = LED_ESPERA_S
        self._quieto = False
        self._avisos: list[str] = []

    # ------------------------------------------------------------ consultas
    @property
    def desligado(self) -> bool:
        """Visor apagado, antenas caídas, sem respirar, sem piscar: até o painel recolher.
        O projetor liga antes dele (é o painel que fala, não ele)."""
        return self.estado in _VISOR_APAGADO

    @property
    def projetando(self) -> bool:
        """O painel de luz está aberto (ou abrindo, ou recolhendo)."""
        return self.estado in _PROJETANDO

    @property
    def calado(self) -> bool:
        """Antes de acordar, nada de balão: quem fala é a projeção."""
        return self.estado not in ("acordando", "feito")

    def progresso(self) -> float:
        """0 → 1 dentro dos estados com tempo (ligando, logo, recolhendo); 1 nos outros."""
        d = _DURACAO.get(self.estado)
        return 1.0 if d is None else max(0.0, min(1.0, self._t / d))

    def tempo(self) -> float:
        """Segundos no estado de agora (a janela anima a logo e as trocas de tela com isso)."""
        return self._t

    def convite(self) -> float:
        """0 → 1: o "Clique para ligar" acima dele, desligado no chão há LED_ESPERA_S.
        Some em tela cheia e reunião (o `quieto`)."""
        if self.estado != "desligado" or self._quieto:
            return 0.0
        return max(0.0, min(1.0, (self._t - LED_ESPERA_S) / CONVITE_S))

    # ------------------------------------------------------------ passo
    def passo(self, dt: float, quieto: bool = False) -> list[str]:
        self._t += dt
        self._quieto = quieto
        e = self.estado
        if e == "esperando":
            if not quieto:
                self._ir("caixa_caindo", "cair")
        elif e == "desligado":
            if self._t >= self._led_em:
                self._led_em += LED_CADA_S
                if not quieto:
                    self._avisos.append("led")
        elif e == "ligando" and self._t >= LIGANDO_S:
            self._ir("logo")
        elif e == "logo" and self._t >= LOGO_S:
            self._apresentar()
        elif e == "recolhendo" and self._t >= RECOLHER_S:
            self._ir("acordando", "acordar")
        avisos, self._avisos = self._avisos, []
        return avisos

    def _ir(self, estado: str, aviso: str | None = None) -> None:
        self.estado, self._t = estado, 0.0
        if aviso:
            self._avisos.append(aviso)

    def _apresentar(self) -> None:
        self._ir("apresentacao")
        self.tela = 1

    # ------------------------------------------------------------ o que acontece
    def caixa_abriu(self) -> None:
        """A caixa abriu e jogou ele para fora: desligado no chão, esperando o clique."""
        if self.estado != "caixa_caindo":
            return
        self._ir("desligado")
        self._led_em = LED_ESPERA_S
        if self._ligar_pedido:
            self.ligar()

    def ligar(self) -> bool:
        """O clique nele (ou a bandeja). Com a caixa ainda fechada, liga quando ela abrir."""
        if self.estado == "caixa_caindo":
            self._ligar_pedido = True
            return True
        if self.estado != "desligado":
            return False
        self._ir("ligando", "ligou")
        return True

    def avancar(self) -> None:
        if self.estado == "logo":
            self._apresentar()
        elif self.estado == "apresentacao":
            if self.tela < TELAS:
                self.tela += 1
                self._t = 0.0
            else:
                self._ir("opcoes")

    def pular(self) -> None:
        if self.estado == "logo":
            self._apresentar()
        elif self.estado == "apresentacao":
            self._ir("opcoes")

    def pronto(self) -> None:
        """Começar, Esc ou fechar nas configurações: vale o marcado (a janela grava antes)."""
        if self.estado == "opcoes":
            self._ir("recolhendo")

    def terminar(self) -> list[str]:
        """A cena de acordar acabou."""
        if self.estado != "acordando":
            return []
        self._ir("feito")
        return ["feito"]
