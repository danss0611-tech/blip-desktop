"""Versão nova: o estado da cena de atualização (o download em si é `atualizacao.py`).

O app avisa a fase do download; aqui se decide se a cena ATUALIZAR está esperando a hora,
rodando, se foi interrompida e recomeça, se ele já saiu pela borda de cima e se o app pode
instalar. Também guarda o que dizer ao sair da caixa na próxima abertura ("atualizou").

Python puro. Na build da Steam (que atualiza sozinha) este sistema fica parado: nunca recebe
fase "baixando".
"""
from __future__ import annotations

FASES_ATIVAS = ("baixando", "pronto")


class VersaoNova:
    def __init__(self):
        self.fase = "ociosa"                    # baixando / pronto / falhou / ociosa
        self.versao: str | None = None
        self.pendente = False                   # tem versão nova esperando a hora da cena
        self.pedida = True                      # a pessoa pediu (bandeja): sem esperar a pausa
        self.rodando = False                    # a cena ATUALIZAR está rodando
        self.retomando = False                  # a cena foi interrompida e vai recomeçar
        self.preso = False                      # já decolando: não dá mais para arrastar
        self.saiu_topo = False
        self.pedido_instalar = False            # saiu pela borda de cima: o app instala e fecha
        self.anuncio: str | None = None         # o que dizer ao sair da caixa

    @property
    def atualizando(self) -> bool:
        return self.pendente or self.rodando

    def definir(self, fase: str, versao: str | None = None, pedida: bool = True) -> None:
        self.fase = fase
        self.pedida = pedida
        if versao is not None:
            self.versao = versao
        if fase in FASES_ATIVAS:
            if not self.rodando:
                self.pendente = True
        else:                                   # se a cena roda, ela lê a fase e termina
            self.pendente = self.retomando = False
            self.pedido_instalar = False

    def comecar(self) -> None:
        self.pendente, self.rodando = False, True
        self.saiu_topo = self.pedido_instalar = False

    def nao_comecou(self) -> None:
        self.pendente, self.rodando = True, False

    def fim_de_cena(self, motivo: str) -> None:
        """A cena acabou: interrompida com download vivo e sem pedido de instalar, recomeça."""
        if not self.rodando:
            return
        self.rodando = self.preso = False
        if motivo != "fim" and self.fase in FASES_ATIVAS and not self.pedido_instalar:
            self.pendente = self.retomando = True
        else:
            self.retomando = False

    def anunciar(self, nova: str | None, falhou: bool) -> None:
        self.anuncio = "atualizou" if nova else ("atualizacao_falhou" if falhou else None)

    def pegar_anuncio(self) -> str | None:
        a, self.anuncio = self.anuncio, None
        return a
