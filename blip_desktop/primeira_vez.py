"""A primeira vez (plano `2026-12-13-entradas-e-primeira-vez`, Parte 2): a caixa cai uma vez
e abre com ele **desligado** dentro; com o clique (ou "Ligar o Blip" na bandeja) ele liga,
projeta um painel de luz com a logo, a apresentação na voz dele e as configurações; o painel
recolhe e ele acorda. Ele nunca liga sozinho: sem clique, o LED só pisca devagar.

    esperando → caixa_caindo → desligado → ligando → logo → apresentacao → opcoes
              → recolhendo → acordando → feito

Um sistema com `passo(dt, quieto)` que devolve avisos ("cair", "led", "ligou", "projetar",
"acordar"); o `Comportamento` só liga as pontas (a caixa, a cara, a cena de acordar) e a
janela da projeção (Qt) só desenha o estado e chama `ligar`, `avancar`, `pular` e `pronto`.

Python puro.
"""
from __future__ import annotations

ESTADOS = ("esperando", "caixa_caindo", "desligado", "ligando", "logo", "apresentacao", "opcoes",
           "recolhendo", "acordando", "feito")
LED_ESPERA_S = 15.0          # sem clique por isso: o LED começa a piscar devagar
LED_CADA_S = 3.0             # uma piscada a cada 3 s; nada mais (sem balão, sem lembrete)
LIGANDO_S = 1.2              # LED acende, visor carregando, o feixe sobe
LOGO_S = 2.0                 # a logo segura e dissolve (pulável)
TELAS = 3                    # apresentação: 3 telas curtas
RECOLHER_S = 0.6             # o painel encolhe de volta para o LED

_DESLIGADO = frozenset({"esperando", "caixa_caindo", "desligado"})
_PROJETANDO = frozenset({"logo", "apresentacao", "opcoes", "recolhendo"})
_DURACAO = {"ligando": LIGANDO_S, "logo": LOGO_S, "recolhendo": RECOLHER_S}


class PrimeiraVez:
    def __init__(self):
        self.estado = "esperando"
        self.tela = 0                    # apresentação: 1..TELAS
        self._t = 0.0                    # no estado de agora
        self._ligar_pedido = False       # clicou com a caixa ainda fechada
        self._led_em = LED_ESPERA_S
        self._avisos: list[str] = []

    # ------------------------------------------------------------ consultas
    @property
    def desligado(self) -> bool:
        """Visor apagado, LED apagado, sem respirar, sem piscar, sem fala."""
        return self.estado in _DESLIGADO

    @property
    def projetando(self) -> bool:
        """O painel de luz está aberto (ou recolhendo)."""
        return self.estado in _PROJETANDO

    @property
    def na_caixa(self) -> bool:
        """Ainda sentado dentro da caixa (até acordar)."""
        return self.estado not in ("esperando", "acordando", "feito")

    @property
    def calado(self) -> bool:
        """Antes de acordar, nada de balão: quem fala é a projeção."""
        return self.estado not in ("acordando", "feito")

    def progresso(self) -> float:
        """0 → 1 dentro dos estados com tempo (ligando, logo, recolhendo); 1 nos outros."""
        d = _DURACAO.get(self.estado)
        return 1.0 if d is None else max(0.0, min(1.0, self._t / d))

    # ------------------------------------------------------------ passo
    def passo(self, dt: float, quieto: bool = False) -> list[str]:
        self._t += dt
        e = self.estado
        if e == "esperando":
            if not quieto:
                self._ir("caixa_caindo", "cair")
        elif e == "desligado":
            if self._t >= self._led_em:
                self._led_em += LED_CADA_S
                self._avisos.append("led")
        elif e == "ligando" and self._t >= LIGANDO_S:
            self._ir("logo", "projetar")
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
            else:
                self._ir("opcoes")

    def pular(self) -> None:
        if self.estado == "logo":
            self._apresentar()
        elif self.estado == "apresentacao":
            self._ir("opcoes")

    def pronto(self) -> None:
        """Pronto, Esc ou fechar nas configurações: vale o marcado (a janela grava antes)."""
        if self.estado == "opcoes":
            self._ir("recolhendo")

    def terminar(self) -> list[str]:
        """A cena de acordar acabou."""
        if self.estado != "acordando":
            return []
        self._ir("feito")
        return ["feito"]
