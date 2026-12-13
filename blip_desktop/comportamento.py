"""Cérebro do Blip: junta mundo, animador e fala e decide as reações.

Python puro (sem Qt). A janela chama `tick(dt, mouse)` a cada quadro e repassa
os botões do mouse (`apertar`/`mover`/`soltar_botao`) quando o clique cai na
cabeça (`acerta`). Distâncias em pixel lógico, escaladas por k = lado / 64.
"""
from __future__ import annotations

import math
import random
import re
from dataclasses import dataclass, field, replace
from datetime import datetime

from .caixa import Caixa
from . import correio
from . import segredos as _segredos
from .datas import chapeu_do_dia
from .memoria import SONO_LONGO_S, Memoria
from .vinculo import Vinculo
from .ritmo import Ritmo, reencontro_dias as _reencontro_dias
from .progressao import Progressao
from .atividade import Atividade
from .recolhimento import Recolhimento
from .fase import Fase
from .piscada import PiscadaLenta
from .primeira_vez import LIGANDO_S, PrimeiraVez

from .sossego import Sossego
from .versao_nova import VersaoNova
from . import vizinhos as _vizinhos
from .aderecos import (FABRICAS, rotulo as rotulo_item, Chapeu, PIPA_LINHA, PISTA_MEIO, SKATE_ALTO, SKATE_MEIO, Aviao, BombaTinta, Bola, CaixaPapelao,
                       Carta, Livro, N_ESTAMPAS, Papel, PapelPresente, Pipa, Pista, Rabisco, Skate, Solto)
from . import rabisco as grade_rabisco
from . import arara as _arara
from . import chapeus as _chapeus
from .brincadeiras import Brincadeiras, ponto_secreto
from . import giro as _giro
from .pegada import Pegada, chapeu_cai
from .chapeu_cabeca import ChapeuCabeca
from .colecao import Colecao
from .textos import t as texto
from .guarda_roupa import GuardaRoupa
from . import postagem as _postagem
from .postagem import MAX_CAIXINHAS, Postagem
from . import skate as _skate
from . import usos as _usos
from .skate import SkateDoBlip
from .linhas import Linha, LinhasPipa
from .objetos import Arrasto as _Arrasto, NaMao as _NaMao, Objetos, Solto as _Solto
from .animacao import Animador, Gesto, Quadro
from .cenas import CENAS, SO_NO_CHAO, TRAVESSURAS, Diretora
from . import cenas_entrada as _cenas_entrada        # registra as cenas de entrada no CENAS
from .diretor import MEXENDO_S, Contexto, Diretor, Evento, e_micro, noite
from .fala import Locutor, Marca, preparar
from .folego import Folego, sozinho
from .manchas import MANCHA_RAIO, N_CORES, Manchas
from .falas import Banco, Fala
from .mundo import GRAVIDADE, Mundo
from .ocasioes import Ocasioes, categoria_app
from .reacoes import Reacao, reacao
from .rosto import BASE_U, CAB_A, CAB_BASE, CAB_L, CAB_Y, CENTRO_X, EFEITO_DURACAO, OLHO_Y, QUADRO_U, Efeito, Humor
from .tela_win import InfoJanela, comum, elegivel, tela_cheia

# mouse por perto (px × k, segundos)
RAIO_ATENTO, FOLGA_ATENTO = 150.0, 1.0
RAIO_SUSTO, VEL_SUSTO, RECARGA_SUSTO = 90.0, 1500.0, 8.0
SUSTO_S = 1.0
ALCANCE_OLHAR = 200.0
HOVER_S = 2.0
MEXEU_PX = 2.0
# botão
TOQUE_S, ARRASTO_PX = 0.4, 5.0
NOMES_MENU = tuple(FABRICAS)                 # o que o inventário do botão direito oferece, em ordem
SOLTO_FALA_GAP_S = 3.0                         # entre duas falas sobre os objetos
JOGADA_FORTE = 1400.0                          # × k: arremesso que ele comenta
ENTREGA_MAX = 300.0                            # × k: mais rápido que isso é arremesso, não entrega
RECOLHE_S = 40.0                               # parado no chão esse tempo: ele recolhe
RECOLHE_PAUSA = (3.0, 12.0)                    # entre um recolhimento e o próximo (sorteado)
SKATE_ANTES = 0.4                              # chance de dar uma volta no skate antes de guardar
PERTO_L = 3.0                                  # lados: o que está perto dele espera a pessoa sair
ARRUMA_S = 70.0                                # sem tocar em nada: saiu (antes do sonolento dos 90 s)
GATILHOS_SOLTOS = ("inv_bola", "inv_livro", "inv_aviao", "inv_guarda", "jogou", "bola_peteleco",
                   "inv_balao", "balao_estourou", "inv_skate", "skate_kickflip", "skate_sobe",
                   "skate_desce", "skate_depois", "inv_pipa", "pipa_voou", "pipa_puxao", "pipa_caiu",
                   "inv_tinta", "tinta_estourou", "tinta_quase", "inv_papel", "inv_carta",
                   "inv_rabisco", "inv_embrulho", "presente_embrulhou", "presente_rasgou",
                   "carta_abriu", "carta_fechou", "carta_pos",
                   "livro_abriu", "livro_fechou", "livro_bateu", "aviao_voou", "aviao_caiu")
CARINHO_S, CARINHO_DURA = 0.6, 2.6
CUTUCADA_SEGUIDA_S = 8.0
BRAVO_S = 2.5
# arrasto e quedas
TONTO_S = 2.5
TONTO_BOLA_S = 1.4          # a bolada: tonto curto
ABAIXA_S = 0.9              # o avião vindo na cabeça: fica abaixado esse tempo
QUEDA_LONGA, QUEDA_SENTIDA = 400.0, 20.0
JOGADO_VEL = 600.0
FREIO_CHANCE, FREIO_ALTURA = 3, 200.0   # jogado com força e alto: 1 em 3 freia com a hélice
MENEIO_CURTO_S = 0.7
CHEGADA_ESPERA_S = 0.5      # escondido um instante antes de subir
CAIXA_JOGA_VX, CAIXA_JOGA_VY = 150.0, 760.0   # × k: a primeira vez, o isopor joga ele (desligado) para fora
CAIXA_JOGA_DX = 150.0       # × k: mais ou menos onde ele pousa, ao lado; a caixa cai deslocada isso
# chapéu
CHAPEU_CAI_VY = 600.0       # × k: jogado para cima mais rápido que isso, o chapéu cai
CHAPEU_EMPURRAO = 250.0     # × k: o chapéu que cai sai um pouco mais para cima que ele
CHAPEU_BUSCAR_S = 2.5       # o chapéu dele parado no chão esse tempo: vai buscar
# memória e segredos
AGORA_PADRAO = datetime(2026, 7, 1, 12)   # sem `definir_agora` (testes): um dia qualquer, sem data especial
SEGREDOS_PRIMEIRO_S = 5.0   # a primeira checagem, logo depois de abrir
SEGREDOS_S = 60.0           # depois, uma por minuto
MARCO_GAP_S = 600.0         # entre dois comentários de marco ("décima vez que você me joga")
# sono
SONOLENTO_S, DORMINDO_S = 90.0, 180.0
SONHO_S, ACORDAR_S = 120.0, 2.0
# fala sozinho
APEGO_CHANCE = 0.1           # no apegado, 1 em 10 papos sozinho vira apego
INTERVALO_FALA = {"pouco": 1800.0, "normal": 600.0, "muito": 240.0}   # papo sozinho (fora o fôlego)
RECUO_MAX = 4
NOITE_CHANCE = 0.4      # de noite, essa parte das falas espontâneas é do banco `noite`
QUIETO_PRA_FALAR_S = 15.0    # sem tecla nem mouse esse tempo: pode falar sozinho
PENSAMENTOS = ("sonho", "pensamento", "spotify")
# adereços
SUMIR_SOLTO_S = 0.25        # o solto some com fade
SKATE_DECK = 0.55           # u: do meio da tábua até a lixa (onde os pés ficam)
# tela
FORA_DA_JANELA_S = 3.0      # outra janela na frente por mais que isso: ele desce
CACAR_PARADO_S = 3.0        # cursor parado há pelo menos isso
CACAR_RAIO = 300.0          # × k, do Blip ao cursor
CACAR_ALTURA = 200.0        # × k acima do chão: o pulo alcança
ESPIADA_S = 1.2             # voltando da tela cheia: espia antes de subir
SO_NO_CHAO_TELA = frozenset({Evento.ESPIAR_BORDA, Evento.ESCONDER_BARRA, Evento.CACAR_CURSOR})
# rede e correio
CENA_PENDENTE_S = 25.0      # "vou dançar junto": espera ele ficar livre por até isso
PAPEL_PULO_DESDOBRA = 260.0  # × k: o aviãozinho desdobrado vira papel com um pulinho
REDE_PAPO_CHANCE = 0.2      # com outros Blips na rede, essa parte das falas sozinho é sobre eles
FALA_PENDENTE_S = 60.0      # uma fala de rede espera o Blip ficar livre por até isso
PERGUNTA_NOME_S = 45.0      # depois de chegar, pergunta o nome (se ainda não sabe)
_VARIAVEL = re.compile(r"\{(nome|nomes|quantos|eu|item)\}")


@dataclass
class Balao:
    trechos: list[tuple[str, bool]]          # o que já apareceu (texto, é pensamento)
    pensamento: bool                         # a fala inteira é pensamento (nuvem, cinza)
    id: int                                  # muda a cada fala nova
    completo: list[tuple[str, bool]] = field(default_factory=list)   # para medir o balão


@dataclass
class Saida:
    quadro: Quadro
    x: float                                 # canto do quadro (26 u) na tela
    y: float
    lado: float
    recorte: tuple | None = None
    balao: Balao | None = None
    soltos: list = field(default_factory=list)
    mao: tuple | None = None
    manchas: list = field(default_factory=list)          # Mancha (manchas.py)
    linhas: list = field(default_factory=list)           # Linha (linhas.py): a linha da pipa
    caixa: object | None = None                          # Caixa (caixa.py) da abertura
    escondido: bool = False
    repouso: bool = False


@dataclass
class _Botao:
    x0: float
    y0: float
    t0: float
    x: float
    y: float
    arrastando: bool = False
    carinho: bool = False
    ignorar: bool = False                    # clique que acordou: não é cutucada


def _lim(v: float) -> float:
    return max(-1.0, min(1.0, v))


def _trechos(letras: str, pensa: list[bool]) -> list[tuple[str, bool]]:
    saida: list[tuple[str, bool]] = []
    for c, p in zip(letras, pensa):
        if saida and saida[-1][1] == p:
            saida[-1] = (saida[-1][0] + c, p)
        else:
            saida.append((c, p))
    return saida


class Comportamento:
    inventario_aberto = False                      # o app avisa: com o inventário aberto ele não começa nada
    economia = False                               # o app avisa: na bateria (opção ligada), menos cenas

    def __init__(self, area, lado: float, banco: Banco, rng: random.Random | None = None,
                 monitor=None):
        self._rng = rng or random.Random()
        self.banco = banco
        self.lado = float(lado)
        self.area = tuple(float(v) for v in area)
        self.monitor = tuple(float(v) for v in monitor) if monitor else self.area
        self.mundo = Mundo(self.area, self.lado)
        self.animador = Animador(self._rng)
        self.locutor = Locutor()
        self.silenciado = False
        self.recolhimento = Recolhimento()          # reunião/apresentação: quieto (sistema próprio)
        self.sossego = Sossego()                    # "Sossegar por 1 hora" (bandeja): quieto também
        self.atividade = Atividade()                # teclado: não dorme com você digitando
        self.piscada = PiscadaLenta(self._rng)      # cursor parado perto: às vezes pisca devagar
        self.fase = Fase(self._rng)                 # blocos de 10–20 min com um jeito (puxa o sorteio)
        self.ritmo = Ritmo()                        # repara na volta da pessoa e no foco longo
        self.reencontro_dias = False                # abriu depois de dias fora: fala no fim da entrada
        self.brincadeiras = Brincadeiras()          # cócegas, rodinha e pontos secretos
        self.colecao = Colecao([])                    # chapéus ganhos (o app troca pela da config)
        self.chapeu = ChapeuCabeca()                  # o chapéu que ele está usando (cabeça, mão ou fora)
        self._puxando: int | None = None              # o chapéu que o dono puxou da cabeça (o botão é dele)
        self._buscar_alvo: int | None = None
        self.guarda_roupa = GuardaRoupa(self._rng)    # qual cena de chapéu vem e com que chapéu
        self.memoria = Memoria()                      # contadores (o app troca pela da config)
        self._vinculo = Vinculo(self.memoria)         # afeto salvo na memória (segue a troca dela)
        self._progressao = Progressao(self.memoria)   # os itens chegam com os dias de uso
        self._agora = AGORA_PADRAO                    # data e hora local (o app informa a cada quadro)
        self._agora_definido = False
        self._segredos_em = SEGREDOS_PRIMEIRO_S
        self._marco_em = -MARCO_GAP_S                 # o último comentário de marco
        self._dormiu_em: float | None = None          # quando pegou no sono (o sono em curso)
        self._sono_longo_dia: int | None = None       # o dia em que o sono em curso passou da meia hora
        self._sortear = self._rng.random              # o sorteio dos segredos (a coroa)
        self.agitacao = "normal"
        self.hora = 12
        self.ultima_fala: Fala | None = None
        self.cursor: tuple[float, float] | None = None
        self._t = 0.0
        self._fala_id = 0
        self._fala_pensa = False
        self._completo: list[tuple[str, bool]] = []
        self._reacao_humor: Humor | None = None
        self._reacao_ate = 0.0
        self._corar_ate = 0.0
        self._efeito_fila: list[tuple[float, Efeito]] = []
        self._cursor_ref: tuple[float, float] | None = None
        self._vel_cursor = 0.0
        self._parado = 0.0
        self._atento_ate = -1.0
        self._susto_pode = 0.0
        self._dist_ant: float | None = None
        self._hover = 0.0
        self._hover_falou = False
        self._botao: _Botao | None = None
        self._cutucadas = 0
        self._ultima_cutucada = -1e9
        self._voo: float | None = None
        self._freio_pendente = False      # jogado: vai frear com a hélice quando começar a cair
        self.pegada = Pegada()            # por onde a pessoa pegou (cabeça, antena, patinha)
        self._sono = "acordado"
        self._prox_sonho = 0.0
        self._acordar_em = 0.0
        self._freq = "normal"
        self.folego = Folego()                    # quanto ele fala sozinho (folego.py)
        self._mult = 1
        self._falta = INTERVALO_FALA["normal"]
        self._chegada: str | None = None
        self._chegada_espera = 0.0
        self.dia = 0
        self.diretor = Diretor(self._rng, 0.0)
        self.diretora = Diretora()
        self.ocasioes = Ocasioes(self._rng)         # reações ao app em uso, à hora e ao sistema
        self.ocasiao = None                         # a que a cena OCASIAO está encenando
        self.objetos = Objetos()                   # os soltos na tela e o da mão dele
        self.zona_guardar = None                   # (gx, gy) -> bool: soltar ali guarda o objeto
        self._fala_solto_em = -1e9
        self.skate = SkateDoBlip()                 # o pedido da cena do skate (entregue, em cima, antes de guardar)
        self.usos = _usos.Usos()                   # o pedido da cena do item entregue (bola)
        self._pouso_skate = False                  # solto pelo dono: confere o skate ao assentar
        self.linhas_pipa = LinhasPipa()             # a linha de cada pipa e os pedaços sumindo
        self.pipa_do_blip: int | None = None       # a pipa cuja linha está na mão dele
        self._pipa_entregue: int | None = None
        self._recolher_em = 0.0                    # antes disso não recolhe (a pausa entre itens)
        self._guardar_alvo: int | None = None
        self._recolhendo = False                   # a cena em curso veio do recolhimento
        self.manchas = Manchas()
        self._quadro: Quadro | None = None
        self.superficie = None                    # topo da janela ativa, se dá para sentar
        self._ativa: InfoJanela | None = None
        self._fora_desde: float | None = None
        self._tela_cheia = False
        self.guardado = False                   # o dono escondeu pelo atalho (fica como na tela cheia)
        self._espiada = 0.0
        self.caixa: Caixa | None = None
        self._fala_caixa: str | None = None       # a fala ao sair da caixa de ocasião (cenas_entrada)
        self.primeira: PrimeiraVez | None = None    # a primeira vez (primeira_vez.py); None depois
        self._lado_jogo = 1                         # para que lado a caixa da primeira vez joga ele
        self._primeira_feita = False
        self.versao = VersaoNova()                  # atualização: o app informa a fase; a cena encena
        # rede e correio (o app informa; o cérebro só decide o que dizer e o que aparece)
        self.rede_ativa = False
        self.pares_rede: list[tuple[str, str]] = []  # (id, rótulo) dos outros Blips na rede
        self.vizinhos = _vizinhos.Vizinhos(self._rng)   # repara nos outros Blips (sistema próprio)
        self._falas_pendentes: list[tuple[str, dict, float, bool]] = []   # (gatilho, valores, até, provocada)
        self.nome_rede = ""                         # o nome que a pessoa escolheu ("" = não disse)
        self._nome_fase = "nada"                    # nada / esperando / falando / feito
        self._nome_em = 0.0
        self._pedido_menu: tuple[int | None, str] | None = None   # (solto, "destinos"/"escrever"/"nome")
        self._cena_pendente: tuple[Evento, float] | None = None   # dançar junto, quando ficar livre
        self.postagem = Postagem()                  # o aviãozinho à espera da cena e o que já pode ir
        self._chegar("abrir")

    # os nomes antigos leem o registro do `objetos`
    @property
    def _soltos(self) -> dict[int, _Solto]:
        return self.objetos.soltos

    @property
    def _mao(self) -> _NaMao | None:
        return self.objetos.mao

    @_mao.setter
    def _mao(self, m: _NaMao | None) -> None:
        self.objetos.mao = m

    @property
    def _reservados(self) -> set[str]:
        return self.objetos.reservados

    @property
    def _arrasto(self) -> _Arrasto | None:
        return self.objetos.arrasto

    @_arrasto.setter
    def _arrasto(self, a: _Arrasto | None) -> None:
        self.objetos.arrasto = a

    # ------------------------------------------------------------ geometria
    @property
    def k(self) -> float:
        return self.lado / 64.0

    def _u(self) -> float:
        return self.lado / QUADRO_U

    def _canto(self) -> tuple[float, float]:
        u = self._u()
        dx, dy = self.mundo.deslocamento()
        return self.mundo.x - CENTRO_X * u + dx, self.mundo.y - BASE_U * u + dy

    def cabeca(self) -> tuple[float, float, float, float]:
        """Retângulo da cabeça (até os pés) na tela: x, y, largura, altura."""
        u = self._u()
        qx, qy = self._canto()
        return qx + (CENTRO_X - CAB_L / 2) * u, qy + CAB_Y * u, CAB_L * u, (BASE_U - CAB_Y) * u

    def _olhos(self) -> tuple[float, float]:
        u = self._u()
        qx, qy = self._canto()
        return qx + CENTRO_X * u, qy + OLHO_Y * u

    def acerta(self, gx: float, gy: float) -> bool:
        """O clique cai na cabeça, no chapéu na cabeça ou na ponta de uma antena à vista."""
        if self.mundo.sumido:
            return False
        return (self._na_cabeca(gx, gy) or self._no_chapeu(gx, gy)
                or ponto_secreto(*self.ponto_u(gx, gy), self._quadro) == "antena")

    def _na_cabeca(self, gx: float, gy: float) -> bool:
        if self.mundo.ang:                           # girado: a conta no quadro do corpo
            ux, uy = self.ponto_u(gx, gy)
            return (CENTRO_X - CAB_L / 2 - 1 <= ux <= CENTRO_X + CAB_L / 2 + 1
                    and CAB_Y - 1 <= uy <= BASE_U + 1)
        x, y, w, h = self.cabeca()
        m = self._u()
        return x - m <= gx <= x + w + m and y - m <= gy <= y + h + m

    def _caixa_chapeu_u(self) -> tuple[float, float, float, float] | None:
        """Retângulo do chapéu na cabeça no quadro do corpo (u, sem girar); None sem chapéu."""
        c = self.chapeu
        if c.lugar != "cabeca":
            return None
        from .desenho_chapeus import CAIXA          # (o desenho puxa o Qt: só quando precisa)
        caixa = CAIXA.get(c.modelo)
        if caixa is None:
            return None
        bx, by, bw, bh = caixa
        q = self._quadro
        topo, dx = CAB_Y, 0.0
        if q is not None:
            topo = CAB_BASE - CAB_A * q.rosto.sy + q.bob + q.chapeu_dy
            dx = q.rosto.virar
        return CENTRO_X + dx + bx, topo + by, bw, bh

    def caixa_chapeu(self) -> tuple[float, float, float, float] | None:
        """Retângulo do chapéu na cabeça, na tela (x, y, largura, altura); None sem chapéu.
        Girado, é o retângulo em pé em volta do meio do chapéu girado."""
        cu = self._caixa_chapeu_u()
        if cu is None:
            return None
        x, y, w, h = cu
        u = self._u()
        qx, qy = self._canto()
        mx, my = _giro.do_quadro(x + w / 2, y + h / 2, self.mundo.ang)
        return qx + (mx - w / 2) * u, qy + (my - h / 2) * u, w * u, h * u

    def _no_chapeu(self, gx: float, gy: float) -> bool:
        cu = self._caixa_chapeu_u()
        if cu is None:
            return False
        x, y, w, h = cu
        u = self._u()
        qx, qy = self._canto()
        ux, uy = _giro.para_quadro((gx - qx) / u, (gy - qy) / u, self.mundo.ang)
        return x <= ux <= x + w and y <= uy <= y + h

    @property
    def pausa(self) -> bool:
        """A pessoa parou (≥ MEXENDO_S sem tecla nem mouse, o mesmo dos atos): o que ele começa
        sozinho (recolher, chapéu novo, troca do dia, marco, rede, atualização automática) só
        sai assim. Digitando, nada disso começa."""
        return min(self._parado, self.atividade.ocioso) >= MEXENDO_S

    @property
    def livre(self) -> bool:
        """Acordado, sem cena, sem fala, sem reação, sem botão, com os pés no chão e sem
        ninguém mexendo no inventário (senão ele sai andando ou voando com ele aberto)."""
        return (not self.inventario_aberto and self._botao is None and self._chegada is None and self._sono == "acordado"
                and not self._tela_cheia                and self.diretora.ativa is None and not self.locutor.ativo
                and self._reacao_humor is None and self._hover < HOVER_S
                and self.mundo.estado in ("chao", "janela") and not self.mundo.no_ar)

    # ------------------------------------------------------------ para as cenas
    @property
    def rng(self) -> random.Random:
        return self._rng

    @property
    def falando(self) -> bool:
        return self.locutor.ativo

    @property
    def agora(self) -> float:
        return self._t

    def ponto_u(self, gx: float, gy: float) -> tuple[float, float]:
        """Ponto da tela no quadro do Blip (u), como as mãos usam (girado, no corpo girado)."""
        u = self._u()
        qx, qy = self._canto()
        bob = self._quadro.bob if self._quadro is not None else 0.0
        ux, uy = _giro.para_quadro((gx - qx) / u, (gy - qy) / u, self.mundo.ang)
        return ux, uy - bob

    @property
    def tela_cheia(self) -> bool:
        return self._tela_cheia

    def olhar_ponto(self, gx: float, gy: float, segurar: float) -> None:
        ox, oy = self._olhos()
        alcance = ALCANCE_OLHAR * self.k
        self.animador.olhar_para(_lim((gx - ox) / alcance), _lim((gy - oy) / alcance), segurar)

    def direcao_cursor(self) -> tuple[float, float] | None:
        if self.cursor is None:
            return None
        ox, oy = self._olhos()
        alcance = ALCANCE_OLHAR * self.k
        return _lim((self.cursor[0] - ox) / alcance), _lim((self.cursor[1] - oy) / alcance)

    def reagir(self, humor: Humor, segundos: float) -> None:
        self._reagir(humor, segundos)

    def encenar(self, evento: Evento) -> bool:
        if not self.livre or evento not in CENAS:
            return False
        return self.diretora.iniciar(evento, self)

    # ------------------------------------------------------------ atualização
    # nomes que as cenas e o app leem (o estado mora em `versao_nova.VersaoNova`)
    atualizando = property(lambda self: self.versao.atualizando)
    fase_atualizacao = property(lambda self: self.versao.fase)
    versao_nova = property(lambda self: self.versao.versao)
    retomando_atualizacao = property(lambda self: self.versao.retomando)
    saiu_topo = property(lambda self: self.versao.saiu_topo)
    pedido_instalar = property(lambda self: self.versao.pedido_instalar)
    _preso_para_sair = property(lambda self: self.versao.preso)

    def definir_atualizacao(self, fase: str, versao: str | None = None, pedida: bool = True) -> None:
        """O app avisa a fase do download (baixando / pronto / falhou / ociosa). `pedida`: a
        pessoa pediu na bandeja (a cena vem na hora); a procura automática espera a pausa."""
        self.versao.definir(fase, versao, pedida)

    def travar_para_sair(self) -> None:
        self.versao.preso = True
        if self._botao is not None:
            self._botao.ignorar = True

    def pedir_instalacao(self) -> None:
        self.versao.pedido_instalar = True

    def anunciar_versao(self, nova: str | None, falhou: bool) -> None:
        """Antes de abrir: ao sair da caixa diz que atualizou (ou que a atualização falhou)."""
        self.versao.anunciar(nova, falhou)

    def dizer_nada_novo(self) -> None:
        self.dizer("atualizacao_nada")

    def _atualizar_passo(self) -> None:
        """Começa a cena quando dá: fora da tela cheia, sem caixa nem chegada, pés no chão,
        ninguém segurando. Dormindo, acorda (sem a fala); outra cena, acaba."""
        if not self.versao.pendente or self.versao.rodando:
            return
        if not self.versao.pedida and not self.pausa:
            return
        m = self.mundo
        if (self._tela_cheia or self.recolhimento.quieto or self.caixa is not None
                or self._chegada is not None or m.sumido or m.estado not in ("chao", "janela") or m.no_ar or self._botao is not None):
            return
        if self._sono != "acordado":
            self._sono, self._parado = "acordado", 0.0
        if self.diretora.ativa is not None:
            self.diretora.cancelar("atualizar")
        self.locutor.calar()
        self.versao.comecar()
        if not self.diretora.iniciar(Evento.ATUALIZAR, self):
            self.versao.nao_comecou()

    def fim_de_cena(self, motivo: str) -> None:
        self.versao.fim_de_cena(motivo)
        self.skate.fim_de_cena()
        if self._recolhendo:                     # pausa sorteada até o próximo item
            self._recolhendo = False
            self._recolher_em = self._t + self._rng.uniform(*RECOLHE_PAUSA)
        a = self.animador
        a.maos_cena(None, None)
        a.ajuste = None
        self.mundo.parar()
        self.mundo.encerrar_voo()
        self._limpar_aderecos()
        if motivo != "fim":
            a.gesto(Gesto.NENHUM, 0.0)
            self._reacao_humor, self._reacao_ate = None, 0.0

    def _contexto(self) -> Contexto:
        permitidos = frozenset(CENAS)
        no_chao = self.mundo.estado == "chao"
        if not no_chao:
            permitidos -= SO_NO_CHAO | SO_NO_CHAO_TELA
        if self.skate_largado(so_parado=True) is None:
            permitidos -= {Evento.SKATE}
        if not GuardaRoupa.pode_trocar(self.chapeu.lugar, self.colecao):
            permitidos -= {Evento.TROCAR_CHAPEU}
        if self.item_perto() is None:
            permitidos -= {Evento.OLHAR_ITEM}
        if self.chapeu.lugar != "cabeca":
            permitidos -= {Evento.AJEITAR_CHAPEU}
        return Contexto(agitacao=self.agitacao, pode_falar=not self.silenciado,
                        mouse_parado_s=self._parado, permitidos=permitidos,
                        tem_janela=no_chao and self.superficie is not None,
                        cursor_cacavel=no_chao and self._cursor_cacavel(),
                        dia=self.dia, hora=self.hora, economia=self.economia,
                        outra_tela=no_chao and bool(self.mundo.saidas()),
                        ocioso_s=self.atividade.ocioso, vies=self.fase.vies())

    def _cursor_cacavel(self) -> bool:
        """Cursor parado há 3 s, perto (< 300·k), embaixo do meio da tela e ao
        alcance de um pulo."""
        c = self.cursor
        if c is None or self._parado < CACAR_PARADO_S:
            return False
        k, m = self.k, self.mundo
        ax, ay, aw, ah = self.area
        chao = ay + ah
        if not (ax <= c[0] <= ax + aw) or c[1] < ay + ah / 2 or c[1] < chao - CACAR_ALTURA * k:
            return False
        return math.hypot(c[0] - m.x, c[1] - (m.y - 0.4 * self.lado)) < CACAR_RAIO * k

    # ------------------------------------------------------------ tela
    def definir_janela_ativa(self, info: InfoJanela | None) -> None:
        """O app chama a cada 100 ms com a janela em primeiro plano."""
        self._ativa = info
        cat = categoria_app(info.exe, info.classe) if comum(info) else None
        self.ocasioes.app(self._t, cat, info.hwnd if comum(info) else None, self.agitacao)
        self.recolhimento.definir_app(cat)
        cheia = tela_cheia(info, self.monitor) or self.guardado
        self._mudar_tela_cheia(cheia)
        self.superficie = None if cheia else elegivel(info, self.monitor, self.area, self.lado)
        m = self.mundo
        apoio = m.apoio
        if apoio is None:
            m.definir_janela(self.superficie)
            self._fora_desde = None
        elif info is not None and info.hwnd == apoio:
            m.definir_janela(self.superficie)        # vai junto; maximizou/sumiu: cai
            self._fora_desde = None
        elif self._fora_desde is None:
            self._fora_desde = self._t

    def _mudar_tela_cheia(self, cheia: bool) -> None:
        if cheia != self._tela_cheia:
            self._tela_cheia = cheia
            if cheia:
                self._esconder_tela_cheia()
            else:
                self._voltar_espiando("tela_cheia")

    def alternar_guardado(self) -> bool:
        """Atalho global (chefe chegando): some já, como na tela cheia; de novo, volta."""
        self.guardado = not self.guardado
        if not self.guardado:
            self.superficie = None
        self._mudar_tela_cheia(self.guardado or tela_cheia(self._ativa, self.monitor))
        return self.guardado

    def definir_janela_apoio(self, info: InfoJanela | None) -> None:
        """A janela em que ele está sentado, quando ela não é a ativa."""
        m = self.mundo
        if m.apoio is None:
            return
        if info is None or info.hwnd != m.apoio:
            m.definir_janela(None)                   # fechou ou sumiu: cai
            return
        m.definir_janela(elegivel(info, self.monitor, self.area, self.lado))

    def _esconder_tela_cheia(self) -> None:
        self.diretora.cancelar("tela_cheia")
        self.locutor.calar()
        self._botao = None
        self._chegada = None
        m = self.mundo
        if m.estado != "chao":
            m.colocar(m.x)
            m.sumir(1.0, "baixo", ja=True)
        else:
            m.sumir(1.0, "baixo")

    def _voltar_espiando(self, motivo: str) -> None:
        self.mundo.sumir(0.62, "baixo")
        self._chegada = motivo
        self._chegada_espera = 0.0
        self._espiada = ESPIADA_S

    def _janela_passo(self) -> None:
        m = self.mundo
        if m.apoio is None:
            self._fora_desde = None
        elif self._fora_desde is not None and self._t - self._fora_desde > FORA_DA_JANELA_S:
            self._fora_desde = None
            m.descer()

    # ------------------------------------------------------------ adereços
    def segurar(self, nome: str, qual: str = "dir", desloc=(0.0, 0.0), ja: bool = False,
                **estado) -> dict:
        """Põe um adereço na mão (aparece com um pop). Devolve o estado dele,
        que a cena pode mexer (página, vapor...). O item da pessoa que estava na mão vai
        para o chão antes."""
        self.largar_no_chao()
        return self.objetos.segurar(nome, qual, desloc, ja, **estado)

    def guardar(self) -> None:
        """O adereço da mão some encolhendo (o item da pessoa volta ao inventário)."""
        self.objetos.guardar()

    def largar(self) -> None:
        """Tira da mão na hora (jogou, chutou). O item da pessoa vai para o chão."""
        if self.largar_no_chao() is None:
            self.objetos.largar()

    def pegar_do_chao(self, ident: int, qual: str = "dir") -> dict | None:
        """O item da pessoa vai do chão para a mão dele, a mesma instância (ver `Objetos`)."""
        if self.objetos.solto(ident) is None:
            return None
        self.largar_no_chao()                        # o que já estava na mão vai para o chão
        return self.objetos.pegar_do_chao(ident, qual)

    def largar_no_chao(self, x: float | None = None) -> int | None:
        """O item da pessoa na mão dele volta à tela, solto da altura da mão (em `x`, ou embaixo
        da mão), e cai. Devolve o id novo, ou None se a mão não tem item da pessoa."""
        m = self.objetos.mao
        if m is None or m.obj is None:
            return None
        px, py = self.ponto_da_mao(m.qual)
        a = self.area
        x = min(max(px if x is None else x, a[0] + 0.5 * self.lado), a[0] + a[2] - 0.5 * self.lado)
        return self.objetos.largar_no_chao(x, py)

    def ponto_da_mao(self, qual: str = "dir") -> tuple[float, float]:
        u = self._u()
        qx, qy = self._canto()
        q = self._quadro
        if q is None:
            return qx + CENTRO_X * u, qy + CAB_Y * u
        (ex, ey), (dx, dy) = q.maos
        mx, my = {"esq": (ex, ey), "dir": (dx, dy)}.get(qual, ((ex + dx) / 2, (ey + dy) / 2))
        mx, my = _giro.do_quadro(mx, my + q.bob, self.mundo.ang)
        return qx + mx * u, qy + my * u

    def soltar(self, obj) -> int:
        return self.objetos.soltar(obj)

    def solto(self, ident: int):
        return self.objetos.solto(ident)

    def recolher(self, ident: int) -> None:
        self.objetos.recolher(ident)

    def sumir_solto(self, ident: int) -> None:
        self.objetos.sumir(ident)

    def clicar_solto(self, ident: int, gx: float, gy: float) -> None:
        """Clicaram num adereço solto: cada um responde do seu jeito (peteleco, cai, abre...)."""
        s = self._soltos.get(ident)
        if s is None or s.sumindo:
            return
        o = s.obj
        if o.menu == "escrever":                     # papel: clique abre para ler ou escrever
            self.botao_direito_solto(ident)
            return
        if isinstance(o, Aviao) and o.de and o.pousou:   # aviãozinho de outro Blip: desdobra e lê
            self._desdobrar(ident)
            return
        self._interagiu()
        o.clicar(gx, gy)
        self._tratar_avisos(s)
        self.olhar_ponto(o.x, o.y, 1.2)
        if o.surpreende and self._reacao_humor is None and self._sono == "acordado":
            self._reagir(Humor.SURPRESO, 0.6)

    # ------------------------------------------------------------ inventário
    def menu_aberto(self) -> None:
        """Abriram o inventário (botão direito): conta como mexer nele; cena em curso acaba."""
        if self.atualizando:                     # o app não abre o inventário agora
            return
        self._interagiu()
        self.locutor.calar()
        if self.diretora.ativa is not None:
            self.diretora.cancelar("clique")

    @property
    def segurando(self) -> bool:
        """Há um objeto do inventário na mão do mouse."""
        return self._arrasto is not None and self._arrasto.arrastando

    def nomes_fora(self) -> set[str]:
        """Objetos do inventário que estão na tela (o ícone fica apagado até guardar)."""
        fora = self.objetos.nomes_fora()
        if self.chapeu.lugar != "fora" and self.chapeu.modelo:      # na cabeça ou na mão
            fora.add(_chapeus.menu_de(self.chapeu.modelo))
        return fora

    def _revelados(self) -> set[str]:
        """Chapéus ganhos que já tiveram a cena de chapéu novo (o pendente ainda é surpresa)."""
        return GuardaRoupa.revelados(self.colecao)

    def itens_menu(self) -> list[tuple[str, str]]:
        """(nome, rótulo) do carrossel do inventário: os adereços e, se já tem algum
        acessório, o cabide no fim (ele abre a arara com os acessórios)."""
        liberados = self.progressao.liberados()
        itens = [(nome, rotulo_item(nome)) for nome in FABRICAS if nome in liberados]
        if self.itens_acessorios():
            itens.append((_arara.CABIDE, texto("inventario.acessorios")))
        return itens

    def itens_acessorios(self) -> list[tuple[str, str]]:
        """(nome, rótulo) dos acessórios que a arara mostra: os chapéus ganhos (conhecidos
        e já revelados) na ordem do catálogo. Fones e fantasias entram aqui."""
        ganhos = self._revelados()
        return [(_chapeus.menu_de(c.id), c.rotulo) for c in _chapeus.CHAPEUS if c.id in ganhos]

    def pegar_do_menu(self, nome: str, gx: float, gy: float) -> int | None:
        """Tira o objeto do inventário: nasce na mão do mouse, em (gx, gy). Devolve o id,
        ou None se já está na tela (ou, no caso do chapéu, se não foi ganho)."""
        id_chapeu = _chapeus.id_do_menu(nome)
        if id_chapeu is not None:
            if (not _chapeus.conhecido(id_chapeu) or id_chapeu not in self._revelados()
                    or nome in self.nomes_fora()):
                return None
            obj = Chapeu(gx, gy, self._u(), self.k, id_chapeu)
        elif (nome not in NOMES_MENU or nome in self.nomes_fora()
              or nome not in self.progressao.liberados()):
            return None
        else:
            obj = FABRICAS[nome][1](gx, gy, self._u(), self.k, self.area)
        if hasattr(obj, "cor"):
            obj.cor = self._rng.randrange(N_CORES)
        if hasattr(obj, "estampa"):
            obj.estampa = self._rng.randrange(N_ESTAMPAS)
        obj.pegar(gx, gy)
        ident = self.soltar(obj)
        self._soltos[ident].do_menu = True
        self._arrasto = _Arrasto(ident, gx, gy, True)
        self._interagiu()
        if id_chapeu is None:
            self._falar_solto("inv_" + nome, 0.7)
        return ident

    def apertar_solto(self, ident: int, gx: float, gy: float) -> None:
        s = self._soltos.get(ident)
        if s is None or s.sumindo:
            return
        s.parado_s = 0.0
        if ident == self.pipa_do_blip:               # clicou na pipa dele: a brincadeira acaba
            self._interagiu()
            if self.diretora.ativa is not None:
                self.diretora.cancelar("clique")
            self.largar_pipa()
            return
        self._arrasto = _Arrasto(ident, gx, gy, False)

    def mover_solto(self, ident: int, gx: float, gy: float) -> None:
        a = self._arrasto
        s = self._soltos.get(ident)
        if a is None or a.ident != ident or s is None or s.sumindo:
            return
        if not a.arrastando:
            if (not (s.do_menu or s.fica) or not s.obj.arrastavel
                    or math.hypot(gx - a.x0, gy - a.y0) <= ARRASTO_PX):
                return
            a.arrastando = True
            s.obj.pegar(gx, gy)
            self._interagiu()
        s.obj.arrastar(gx, gy)
        self.olhar_ponto(gx, gy, 0.3)

    def soltar_solto(self, ident: int, gx: float, gy: float) -> None:
        a, self._arrasto = self._arrasto, None
        s = self._soltos.get(ident)
        if a is None or a.ident != ident or s is None or s.sumindo:
            return
        if not a.arrastando:
            self.clicar_solto(ident, gx, gy)
            return
        o = s.obj
        if correio.cabe(o.nome) and self._por_dentro(ident, s, gx, gy):
            return
        if s.do_menu and self.zona_guardar is not None and self.zona_guardar(gx, gy):
            self.guardar_solto(ident)                # soltou em cima do inventário aberto
            return
        o.soltar()
        s.lancado = s.do_menu
        if (isinstance(o, Skate) and s.do_menu and self._perto_do_blip(gx, gy)
                and math.hypot(o.vx, o.vy) < ENTREGA_MAX * self.k):
            self._entregar_skate(ident)
            return
        if (isinstance(o, Pipa) and s.do_menu and self._perto_do_blip(gx, gy)
                and abs(o.velocidade_mao) < ENTREGA_MAX * self.k and self._entregar_pipa(ident)):
            return
        if (isinstance(o, Chapeu) and s.do_menu and self._perto_do_blip(gx, gy)
                and math.hypot(o.vx, o.vy) < ENTREGA_MAX * self.k and self._dar_chapeu(ident)):
            return
        if (s.do_menu and o.nome in _usos.ENTREGA and self._perto_do_blip(gx, gy)
                and math.hypot(o.vx, o.vy) < ENTREGA_MAX * self.k and self._entregar_uso(ident)):
            return
        falou = self._tratar_avisos(s)
        if not falou and math.hypot(o.vx, o.vy) > JOGADA_FORTE * self.k:
            self._falar_solto("jogou", 0.6)

    def guardar_solto(self, ident: int) -> None:
        s = self._soltos.get(ident)
        if s is None or s.sumindo or not s.do_menu:
            return
        s.sumindo = True
        self.objetos.soltar_arrasto(ident)
        o = s.obj
        if isinstance(o, Chapeu) and o.modelo == self.colecao.cabeca and self.chapeu.lugar == "fora":
            self.colecao.tirar()                      # guardou o chapéu dele: fica sem nenhum
        self._falar_solto("inv_guarda", 0.7)

    # ------------------------------------------------------------ chapéu
    def vestir_chapeu(self, id: str, pop: bool = True) -> None:
        """Põe o chapéu `id` na cabeça (com um pop; sem pop, já assentado)."""
        self.chapeu.vestir(id, pop)

    def _derrubar_chapeu(self, fala: bool = True) -> None:
        """Jogado para cima (ou virado demais): o chapéu sai da cabeça com a velocidade dele (e
        um pouco mais para cima) e cai no chão como objeto. Ele vai buscar depois
        (`colecao.cabeca` não muda). `fala`: o `chapeu_caiu` às vezes (ele conta o chapéu
        subindo; virado, quem fala é a pega ou o tombo)."""
        caixa = self.caixa_chapeu()
        if caixa is None:                             # modelo sem desenho: sai do topo da cabeça
            hx, hy, hw, _ = self.cabeca()
            caixa = (hx, hy - 4 * self._u(), hw, 4 * self._u())
        x, y, w, h = caixa
        modelo = self.chapeu.tirar()
        k = self.k
        obj = Chapeu(x + w / 2, y + h / 2, self._u(), k, modelo)
        obj.vx, obj.vy = self.mundo.vel
        obj.vy -= CHAPEU_EMPURRAO * k
        ident = self.soltar(obj)
        self._soltos[ident].do_menu = self._soltos[ident].do_chapeu = True
        if fala and self._rng.random() < 0.5:
            self.dizer("chapeu_caiu")

    def _puxar_chapeu(self, gx: float, gy: float) -> None:
        """O dono pegou o chapéu da cabeça: vira o objeto na mão do mouse (como do inventário).
        Os botões seguintes (`mover`/`soltar_botao`) vão para ele."""
        x, y, w, h = self.caixa_chapeu()
        modelo = self.chapeu.tirar()
        obj = Chapeu(x + w / 2, y + h / 2, self._u(), self.k, modelo)
        obj.pegar(gx, gy)
        ident = self.soltar(obj)
        self._soltos[ident].do_menu = self._soltos[ident].do_chapeu = True
        self._arrasto = _Arrasto(ident, gx, gy, True)
        self._puxando = ident
        if self._sono == "acordado":
            self._reagir(Humor.SURPRESO, 0.6)

    def _dar_chapeu(self, ident: int) -> bool:
        """O dono soltou um chapéu devagar em cima dele: veste esse; o que estava na cabeça
        volta para o inventário."""
        if not self._pode_receber():
            return False
        o = self._soltos.pop(ident).obj
        self.colecao.dar(o.modelo, self.dia)
        self.vestir_chapeu(o.modelo)
        self.animador.pular()
        self._reagir(Humor.FELIZ, 1.2)
        return True

    def vestir_do_chao(self, ident: int) -> bool:
        """Pega o chapéu do chão e veste (a cena BUSCAR_CHAPEU chama)."""
        s = self._soltos.get(ident)
        if s is None or s.sumindo or not isinstance(s.obj, Chapeu) or s.obj.pego:
            return False
        self.objetos.tirar(ident)
        modelo = s.obj.modelo
        if self.colecao.cabeca != modelo:
            self.colecao.vestir(modelo, self.dia)
        self.vestir_chapeu(modelo)
        return True

    def consumir_buscar_alvo(self) -> int | None:
        ident, self._buscar_alvo = self._buscar_alvo, None
        return ident

    def _buscar(self, ident: int) -> bool:
        self._buscar_alvo = ident
        if self.diretora.iniciar(Evento.BUSCAR_CHAPEU, self):
            return True
        self._buscar_alvo = None
        return False

    def _buscar_chapeu_passo(self) -> bool:
        """Livre, no chão e sem chapéu: o dele parado no chão há CHAPEU_BUSCAR_S, vai buscar."""
        if (self.chapeu.lugar != "fora" or not self.livre or self.mundo.estado != "chao"
                or self._arrasto is not None):
            return False
        cands = [(s.parado_s, i) for i, s in self._soltos.items()
                 if s.do_chapeu and s.parado_s >= CHAPEU_BUSCAR_S]
        return bool(cands) and self._buscar(max(cands)[1])

    # ------------------------------------------------------------ chapéu novo e trocas (cenas)
    def consumir_chapeu_novo(self) -> str | None:
        return self.guarda_roupa.pegar_novo()

    def chapeu_do_ceu(self, id: str, x: float) -> int:
        """O chapéu novo nasce acima da tela, em x, e cai (a física o traz para dentro)."""
        obj = Chapeu(x, self.area[1] - self.lado, self._u(), self.k, id)
        ident = self.soltar(obj)
        self._soltos[ident].do_menu = True
        return ident

    def chapeu_novo_feito(self, id: str, ident: int | None) -> None:
        """Fim da cena do chapéu novo (inteira ou cancelada): o que caiu some e ele está com o
        chapéu na cabeça; a coleção tira da fila."""
        if ident is not None and self._soltos.pop(ident, None) is not None:
            self.objetos.soltar_arrasto(ident)
        self.vestir_chapeu(id)
        self.colecao.cena_feita(id, self.dia)

    def consumir_troca(self) -> tuple[str, str, bool] | None:
        """(alvo, fala, guarda o atual) da troca (ver `GuardaRoupa.pegar_troca`)."""
        gr = self.guarda_roupa
        if gr.troca is not None or self.chapeu.lugar != "cabeca":
            return gr.pegar_troca(self.chapeu.lugar, "", set(), set())
        return gr.pegar_troca("cabeca", self.chapeu.modelo, self._revelados(), self.nomes_fora())

    def tirar_chapeu_para_mao(self) -> bool:
        """Tira o chapéu da cabeça para a mão (a cena guarda depois)."""
        if self.chapeu.lugar != "cabeca":
            return False
        self.segurar("chapeu", "dir", modelo=self.chapeu.tirar())
        return True

    def trocar_chapeu(self, id: str) -> None:
        """Veste `id` (ou fica sem, com ""), na cabeça e na coleção."""
        self.colecao.vestir(id, self.dia)
        if id:
            self.vestir_chapeu(id)
        elif self.chapeu.lugar != "fora":
            self.chapeu.tirar()

    def _na_cabeca_dele(self, id: str) -> bool:
        return self.chapeu.lugar != "fora" and self.chapeu.modelo == id

    def _fora_da_cabeca(self, id: str) -> bool:
        """O chapéu `id` saiu do inventário, mas não está com ele (solto, numa carta...)."""
        return not self._na_cabeca_dele(id) and _chapeus.menu_de(id) in self.nomes_fora()

    def _chapeu_novo_passo(self) -> bool:
        """Livre e no chão, com um chapéu ganho esperando a cena: ela começa. O que o dono já
        tirou do inventário sai da fila sem cena; o que já está na cabeça conta como feito."""
        if not self.colecao.pendentes or self.mundo.estado != "chao":
            return False
        gr = self.guarda_roupa
        if gr.escolher_novo(self.colecao, self._na_cabeca_dele, self._fora_da_cabeca, self.dia) is None:
            return False
        if self.diretora.iniciar(Evento.CHAPEU_NOVO, self):
            return True
        gr.novo = None
        return False

    def _troca_do_dia_passo(self) -> bool:
        """O dia virou (ou é data especial): na primeira vez livre do dia, troca de chapéu."""
        gr = self.guarda_roupa
        troca = gr.troca_do_dia(self.colecao, self.dia, chapeu_do_dia(self._agora.date()),
                                self._fora_da_cabeca)
        if troca is None or not self.memoria.primeira_vez_hoje("dia_cena_data", self.dia):
            return False
        gr.troca = troca
        if self.diretora.iniciar(Evento.TROCAR_CHAPEU, self):
            return True
        gr.troca = None
        return False

    def _marco_passo(self) -> bool:
        """Um marco novo na memória ("décima vez que você me joga"): comenta, um por vez."""
        if self._t - self._marco_em < MARCO_GAP_S:
            return False
        p = self.memoria.marco_pendente()
        if p is None:
            return False
        nome, marco = p
        self._marco_em = self._t                     # (se não saiu, tenta de novo depois da folga)
        if not self.dizer(f"memoria_{nome}", quantos=marco):
            return False
        self.memoria.marco_comentado(nome, marco)
        return True

    # ------------------------------------------------------------ memória e segredos
    def definir_agora(self, agora: datetime) -> None:
        """O app informa a data e hora local a cada quadro (antes do `tick`)."""
        self._agora = agora
        self._agora_definido = True

    def _contar(self, nome: str, n: int = 1) -> None:
        self.memoria.contar(nome, n)

    def _segredos_passo(self, evento: str | None = None) -> None:
        """Confere os segredos (num evento ou na checagem de minuto); cada um que valeu dá o
        prêmio, que fica pendente até a cena."""
        for s in _segredos.checar(self.memoria, self._agora, evento, self.colecao.ganhos,
                                  self._sortear):
            tipo, id = s.premio
            if tipo == "chapeu":
                self.colecao.ganhar(id)

    @property
    def vinculo(self) -> Vinculo:
        """O vínculo da memória em uso (o app troca a `Memoria` pela da config)."""
        if self._vinculo.memoria is not self.memoria:
            self._vinculo = Vinculo(self.memoria)
        return self._vinculo

    @property
    def progressao(self) -> Progressao:
        """A progressão da memória em uso (como o `vinculo`)."""
        if self._progressao.memoria is not self.memoria:
            self._progressao = Progressao(self.memoria)
        return self._progressao

    def _progressao_passo(self) -> bool:
        """Na pausa: o grupo de itens que já pode chegar cai do alto numa caixa (gasta o
        `cruza`). Uma por vez; fechada, ela espera sem pressa e sem lembrete."""
        grupo = self.progressao.pendente()
        if grupo is None or any(getattr(s.obj, "brinde", False) for s in self._soltos.values()):
            return False
        orc = self.diretor.orcamento
        if not orc.pode("cruza", self._t, self.agitacao, self.economia):
            return False
        a, u, k = self.area, self._u(), self.k
        caixa = CaixaPapelao(_postagem.chegada_x(a, self._rng), a[1] + 4 * u, u, k)
        caixa.trazer(grupo)
        caixa.vy = 200 * k
        self._soltos[self.soltar(caixa)].fica = True
        orc.gastar("cruza", self._t)
        return True

    def _brinde_pousou(self, caixa: CaixaPapelao) -> None:
        novos = caixa.novos
        rotulo = rotulo_item(novos[0]) if len(novos) == 1 else texto("progressao.correio")
        self._reagir(Humor.ANIMADO, 1.2)
        self.olhar_ponto(caixa.x, caixa.y, 1.0)
        self.dizer("item_chegou", item=rotulo)

    def _abriu_brinde(self, caixa: CaixaPapelao) -> None:
        """A caixa de item novo abriu: os itens pulam para fora (do inventário) e passam a
        aparecer nele."""
        novos = caixa.tirar_novos()
        self.progressao.entregar(novos)
        u, k = self._u(), self.k
        for i, nome in enumerate(novos):
            obj = FABRICAS[nome][1](caixa.x, caixa.y - caixa.meia_h, u, k, self.area)
            if hasattr(obj, "cor"):
                obj.cor = self._rng.randrange(N_CORES)
            if hasattr(obj, "estampa"):
                obj.estampa = self._rng.randrange(N_ESTAMPAS)
            obj.vx, obj.vy = _postagem.pulo_para_fora(i, len(novos), k)
            ns = self._soltos[self.soltar(obj)]
            ns.do_menu = True
            ns.sem_carta_ate = self._t + 1.5         # o pulinho para fora não cai de volta

    def _memoria_passo(self) -> None:
        """A cada quadro: o dia de convivência, o sono em curso e a checagem dos segredos."""
        self.progressao.abrir(self.dia)               # antes do abrir_dia: quem já usava?
        self.vinculo.abrir_dia(self.dia)
        self.memoria.abrir_dia(self.dia)
        if self._sono == "dormindo":
            if self._dormiu_em is None:
                self._dormiu_em = self._t
            dur = self._t - self._dormiu_em
            if dur >= SONO_LONGO_S and self._sono_longo_dia is None:   # vale sem acordar
                self._sono_longo_dia = self.dia
                self.memoria.dormiu(dur, self.dia)
        elif self._dormiu_em is not None:                              # acordou
            # o sono longo conta no dia em que passou da meia hora (acordar depois da
            # meia-noite não vale outro dia); o maior sono seguido atualiza assim mesmo
            dia = self.dia if self._sono_longo_dia is None else self._sono_longo_dia
            self.memoria.dormiu(self._t - self._dormiu_em, dia)
            self._dormiu_em, self._sono_longo_dia = None, None
        if self._t >= self._segredos_em:
            self._segredos_em += SEGREDOS_S
            self._segredos_passo(None)

    def _chapeu_voo_passo(self) -> None:
        """Na hélice, o chapéu vai para a mão; de volta ao chão (ou à janela), para a cabeça."""
        estado = self.mundo.estado
        if estado == "helice" and self.chapeu.lugar == "cabeca":
            self.chapeu.para_mao()
        elif estado in ("chao", "janela") and self.chapeu.lugar == "mao":
            self.chapeu.para_cabeca()

    # ------------------------------------------------------------ skate
    def _perto_do_blip(self, gx: float, gy: float) -> bool:
        """Soltou encostado nele: até um corpo para o lado, do chão a dois corpos de altura."""
        chao = self.area[1] + self.area[3]
        return abs(gx - self.mundo.x) < self.lado and chao - 2 * self.lado <= gy <= chao + 4

    def _pode_receber(self) -> bool:
        """Dá para entregar algo a ele agora? (acordado, no chão, sem cena nem botão). Um micro
        em curso (piscar, coçar...) não segura a entrega: ele é interrompido."""
        ativa = self.diretora.ativa
        if not (self._sono == "acordado" and (ativa is None or e_micro(ativa)) and self._botao is None
                and self._chegada is None and not self._tela_cheia and self.mundo.estado == "chao"
                and not self.mundo.no_ar):
            return False
        if ativa is not None:
            self.diretora.cancelar("entrega")
        return True

    def _entregar_pipa(self, ident: int) -> bool:
        """O dono soltou a linha encostado nele: ele assume a linha e empina."""
        if not self._pode_receber():
            return False
        self.locutor.calar()
        self._reacao_humor, self._reacao_ate = None, 0.0
        self._pipa_entregue = ident
        if not self.diretora.iniciar(Evento.PIPA, self):
            self._pipa_entregue = None
            return False
        return True

    def _entregar_uso(self, ident: int) -> bool:
        """O dono soltou o item devagar encostado nele: ele brinca com esse (fora do sorteio e
        do orçamento: a pessoa provocou)."""
        if not self._pode_receber():
            return False
        self.locutor.calar()
        self._reacao_humor, self._reacao_ate = None, 0.0
        self.usos.entregar(ident)
        if self.diretora.iniciar(_usos.ENTREGA[self._soltos[ident].obj.nome], self):
            self.vinculo.ganhar("item", self.dia)
            return True
        self.usos.esquecer()
        return False

    def consumir_entregue(self) -> int | None:
        """O item que a pessoa entregou para a cena em curso (uma vez só)."""
        return self.usos.consumir()

    def consumir_pipa_entregue(self) -> int | None:
        ident, self._pipa_entregue = self._pipa_entregue, None
        return ident

    def empinar(self, ident: int) -> bool:
        """A linha vai para a mão dele (a cena PIPA chama)."""
        s = self._soltos.get(ident)
        if s is None or s.sumindo or not isinstance(s.obj, Pipa):
            return False
        o = s.obj
        o.pego = False
        o.avisos()                                   # a fala de "caiu" do soltar não vale
        o.comprimento = PIPA_LINHA * 26.0 * self._u()
        self.pipa_do_blip = ident
        o.segurar_linha(*self.ponto_da_mao("dir"))
        return True

    def largar_pipa(self) -> None:
        """Ele solta a linha: a pipa cai e a linha some num fade."""
        ident, self.pipa_do_blip = self.pipa_do_blip, None
        s = self._soltos.get(ident) if ident is not None else None
        if s is not None:
            s.obj.soltar_linha()

    def recolher_pipa(self, ident: int) -> None:
        """Recolheu a linha até a mão: a pipa volta para o inventário."""
        if self.pipa_do_blip == ident:
            self.largar_pipa()
        s = self._soltos.get(ident)
        if s is not None and not s.sumindo:
            s.sumindo = True

    def _pipa_blip_passo(self) -> None:
        ident = self.pipa_do_blip
        if ident is None:
            return
        s = self._soltos.get(ident)
        if s is None or s.sumindo or s.obj.pego:
            self.pipa_do_blip = None
            return
        s.obj.segurar_linha(*self.ponto_da_mao("dir"))

    def _entregar_skate(self, ident: int) -> None:
        """O dono entregou o skate: se ele pode (acordado, no chão, sem cena), sobe. A segunda
        entrega até 3 min depois de ele descer da primeira, com espaço e `cruza` no orçamento,
        vira a pista (gasta o `cruza`): a pessoa insistiu."""
        if not self._pode_receber():
            self._falar_solto("skate_depois", 0.5)
            return
        self.locutor.calar()
        self._reacao_humor, self._reacao_ate = None, 0.0
        orc = self.diretor.orcamento
        if (self.skate.vira_pista(self._t) and self.pode_pista()
                and orc.pode("cruza", self._t, self.agitacao, self.economia)):
            self.skate.entregar(ident, primeira=False)
            if self.diretora.iniciar(Evento.PISTA, self):
                orc.gastar("cruza", self._t)
                self.skate.pista_comecou()
                return
        self.skate.entregar(ident)
        self.diretora.iniciar(Evento.SKATE, self)

    def _pousou_no_skate(self) -> bool:
        """O dono largou o Blip em cima de um skate parado: ele já sobe e sai andando."""
        if self._sono != "acordado" or self.diretora.ativa is not None or self.mundo.estado != "chao":
            return False
        u = self._u()
        for ident, s in self._soltos.items():
            o = s.obj
            if (isinstance(o, Skate) and s.do_menu and not s.sumindo and not o.pego and o.no_chao
                    and o.em_repouso and abs(self.mundo.x - o.x) < SKATE_MEIO * u):
                self.skate.pousou(ident)
                self.locutor.calar()
                self._reacao_humor, self._reacao_ate = None, 0.0
                if not self.diretora.iniciar(Evento.SKATE, self):
                    self.skate.nao_comecou()
                    return False
                if self._rng.randrange(2) == 0:
                    self.dizer("skate_em_cima")
                return True
        return False

    def consumir_skate_ja_em_cima(self) -> bool:
        """A cena do skate pergunta uma vez se ele já está em cima (pula a caminhada)."""
        return self.skate.pegar_ja_em_cima()

    def skate_largado(self, so_parado: bool = False) -> int | None:
        """O skate do inventário que ele pode pegar: o recém-entregue ou um parado no chão."""
        e = self.skate.entregue
        if not so_parado and e is not None:
            s = self._soltos.get(e)
            if s is not None and not s.sumindo and not s.obj.pego:
                return e
        for ident, s in self._soltos.items():
            o = s.obj
            if isinstance(o, Skate) and s.do_menu and not s.sumindo and o.em_repouso:
                return ident
        return None

    def montar_skate(self, ident: int) -> dict | None:
        """Sobe no skate: ele sai da tela como solto e vai para os pés (o chão sobe junto)."""
        s = self._soltos.get(ident)
        if s is None or s.sumindo or s.obj.pego:
            return None
        self.objetos.tirar(ident)
        self.skate.montou()
        self._reservados.add("skate")
        self.mundo.altura_extra = (SKATE_ALTO + SKATE_DECK) * self._u()
        return self.segurar("skate", "pes", ja=True, rodas=0.0)

    def desmontar_skate(self, terminou: bool = False) -> int | None:
        """Desce: o skate volta a ser um objeto solto do inventário, no chão ao lado."""
        if "skate" not in self._reservados:
            return None
        self._reservados.discard("skate")
        self.mundo.altura_extra = 0.0
        if self._mao is not None and self._mao.nome == "skate":
            self._mao = None
        u = self._u()
        x = _skate.lugar_ao_descer(self.mundo.x, self.lado, self.area, SKATE_MEIO * u)
        sk = Skate(x, self.area[1] + self.area[3] - SKATE_ALTO * u, u, self.k)
        sk.no_chao = True
        ident = self.soltar(sk)
        self._soltos[ident].do_menu = True
        if self.skate.desceu(terminou, self._t):              # a volta antes de guardar: guarda em seguida
            self._soltos[ident].parado_s, self._soltos[ident].ja_andou = RECOLHE_S, True
        return ident

    # ------------------------------------------------------------ pista de skate
    def pode_pista(self) -> bool:
        """Cabe uma pista com espaço para embalar dos dois lados (o skate é o entregue)."""
        precisa = 2 * (PISTA_MEIO * self._u() + 2.5 * self.lado)
        return self.area[2] >= precisa

    def pista_na_tela(self) -> int | None:
        for ident, s in self._soltos.items():
            if isinstance(s.obj, Pista) and not s.sumindo:
                return ident
        return None

    def pedir_pista(self, x: float) -> int:
        """A pista encomendada: uma caixa que entra caindo pela borda de cima em x."""
        u = self._u()
        meia = PISTA_MEIO * u
        x = min(max(x, self.area[0] + meia), self.area[0] + self.area[2] - meia)
        ident = self.soltar(Pista(x, self.area[1], u, self.k))
        self._soltos[ident].fica = True
        return ident

    @property
    def altura_skate(self) -> float:
        return (SKATE_ALTO + SKATE_DECK) * self._u()

    def _skate_passando(self, s: _Solto) -> None:
        """Skate arremessado cruzando o Blip: susto, uma vez por passagem."""
        o = s.obj
        s.passou, assusta = _skate.susto(s.passou, abs(o.x - self.mundo.x), self.lado, o.pego, o.vx,
                                         self.k, o.y, self.area[1] + self.area[3])
        if not assusta:
            return
        if self._sono == "acordado" and self._reacao_humor is None:
            self._reagir(Humor.SURPRESO, 0.6)
            self.olhar_ponto(o.x, o.y, 0.8)

    def _atingido_passo(self, s: _Solto) -> None:
        """O item que a pessoa jogou pega nele: uma reação por arremesso (até ela pegar o item
        de novo). Bola e livro voltam (sem atravessar o corpo); o avião passa por cima dele
        abaixado. Reage só acordado, sem tela cheia, sem outra reação nem cena (um micro é
        interrompido)."""
        o = s.obj
        if o.pego or o.em_repouso:
            s.lancado = False
            return
        voando = isinstance(o, Aviao) and not o.pousou and not o.caindo
        if not _usos.atingiu(o.nome, o.x, o.y, o.vx, o.vy, voando, self.cabeca(), self.lado, self.k):
            return
        s.lancado = False
        de_onde = (o.x - 0.3 * o.vx, o.y - 0.3 * o.vy)
        if isinstance(o, Bola):
            o.chutar(-o.vx * _usos.REBOTE, -max(abs(o.vy) * _usos.REBOTE, 150.0 * self.k))
        elif isinstance(o, Livro):
            o.vx = -o.vx * _usos.REBOTE
            s.sem_bateu_ate = self._t + 2.0
        ativa = self.diretora.ativa
        if not (self._sono == "acordado" and not self._tela_cheia and self._reacao_humor is None
                and self._botao is None and (ativa is None or e_micro(ativa))):
            return
        if ativa is not None:
            self.diretora.cancelar("atingido")
        if isinstance(o, Bola):
            self._reagir(Humor.ERRO, TONTO_BOLA_S)
            self.animador.efeito(Efeito.REVIRAR)
            self._falar_solto("atingido_bola", 0.5)
        elif isinstance(o, Livro):
            self._reagir(Humor.SURPRESO, 0.8)
            self.olhar_ponto(*de_onde, 1.2)
            self._falar_solto("atingido_livro", 0.5)
        else:
            self.animador.abaixar(ABAIXA_S)

    def _nova_mancha(self, x: float, y: float, cor: int) -> bool:
        """Põe uma mancha onde a bomba estourou (dentro da área). Estourou no Blip: a mancha
        vai para o chão ao lado dele. Devolve se foi no Blip."""
        m, lado = self.mundo, self.lado
        r = MANCHA_RAIO * lado
        chao = self.area[1] + self.area[3]
        quase = abs(x - m.x) < lado and abs(y - (m.y - 0.5 * lado)) < 1.2 * lado
        if quase:
            x = m.x + (1.0 if x >= m.x else -1.0) * 0.8 * lado
            y = chao
        x = min(max(x, self.area[0] + 0.4 * r), self.area[0] + self.area[2] - 0.4 * r)
        y = min(max(y, self.area[1] + 0.4 * r), chao - 0.3 * r)
        self.manchas.nova(x, y, cor, self._rng.randrange(1 << 30))
        return quase

    def _tratar_avisos(self, s: _Solto) -> bool:
        """Esvazia os avisos do objeto: falas (só dos objetos do inventário), "acabou" (some e
        volta ao inventário, sem a fala de guardar). Devolve se algum aviso era fala."""
        falou = quase = False
        for aviso in s.obj.avisos():
            tipo = aviso[0]
            if tipo == "mancha":
                quase = self._nova_mancha(*aviso[1:])
            elif tipo == "fala" and quase:
                falou = True
                if s.do_menu and self._sono == "acordado" and not self._tela_cheia:
                    # quase acertou o Blip: ele reage, sem sorteio (dormindo, só fica a mancha)
                    self.locutor.calar()
                    self._reacao_humor = None
                    self._reagir(Humor.SURPRESO, 0.8)
                    if self.dizer("tinta_quase"):
                        self._fala_solto_em = self._t
            elif tipo == "fala" and aviso[1] == "livro_bateu" and self._t < s.sem_bateu_ate:
                pass                                 # o mesmo impacto que bateu nele: já reagiu
            elif tipo == "fala":
                falou = True
                if aviso[1] == "skate_kickflip":
                    self._contar("manobras")
                if s.do_menu:
                    self._falar_solto(aviso[1], aviso[2])
            elif tipo == "acabou" and not s.sumindo:
                s.sumindo = True
            elif tipo == "espalhar":
                self._espalhar(s.obj)
            elif tipo == "novos":
                self._abriu_brinde(s.obj)
            elif tipo == "pousou" and getattr(s.obj, "brinde", False):
                self._brinde_pousou(s.obj)
            elif tipo == "pousou":
                g = ("presente_chegou" if aviso[1:] == ("presente",)
                     else "caixa_chegou" if isinstance(s.obj, CaixaPapelao) else "carta_chegou")
                self._fala_rede(g, nome=s.obj.de)
            elif tipo == "rasgou":
                if getattr(s.obj, "de", ""):
                    self._fala_rede("presente_rasgou", provocada=True, nome=s.obj.de)
                else:
                    self._falar_solto("presente_rasgou", 0.8)
            elif tipo == "saiu" and isinstance(s.obj, Aviao):
                self._aviao_saiu(s)
        return falou

    def _falar_solto(self, gatilho: str, chance: float = 1.0) -> None:
        """Comenta o que o dono fez com um objeto: sem atropelar fala em curso, com folga
        entre uma e outra e só às vezes."""
        if self.falando or self._t - self._fala_solto_em < SOLTO_FALA_GAP_S:
            return
        if chance < 1.0 and self._rng.random() >= chance:
            return
        if self.dizer(gatilho):
            self._fala_solto_em = self._t

    def _limpar_aderecos(self) -> None:
        if self.largar_no_chao() is None:            # o da pessoa fica no chão; o do bolso some
            self.guardar()
        for s in self._soltos.values():
            if not s.do_menu and not s.fica:   # os do inventário só somem quando o dono guarda
                s.sumindo = True

    # ------------------------------------------------------------ recolher o que ficou no chão
    def _contar_esquecidos(self, dt: float) -> None:
        chao = self.area[1] + self.area[3] - 0.5 * self.lado
        self.objetos.contar_esquecidos(
            dt, chao, lambda i: self.linhas_pipa.tem(i) or i == self.pipa_do_blip)

    def item_esquecido(self) -> int | None:
        """O item há mais tempo esquecido, se já passou de RECOLHE_S. O que está a até PERTO_L
        dele só conta com a pessoa ausente há ARRUMA_S: ele arruma antes de cochilar."""
        ausente = min(self._parado, self.atividade.ocioso) >= ARRUMA_S
        return self.objetos.item_esquecido(RECOLHE_S, self.mundo.x, PERTO_L * self.lado, ausente)

    def item_perto(self, nome: str | None = None, lados: float = PERTO_L) -> int | None:
        """O item do inventário (`nome`, ou qualquer um) parado no chão a até `lados` dele."""
        return self.objetos.perto(nome, self.mundo.x, lados * self.lado)

    def ainda_esquecido(self, ident: int) -> bool:
        return self.objetos.ainda_esquecido(ident)

    def zerar_esquecido(self, ident: int) -> None:
        self.objetos.zerar_esquecido(ident)

    def consumir_guardar_alvo(self) -> int | None:
        ident, self._guardar_alvo = self._guardar_alvo, None
        return ident

    def _recolher_passo(self) -> bool:
        """Livre e com algo esquecido há 40 s: vai recolher (às vezes anda no skate antes).
        É deslocamento que ele começa sozinho: cada começo gasta um `anda` do orçamento do
        diretor; sem orçamento, o item espera."""
        if (not self.livre or self.mundo.estado != "chao" or self._arrasto is not None
                or self._t < self._recolher_em):
            return False
        ident = self.item_esquecido()
        if ident is None:
            return False
        orc = self.diretor.orcamento
        if not orc.pode("anda", self._t, self.agitacao, self.economia):
            return False
        s = self._soltos[ident]
        if isinstance(s.obj, Chapeu) and self.chapeu.lugar == "fora":    # sem chapéu: veste
            if self._buscar(ident):
                return self._recolher_comecou()
            return False
        if isinstance(s.obj, Skate) and not s.ja_andou and self._rng.random() < SKATE_ANTES:
            self.skate.volta_antes_de_guardar(ident)
            if self.diretora.iniciar(Evento.SKATE, self):
                return self._recolher_comecou()
            self.skate.nao_comecou()
            return False
        self._guardar_alvo = ident
        if self.diretora.iniciar(Evento.GUARDAR, self):
            return self._recolher_comecou()
        self._guardar_alvo = None
        return False

    def _recolher_comecou(self) -> bool:
        self._recolhendo = True
        self.diretor.orcamento.gastar("anda", self._t)
        return True

    def recolher_item(self, ident: int) -> bool:
        """Pega o item do chão: some da tela, aparece um instante na mão e volta ao inventário
        (a cena chama guardar() depois)."""
        s = self._soltos.get(ident)
        if s is None or s.sumindo or s.obj.pego:
            return False
        o = s.obj
        self.objetos.tirar(ident)
        if isinstance(o, Chapeu):
            self.segurar(o.nome, "dir", modelo=o.modelo)
        else:
            self.segurar(o.nome, "dir")
        if self._rng.random() < 0.5:
            self.dizer("guarda_item")
        return True

    def _aderecos_passo(self, dt: float) -> None:
        self.objetos.passo_mao(dt)
        self._contar_esquecidos(dt)
        for ident in list(self._soltos):
            s = self._soltos.get(ident)
            if s is None:                            # foi para dentro de uma carta neste quadro
                continue
            s.obj.passo(dt, self.area)
            self._tratar_avisos(s)
            o = s.obj
            if (not s.sumindo and (s.do_menu or s.fica) and correio.cabe(o.nome) and not o.pego
                    and not o.em_repouso and self._t >= s.sem_carta_ate
                    and self._por_dentro(ident, s, o.x, o.y)):
                continue                             # jogado, caiu dentro de uma carta ou caixa aberta
            if (isinstance(o, PapelPresente) and s.do_menu and not s.sumindo and not o.pego
                    and not o.em_repouso and self._t >= s.sem_carta_ate and self._embrulhar(ident, s)):
                continue                             # embrulhou uma caixa fechada
            if s.do_menu and isinstance(s.obj, Skate):
                self._skate_passando(s)
            elif s.lancado:
                self._atingido_passo(s)
            if s.sumindo:
                s.alfa -= dt / SUMIR_SOLTO_S
                if s.alfa <= 0:
                    del self._soltos[ident]

    # ------------------------------------------------------------ linha da pipa
    def _linhas_passo(self, dt: float) -> None:
        self.linhas_pipa.passo(dt, self._soltos, self.pipa_do_blip, lambda o: isinstance(o, Pipa))

    def pipa_da_linha(self, lid: int) -> int | None:
        """A pipa (id do solto) presa à linha viva `lid`."""
        return self.linhas_pipa.da_linha(lid)

    def clicar_linha(self, lid: int, gx: float, gy: float) -> str:
        """Clique na linha: corta a do Blip, agarra a solta. Devolve "cortou", "agarrou" ou ""."""
        ident = self.pipa_da_linha(lid)
        if ident is None:
            return ""
        lp, s = self.linhas_pipa, self._soltos.get(ident)
        if s is None or s.sumindo:
            return ""
        o = s.obj
        self._interagiu()
        dono = lp.dono(ident)
        if dono == "blip":
            cx, cy = lp.cortar(ident, gx, gy)
            o.cortar((cx, cy))
            self.pipa_do_blip = None
            if self.diretora.ativa is not None:
                self.diretora.cancelar("corte")
            if self._sono == "acordado":
                self.locutor.calar()
                self._reacao_humor = None
                self._reagir(Humor.SURPRESO, 0.8)
                self.dizer("pipa_cortou")
            return "cortou"
        if dono == "solta" and s.do_menu:
            self._arrasto = _Arrasto(ident, gx, gy, True)
            o.pegar(gx, gy)
            lp.agarrar(ident, gx, gy)
            return "agarrou"
        return ""

    def linhas(self) -> list[Linha]:
        return self.linhas_pipa.copias()

    def _saida_aderecos(self, q: Quadro) -> tuple[tuple | None, list[Solto]]:
        mao = None
        m = self._mao
        if m is not None:
            (ex, ey), (dx, dy) = q.maos
            px, py = {"esq": (ex, ey), "dir": (dx, dy),
                      "pes": (CENTRO_X, BASE_U + SKATE_DECK - q.bob)}.get(m.qual, ((ex + dx) / 2, (ey + dy) / 2))
            mao = (m.nome, m.estado, (px + m.desloc[0], py + m.desloc[1]))
        soltos = []
        for ident, s in self._soltos.items():
            o = s.obj
            est = {"alfa": max(0.0, s.alfa), "angulo": o.angulo, **o.estado_desenho()}
            soltos.append(Solto(ident, o.nome, o.x, o.y, o.angulo, est))
        return mao, soltos

    # ------------------------------------------------------------ correio
    def botao_direito_solto(self, ident: int) -> None:
        """Botão direito num objeto solto: carta e papel abrem o balão deles (o app mostra),
        a caixinha do correio abre; o resto volta ao inventário."""
        s = self._soltos.get(ident)
        if s is None or s.sumindo:
            return
        o = s.obj
        if isinstance(o, Aviao) and o.de:
            if o.pousou:
                self._desdobrar(ident)
        elif o.menu == "abrir":
            self.clicar_solto(ident, o.x, o.y)
        elif o.menu in ("destinos", "escrever", "rabiscar") and not getattr(o, "enviando", False):
            self._interagiu()
            self.objetos.soltar_arrasto(ident)
            self._pedido_menu = (ident, o.menu)
        elif s.do_menu:
            self.guardar_solto(ident)
        elif s.fica and not isinstance(o, Pista):     # o que veio de outro Blip: some
            self.jogar_fora(ident)

    def consumir_pedido_menu(self) -> tuple[int | None, str] | None:
        """O balão que o app tem de abrir: (solto, "destinos"/"escrever") ou (None, "nome")."""
        p, self._pedido_menu = self._pedido_menu, None
        return p

    def info_solto(self, ident: int) -> dict | None:
        """O que o balão de um objeto precisa saber dele."""
        s = self._soltos.get(ident)
        if s is None or s.sumindo:
            return None
        o = s.obj
        return {"nome": o.nome, "texto": getattr(o, "texto", ""), "de": getattr(o, "de", ""),
                "do_menu": s.do_menu, "conteudo": len(getattr(o, "conteudo", [])),
                "caixa": (o.x, o.y), "pontos": getattr(o, "pontos", ""),
                "embrulho": getattr(o, "embrulho", None)}

    def rabiscar(self, ident: int, pontos: str) -> None:
        """O balão de rabiscar fechou: guarda o desenho (só no rabisco daqui)."""
        s = self._soltos.get(ident)
        if s is not None and isinstance(s.obj, Rabisco) and not s.obj.de:
            s.obj.pontos = grade_rabisco.conferir(pontos)

    def rabisco_visto(self, ident: int) -> None:
        """Fechou o balão do rabisco que veio de outro Blip."""
        s = self._soltos.get(ident)
        if s is not None and isinstance(s.obj, Rabisco) and s.obj.de:
            self._fala_rede("rabisco_visto", provocada=True, nome=s.obj.de)

    def embrulho_de(self, ident: int) -> int | None:
        """A estampa do papel de presente da caixa (None: não está embrulhada)."""
        s = self._soltos.get(ident)
        return getattr(s.obj, "embrulho", None) if s is not None else None

    def escrever_papel(self, ident: int, texto: str) -> None:
        s = self._soltos.get(ident)
        if s is not None and isinstance(s.obj, Papel) and not s.obj.de:
            s.obj.texto = correio.limpar_texto(texto)

    def jogar_fora(self, ident: int) -> None:
        """O que veio de outro Blip some; o do inventário volta para ele."""
        s = self._soltos.get(ident)
        if s is None or s.sumindo:
            return
        if s.do_menu:
            self.guardar_solto(ident)
        else:
            s.sumindo = True

    def esvaziar_carta(self, ident: int) -> None:
        """Esvazia a carta ou a caixa: o que tem pula para fora."""
        s = self._soltos.get(ident)
        if (s is not None and isinstance(s.obj, (Carta, CaixaPapelao)) and not s.sumindo
                and getattr(s.obj, "embrulho", None) is None):     # presente: rasga antes
            self._espalhar(s.obj)

    def enviar_carta(self, ident: int) -> list[dict] | None:
        """A carta (ou a caixa) vai para a rede: devolve os itens (o app manda) e ela sobe e
        some."""
        s = self._soltos.get(ident)
        if s is None or s.sumindo or not isinstance(s.obj, (Carta, CaixaPapelao)) or s.obj.enviando:
            return None
        self.objetos.soltar_arrasto(ident)
        itens = [dict(i) for i in s.obj.conteudo]
        s.obj.enviar()
        self._interagiu()
        self.olhar_ponto(s.obj.x, s.obj.y - self.lado, 1.5)
        return itens

    def carta_resultado(self, ok: bool, rotulo: str, tipo: str = "carta") -> None:
        """O app avisa se a carta (caixa, avião) chegou no outro PC."""
        self._fala_rede(_postagem.gatilho_resultado(ok, tipo), provocada=True, nome=rotulo)

    def _esperando(self) -> int:
        """Quantas coisas de fora estão na tela esperando abrir."""
        return _postagem.esperando(self._soltos.values())

    def chegou_carta(self, de: str, itens: list[dict], tipo: str = "carta", presente: int | None = None) -> bool:
        """Chegou algo de outro Blip: a carta ou a caixa cai do alto num lugar sorteado; o
        aviãozinho entra voando por uma borda. False se já tem coisa demais esperando."""
        if self._esperando() >= MAX_CAIXINHAS:
            return False
        a, u, k = self.area, self._u(), self.k
        de = correio.limpar_nome(de) or "alguém"
        itens = [i for i in (correio.conferir_item(d) for d in itens) if i is not None]
        if tipo == "aviao":
            papel = next((i for i in itens if i["tipo"] == "papel"), {"texto": ""})
            sentido, x, y = _postagem.chegada_aviao(a, k, self._rng)
            av = Aviao(x, y, sentido, k, a)
            av.entrar()
            av.de, av.texto = de, papel.get("texto", "")
            ident = self.soltar(av)
            self._soltos[ident].fica = True
            self._fala_rede("aviao_chegou", nome=de)
            self._contar("cartas")
            return True
        x = _postagem.chegada_x(a, self._rng)
        obj = CaixaPapelao(x, a[1] + 4 * u, u, k) if tipo == "caixa" else Carta(x, a[1] + 4 * u, u, k)
        obj.de = de
        obj.conteudo = itens
        if presente is not None and isinstance(obj, CaixaPapelao):
            obj.embrulhar(presente)
        obj.vy = 200 * k
        ident = self.soltar(obj)
        self._soltos[ident].fica = True
        self._contar("cartas")
        return True

    def _por_dentro(self, ident: int, s: _Solto, gx: float, gy: float) -> bool:
        """Soltou (ou jogou) um objeto em cima de uma carta ou caixa aberta que o aceita: vai
        para dentro. A carta só aceita papel; a caixa, tudo menos outra caixa."""
        if ident == self.pipa_do_blip or s.sumindo:
            return False
        for cid, c in self._soltos.items():
            dentro = c.obj
            if (cid == ident or c.sumindo or not isinstance(dentro, (Carta, CaixaPapelao))
                    or not dentro.aberta or dentro.enviando or not dentro.acerta(gx, gy)
                    or not correio.cabe_em(dentro.nome, s.obj.nome)):
                continue
            item = correio.do_objeto(s.obj)
            if item is None:
                return False
            item["_menu"] = s.do_menu
            if getattr(s.obj, "de", ""):
                item["_de"] = s.obj.de
            if not dentro.por(item):
                return False
            self.objetos.tirar(ident)
            self._interagiu()
            self.olhar_ponto(dentro.x, dentro.y, 1.0)
            if s.do_menu:
                self._falar_solto("caixa_pos" if isinstance(dentro, CaixaPapelao) else "carta_pos", 0.6)
            return True
        return False

    def _embrulhar(self, ident: int, s: _Solto) -> bool:
        """O papel de presente caiu numa caixa fechada: ela vira presente e o papel volta ao
        inventário."""
        o = s.obj
        for cid, c in self._soltos.items():
            caixa = c.obj
            if (cid == ident or c.sumindo or not isinstance(caixa, CaixaPapelao)
                    or not caixa.acerta(o.x, o.y) or not caixa.embrulhar(o.estampa)):
                continue
            self.objetos.tirar(ident)
            self._interagiu()
            self.olhar_ponto(caixa.x, caixa.y, 1.0)
            self._falar_solto("presente_embrulhou", 1.0)
            return True
        return False

    def _espalhar(self, dentro) -> None:
        """O que está na carta (ou caixa) pula para fora (o do inventário volta a ser do
        inventário). A bomba de tinta que veio de outro Blip sai voando e estoura num lugar
        qualquer da tela."""
        itens = dentro.tirar_tudo()
        u, k, a = self._u(), self.k, self.area
        for i, item in enumerate(itens):
            d = dict(item)
            if dentro.de:
                d.setdefault("_de", dentro.de)
            obj = correio.criar(d, dentro.x, dentro.y, u, k, a)
            if obj is None:
                continue
            obj.vx, obj.vy = _postagem.pulo_para_fora(i, len(itens), k)
            if isinstance(obj, Aviao):
                obj.x0, obj.y0, obj.t = obj.x, obj.y - 20 * k, 0.0
            nid = self.soltar(obj)
            ns = self._soltos[nid]
            ns.do_menu = bool(d.get("_menu"))
            ns.sem_carta_ate = self._t + 1.5         # o pulinho para fora não cai de volta
            ns.fica = not ns.do_menu
            if isinstance(obj, BombaTinta) and d.get("_de") and not ns.do_menu:
                obj.lancar_ate(*_postagem.alvo_bomba(a, k, self._rng))
        if itens and dentro.de:
            self._fala_rede(_postagem.gatilho_leitura(itens, isinstance(dentro, CaixaPapelao)),
                            provocada=True, nome=dentro.de)

    # ------------------------------------------------------------ aviãozinho pela rede
    def mandar_aviao(self, ident: int, par: str, rotulo: str) -> bool:
        """O papel vira aviãozinho para `par`: o Blip dobra e joga para fora da tela (se não
        puder agora, o papel mesmo sai voando). Quando passa da borda, vai para a rede."""
        s = self._soltos.get(ident)
        if s is None or s.sumindo or not isinstance(s.obj, Papel) or s.obj.de:
            return False
        self.objetos.soltar_arrasto(ident)
        o = s.obj
        del self._soltos[ident]
        self._interagiu()
        self.postagem.preparar_aviao(par, rotulo, o.texto)
        self.locutor.calar()
        if self.diretora.ativa is not None:
            self.diretora.cancelar("clique")
        pode = (self._sono == "acordado" and self._botao is None and self._chegada is None
                and not self._tela_cheia and self.mundo.estado in ("chao", "janela") and not self.mundo.no_ar)
        if not (pode and self.diretora.iniciar(Evento.AVIAO_REDE, self)):
            self.lancar_aviao_rede(o.x, o.y, self._lado_da_borda(o.x))
        return True

    def _lado_da_borda(self, x: float) -> float:
        """Para que lado fica a borda da tela mais perto de x."""
        a = self.area
        return -1.0 if x - a[0] < a[0] + a[2] - x else 1.0

    def lado_do_aviao(self) -> float:
        """A cena pergunta para que lado jogar: para a borda mais perto dele."""
        return self._lado_da_borda(self.mundo.x)

    def lancar_aviao_rede(self, x: float, y: float, sentido: float) -> int | None:
        """Solta o aviãozinho que vai para outro PC (a cena chama na hora de jogar)."""
        envio = self.postagem.pegar_aviao()
        if envio is None:
            return None
        av = Aviao(x, y, sentido, self.k, self.area)
        av.sair()
        av.texto = envio["texto"]
        av._envio = envio
        return self.soltar(av)

    def _aviao_saiu(self, s: _Solto) -> None:
        s.sumindo = True
        s.alfa = 0.0
        self.postagem.aviao_saiu(getattr(s.obj, "_envio", None))

    def consumir_envios(self) -> list[tuple[str, str, list[dict], str]]:
        """O que já pode ir para a rede: (par, tipo, itens, rótulo). O app manda."""
        return self.postagem.prontos()

    def avisos(self) -> list[tuple]:
        """A fila do que o app tem de fazer neste quadro (lida uma vez, esvazia):
        ("envio", par, tipo, itens, rótulo) — mandar pela rede; ("menu", solto|None, tipo) —
        abrir o balão ("destinos", "escrever", "rabiscar" ou, sem objeto, "nome")."""
        fila: list[tuple] = [("envio", *e) for e in self.consumir_envios()]
        p = self.consumir_pedido_menu()
        if p is not None:
            fila.append(("menu", *p))
        if self.consumir_primeira_feita():
            fila.append(("primeira_feita",))
        return fila

    def _desdobrar(self, ident: int) -> None:
        """O aviãozinho de outro Blip vira papel de novo e abre para ler."""
        s = self._soltos.get(ident)
        if s is None or s.sumindo or not isinstance(s.obj, Aviao):
            return
        av = s.obj
        del self._soltos[ident]
        papel = Papel(av.x, av.y - 6 * self.k, self._u(), self.k)
        papel.texto, papel.de = av.texto, av.de
        papel.vy = -PAPEL_PULO_DESDOBRA * self.k
        nid = self.soltar(papel)
        self._soltos[nid].fica = True
        self._interagiu()
        self.olhar_ponto(av.x, av.y, 1.0)
        self._pedido_menu = (nid, "escrever")

    # ------------------------------------------------------------ rede
    def definir_rede(self, pares: list[tuple], ativa: bool = True) -> None:
        """Os outros Blips na rede agora: (id, rótulo) ou (id, rótulo, estado). Quem é novo
        pode render um comentário; quem mudou de estado (foi dormir, dançar...) também."""
        self.rede_ativa = bool(ativa)
        self.pares_rede = [(str(p[0]), _vizinhos.rotulo(p[1])) for p in pares]
        for aviso in self.vizinhos.ver(self._t, pares, self.dia, self.colecao.ganhos):
            if aviso[0] == "fala":
                self._fala_rede(aviso[1], **aviso[2])
            elif aviso[0] == "dancar":               # o do outro está dançando: dança junto
                self._cena_pendente = (Evento.DANCAR, self._t + CENA_PENDENTE_S)

    @property
    def chapeu_rede(self) -> str:
        """O chapéu que vai no anúncio da rede: só se estiver na cabeça ou na mão."""
        c = self.chapeu
        return c.modelo if c.lugar in ("cabeca", "mao") else ""

    @property
    def estado_rede(self) -> str:
        """O que ele está fazendo, como vai no anúncio da rede (uma palavra, ou "")."""
        if self._sono == "dormindo":
            return "dormindo"
        ev = self.diretora.ativa
        if ev == Evento.OCASIAO and self.ocasiao is not None:
            return "dancando" if getattr(self.ocasiao, "roteiro", "") == "dancar" else ""
        if ev in (Evento.SKATE, Evento.PISTA) or self._reservados & {"skate"}:
            return "skate"
        if self.mundo.estado == "helice" or ev in (Evento.PASSEIO_VOANDO, Evento.VOO_CURTO):
            return "voando"
        return {Evento.DANCAR: "dancando", Evento.LIVRO: "lendo", Evento.PIPA: "pipa",
                Evento.CAFE: "cafe", Evento.BOLA: "bola"}.get(ev, "")

    def _fala_rede(self, gatilho: str, provocada: bool = False, **valores) -> None:
        """Fala sobre a rede ou o correio: espera ele estar livre (sem atropelar cena nem fala).
        A que chegou sozinha (carta, vizinho, resultado do envio) espera também a pausa; a que
        responde ao que a pessoa acabou de fazer (`provocada`: abriu, rasgou, deu o nome) não."""
        self._falas_pendentes = [p for p in self._falas_pendentes if p[0] != gatilho]
        self._falas_pendentes.append((gatilho, valores, self._t + FALA_PENDENTE_S, provocada))

    def definir_nome(self, nome: str, perguntar: bool = False) -> None:
        """O nome que a pessoa escolheu (da config). Sem nome e `perguntar`: ele pergunta."""
        self.nome_rede = correio.limpar_nome(nome)
        if not self.nome_rede and perguntar and self._nome_fase == "nada":
            self._nome_fase, self._nome_em = "esperando", self._t + PERGUNTA_NOME_S

    def pedir_nome_agora(self) -> None:
        """Bandeja: "Meu nome na rede..." abre o balão já."""
        self._pedido_menu = (None, "nome")

    def nome_escolhido(self, nome: str) -> None:
        nome = correio.limpar_nome(nome)
        if not nome:
            return
        self.nome_rede = nome
        self._nome_fase = "feito"
        self._fala_rede("nome_ok", provocada=True, nome=nome)

    def _rede_passo(self) -> None:
        t = self._t
        self._falas_pendentes = [p for p in self._falas_pendentes if p[2] > t]
        if (self._nome_fase == "esperando" and t >= self._nome_em and self.livre and self.pausa
                and not self.silenciado):
            if self.dizer("pergunta_nome"):
                self._nome_fase = "falando"
        elif self._nome_fase == "falando" and not self.locutor.falando:
            self._nome_fase = "feito"
            self.locutor.calar()                 # o balão de escrever toma o lugar da pergunta
            self._pedido_menu = (None, "nome")
        if self._falas_pendentes and self.livre:
            i = next((i for i, p in enumerate(self._falas_pendentes) if p[3] or self.pausa), None)
            if i is not None:
                gatilho, valores, _, _ = self._falas_pendentes.pop(i)
                self.dizer(gatilho, **valores)
        cp = self._cena_pendente
        if cp is not None and (t > cp[1] or self._sono != "acordado"):
            self._cena_pendente = None
        elif cp is not None and self.livre and self.pausa and not self._falas_pendentes:
            self._cena_pendente = None
            self.diretora.iniciar(cp[0], self)

    # ------------------------------------------------------------ comandos
    def silenciar(self, sim: bool) -> None:
        self.silenciado = bool(sim)
        if self.silenciado:
            self.locutor.calar()

    def sossegar(self, sim: bool) -> None:
        """Bandeja: por 1 hora nada começa nem é dito sozinho (o que a pessoa provoca vale)."""
        if not sim:
            self.sossego.desligar()
            return
        self.sossego.ligar(self._t)
        self.locutor.calar()
        if self.diretora.ativa is not None:
            self.diretora.cancelar("sossego")

    @property
    def sossego_restante(self) -> float:
        return self.sossego.restante(self._t)

    def definir_frequencia(self, nome: str) -> None:
        self._freq = nome if nome in INTERVALO_FALA else "normal"
        self.folego.frequencia = self._freq
        self._falta = self._intervalo() * self._mult

    def definir_sinais(self, volume: float | None = None, caps: bool | None = None,
                       copias: int | None = None, spotify: bool | None = None,
                       microfone: bool | None = None, camera: bool | None = None,
                       aviso: str | None = None) -> None:
        """Leitura do sistema (a cada ~1 s): volume mestre 0..1, Caps Lock ligado, número de
        sequência da área de transferência; microfone/câmera em uso e o estado de avisos do
        Windows vão para o recolhimento. None = não conseguiu ler."""
        self.recolhimento.definir_sinais(microfone, camera, aviso)
        t, o = self._t, self.ocasioes
        o.volume(t, volume)
        if caps is not None:
            o.caps(t, caps)
        o.copias(t, copias)
        o.spotify(t, spotify)

    def definir_agitacao(self, nome: str) -> None:
        self.agitacao = nome

    def definir_area(self, area, monitor=None) -> None:
        self.area = tuple(float(v) for v in area)
        self.monitor = tuple(float(v) for v in monitor) if monitor else self.area
        self.mundo.definir_area(self.area, self.monitor)

    def definir_lado(self, lado: float) -> None:
        self.lado = float(lado)
        self.mundo.definir_lado(self.lado)

    def chamar(self) -> None:
        if self.atualizando:
            return
        self.caixa = None
        self.diretora.cancelar("chamar")
        self._botao = None
        self._sono = "acordado"
        self._parado = 0.0
        self._chegar("chamado")

    def _chegar(self, motivo: str) -> None:
        self.mundo.colocar(self.area[0] + self.area[2] / 2)
        self.mundo.sumir(1.0, "baixo", ja=True)
        self._chegada = motivo
        self._chegada_espera = CHEGADA_ESPERA_S
        self._espiada = 0.0

    def abrir_caixa(self) -> None:
        """Abertura do app: em vez de subir pela borda, chega numa caixa que cai do alto."""
        x = self.area[0] + self.area[2] / 2
        self.mundo.colocar(x)
        self.mundo.sumir(1.0, "baixo", ja=True)
        self.caixa = Caixa(self.mundo.x, self.mundo.y, self.area[1] - 0.2 * self.lado, self.lado, self._rng)
        self._chegada = "caixa"
        self._chegada_espera = 0.0

    # ------------------------------------------------------------ primeira vez (primeira_vez.py)
    def iniciar_primeira_vez(self) -> None:
        """A primeira abertura: escondido até a caixa cair (fora da tela cheia e da reunião);
        ela abre e joga ele para fora desligado; só liga com o clique ou a bandeja."""
        self.esperar_abertura()
        self.primeira = PrimeiraVez()
        self._chegada = "primeira"

    @property
    def pode_ligar(self) -> bool:
        """A bandeja mostra "Ligar o Blip" (ele está desligado, esperando o clique)."""
        p = self.primeira
        return p is not None and p.estado in ("caixa_caindo", "desligado")

    def ligar_blip(self) -> None:
        """O clique nele na caixa ou "Ligar o Blip" na bandeja."""
        if self.pode_ligar:
            if self.caixa is not None:
                self.caixa.abrir()
            self.primeira.ligar()

    def _primeira_passo(self, dt: float) -> None:
        p = self.primeira
        if p is None:
            return
        for aviso in p.passo(dt, quieto=self._tela_cheia or self.recolhimento.quieto):
            if aviso == "cair":                             # a caixa cai de lado: ele pousa no meio
                self._lado_jogo = -1 if self._rng.randrange(2) else 1
                x = self.area[0] + self.area[2] / 2 - self._lado_jogo * CAIXA_JOGA_DX * self.k
                self.mundo.colocar(x)
                self.mundo.sumir(1.0, "baixo", ja=True)
                self.caixa = Caixa(self.mundo.x, self.mundo.y, self.area[1] - 0.2 * self.lado, self.lado,
                                   self._rng, quieta=True)
            elif aviso == "led":
                self.animador.acender_led(0.9)              # devagar: nada de alarme
            elif aviso == "ligou":                          # só o projetor: o visor continua apagado
                self.animador.acender_led(LIGANDO_S)
            elif aviso == "acordar":
                self._acordar_primeira()
        if p.estado == "acordando" and self.diretora.ativa is None and self._chegada in ("primeira_cena", None):
            p.terminar()
            self._chegada = None
            self._primeira_feita = True
            self.primeira = None

    def _jogar_da_caixa(self, cx: Caixa) -> None:
        """A caixa da primeira vez abriu: o isopor joga ele para fora, desligado (sem o pulo
        dele, sem susto): cai de lado no chão e fica ali até o clique."""
        m = self.mundo
        m.colocar(cx.x)
        m.y = cx.y - 0.4 * self.lado
        m.sumir(0.0, ja=True)
        m.saltar(self._lado_jogo * CAIXA_JOGA_VX * self.k, -CAIXA_JOGA_VY * self.k)

    def _acordar_primeira(self) -> None:
        """O painel recolheu: agora ele liga de verdade (a cena da primeira vez)."""
        self._chegada = "primeira_cena"
        if not self.diretora.iniciar(_cenas_entrada.EVENTOS["primeira_vez"], self):
            self._chegada = None

    def consumir_primeira_feita(self) -> bool:
        """O app grava `primeira_vez_feita` uma vez só."""
        feita, self._primeira_feita = self._primeira_feita, False
        return feita

    def esperar_abertura(self) -> None:
        """O app ainda não leu a tela e os sinais: escondido até escolher a entrada."""
        self.diretora.cancelar("entrada")
        self.mundo.sumir(1.0, "baixo", ja=True)
        self._chegada = "esperando"

    def abrir(self, entrada: str, dias_fora: int = 0) -> None:
        """Abertura do app com a entrada que o `Entradas` escolheu (entradas.py): a cena dela
        (cenas_entrada.py) roda e o diretor espera ela acabar; `aparecer` é só aparecer, e a
        caixa continua a da ocasião (versão nova). Depois de alguns dias fora, a fala da
        entrada vira a de reencontro (ritmo.py)."""
        self.reencontro_dias = _reencontro_dias(dias_fora) and not entrada.startswith("caixa")
        if entrada.startswith("caixa"):
            self.abrir_caixa()
            self._fala_caixa = _cenas_entrada.FALA_DA_CAIXA.get(entrada)
            return
        self.caixa = None
        self.diretora.cancelar("entrada")
        self._espiada = 0.0
        if self._tela_cheia:                         # some na tela cheia: volta espiando no fim dela
            self._chegada = None
            self.mundo.sumir(1.0, "baixo", ja=True)
            return
        ev = _cenas_entrada.EVENTOS.get(entrada)
        self._chegada = None if ev is None else "entrada"
        if ev is None or not self.diretora.iniciar(ev, self):
            self._chegada = None
            self.reencontro_dias = False             # só aparecer (quieto): sem fala
            self.mundo.colocar(self.area[0] + self.area[2] / 2)
            self.mundo.sumir(0.0, ja=True)

    def clicar_caixa(self, gx: float, gy: float) -> bool:
        if self.caixa is None or not self.caixa.acerta(gx, gy):
            return False
        if self.primeira is not None:                # a primeira vez: o clique liga
            self.ligar_blip()
            return True
        self.caixa.abrir()
        return True

    def _caixa_passo(self, dt: float) -> None:
        cx = self.caixa
        if cx is None:
            return
        if cx.quieta:                            # a primeira vez: sai desligado, ninguém fala
            if cx.passo(dt) and self.primeira is not None:
                self._jogar_da_caixa(cx)
                self.primeira.caixa_abriu()
            if cx.acabou:
                self.caixa = None
            return
        if cx.passo(dt):                         # abriu: ele pula para fora
            self.mundo.colocar(cx.x)
            self.mundo.y = cx.y - 0.4 * self.lado
            self.mundo.sumir(0.0, ja=True)
            lado = -1 if self._rng.randrange(2) else 1
            self.mundo.saltar(lado * 260 * self.k, -900 * self.k)
            self._chegada = None
            self.animador.pular()
            self._reagir(Humor.SURPRESO, 0.6)
            anuncio = self.versao.pegar_anuncio()
            fala, self._fala_caixa = self._fala_caixa, None
            if anuncio is not None:
                self.dizer(anuncio)
            elif not ((fala and self.dizer(fala)) or self.dizer("caixa")):
                self.dizer("abrir")
        if cx.acabou:
            self.caixa = None

    def dizer(self, gatilho: str, **valores) -> bool:
        """Diz uma fala do gatilho. `{nome}`, `{nomes}`, `{quantos}` e `{eu}` no texto viram os
        valores dados (ou, sem eles, os da rede: o primeiro Blip, todos, quantos, o seu nome)."""
        if (self.silenciado or self._tela_cheia or self.recolhimento.quieto
                or (self.primeira is not None and self.primeira.calado)):
            return False
        if not self.folego.pode(gatilho, self._t):     # falou há pouco: o que é dele espera
            return False
        if sozinho(gatilho) and self.sossego.ativo(self._t):
            return False
        f = self.banco.sortear(gatilho)
        if f is None:
            return False
        if "{" in f.texto:
            f = replace(f, texto=self._preencher(f.texto, valores))
        self._falar(f)
        return True

    def _preencher(self, texto: str, valores: dict) -> str:
        rotulos = [r for _, r in self.pares_rede]
        nomes = ", ".join(rotulos[:3]) + ("..." if len(rotulos) > 3 else "")
        base = {"nome": rotulos[0] if rotulos else "ninguém", "nomes": nomes or "ninguém",
                "quantos": str(len(rotulos)), "eu": self.nome_rede or "humano"}
        base.update({k: str(v) for k, v in valores.items()})
        return _VARIAVEL.sub(lambda m: correio.limpar_nome(base[m.group(1)]) or "alguém", texto)

    def _falar(self, f: Fala) -> None:
        prep = preparar(f.texto)
        self.locutor.dizer(prep)
        self.folego.falou(self._t)
        self._fala_id += 1
        self._fala_pensa = f.gatilho in PENSAMENTOS
        self._completo = _trechos(prep.letras, prep.pensa)
        self.ultima_fala = f

    def expressao(self, nome: str, ms: int = 0) -> bool:
        r = reacao(nome, ms)
        if r is None:
            return False
        self._aplicar(r)
        return True

    def _aplicar(self, r: Reacao) -> None:
        a = self.animador
        if r.volta:
            self._reacao_humor, self._reacao_ate = None, 0.0
            a.gesto(Gesto.NENHUM, 0.0)
            return
        if r.humor is not None:
            self._reagir(r.humor, r.humor_s)
        if r.gesto is not None:
            a.gesto(r.gesto, r.gesto_s)
        if r.efeito is not None:
            a.efeito(r.efeito, r.efeito_s)
        if r.pular:
            a.pular()
        if r.olhar is not None:
            a.olhar_para(*r.olhar, segurar=max(r.humor_s, r.gesto_s, 1.0))

    def _reagir(self, h: Humor, dur: float) -> None:
        self._reacao_humor, self._reacao_ate = h, self._t + dur

    # ------------------------------------------------------------ botão do mouse
    def _interagiu(self) -> None:
        self._mult = 1
        self._falta = self._intervalo()
        self._parado = 0.0

    def apertar(self, gx: float, gy: float) -> None:
        if self.pode_ligar:                      # a primeira vez, desligado: o clique liga
            self.ligar_blip()
            return
        if self.primeira is not None and self.primeira.desligado:
            return                               # projetando: o painel é que recebe o clique
        self._interagiu()
        self.diretor.clique(self._t)
        self._hover, self._dist_ant = 0.0, None
        self._pouso_skate = False
        flagra = False
        ativa = self.diretora.ativa
        self._puxando = None
        if self.versao.rodando:                  # atualizando: o clique não interrompe
            self._botao = _Botao(gx, gy, self._t, gx, gy, ignorar=True)
            if not self._preso_para_sair:
                self.animador.pular()
            return
        if self._no_chapeu(gx, gy) and not self._na_cabeca(gx, gy):   # pegou o chapéu, não ele
            if ativa is not None:
                self.diretora.cancelar("clique")
                ativa = None
            # a cena cancelada pode ter tirado o chapéu (troca do dia para "sem"): aí é um
            # aperto normal na cabeça
            if self.chapeu.lugar == "cabeca" and self.caixa_chapeu() is not None:
                if self._sono != "acordado":
                    self._sono = "acordado"
                self._puxar_chapeu(gx, gy)
                return
        if ativa in TRAVESSURAS:                 # pego no flagra: a cena acaba e o clique é isso
            self.diretora.cancelar("flagra")
            self.expressao("pego")
            self.dizer("flagra")
            flagra = True
        elif ativa == Evento.ESPIAR_BORDA and self.mundo.sumir_valor > 0.2:
            self.diretora.cancelar("chamado")    # espiando: o clique chama de volta
            self.dizer("chamado")
            flagra = True
        elif ativa is not None:
            self.diretora.cancelar("clique")
            flagra = ativa in _cenas_entrada.CENAS_ENTRADA   # pulou a entrada: sem cutucada
        acordou = self._sono in ("dormindo", "acordando")
        if acordou:
            self._sono = "acordado"
            self._reagir(Humor.SURPRESO, SUSTO_S)
            self.animador.efeito(Efeito.SUSTO)
            self.dizer("acordou")
        self._botao = _Botao(gx, gy, self._t, gx, gy, ignorar=acordou or flagra)

    def mover(self, gx: float, gy: float) -> None:
        if self._puxando is not None:            # o mouse está com o chapéu puxado
            self.mover_solto(self._puxando, gx, gy)
            return
        b = self._botao
        if b is None:
            return
        b.x, b.y = gx, gy
        if self._preso_para_sair:                # decolando para se atualizar: não arrasta
            return
        if not b.arrastando and math.hypot(gx - b.x0, gy - b.y0) > ARRASTO_PX:
            b.arrastando = True
            self._reacao_humor, self._reacao_ate, self._corar_ate = None, 0.0, 0.0
            ux, uy = self.ponto_u(b.x0, b.y0)         # pela antena ou pela patinha, ele pende
            tipo, lado = _giro.pega_em(ux, uy, ponto_secreto(ux, uy, self._quadro))
            self.mundo.pegar(b.x0, b.y0, self._t, presa=None if tipo == "cabeca" else (ux, uy))
            self._freio_pendente = False
            self.pegada.pegar(tipo, lado, self._rng.randrange(3) == 0)
            self._fala_da_pegada()

    def soltar_botao(self, gx: float, gy: float) -> None:
        puxado, self._puxando = self._puxando, None
        if puxado is not None:
            self.soltar_solto(puxado, gx, gy)
            return
        b, self._botao = self._botao, None
        if b is None:
            return
        if b.arrastando:
            self.mundo.arrastar(gx, gy, self._t)
            self.mundo.soltar(self._t)
            self.pegada.soltar()
            self._voo = math.hypot(*self.mundo.vel)
            if self._voo > JOGADA_FORTE * self.mundo.k:
                self._contar("arremessos")
            if self.mundo.vel[1] < -CHAPEU_CAI_VY * self.mundo.k and self.chapeu.lugar == "cabeca":
                self._derrubar_chapeu()
            self._freio_pendente = self._voo > JOGADO_VEL * self.mundo.k and self._sortear_freio()
            return
        if b.ignorar or b.carinho or self._t - b.t0 >= TOQUE_S:
            return
        self._toque(b.x0, b.y0)

    def _fala_da_pegada(self) -> None:
        """A fala do arrasto (sorteada ao pegar), quando o corpo já pendeu como ela conta."""
        g = self.pegada.fala(self.mundo.ang)
        if g is not None:
            self.dizer(g)

    def _sortear_freio(self) -> bool:
        return self._rng.randrange(FREIO_CHANCE) == 0

    def _freio_passo(self) -> None:
        """Jogado com força: no topo do arco, se estiver alto, liga a hélice e desce devagar."""
        if not self._freio_pendente:
            return
        m = self.mundo
        if m.estado != "ar":
            self._freio_pendente = False
            return
        if m.vel[1] <= 0:                         # ainda subindo
            return
        self._freio_pendente = False
        if m.acima_do_chao >= FREIO_ALTURA * m.k and m.frear_no_ar():
            self._voo = None                      # pousa de hélice: nada de "jogado"
            self.dizer("freio")

    def _toque(self, gx: float, gy: float) -> None:
        self._contar("cutucadas")
        if self.locutor.falando:
            self.locutor.completar()
            return
        if self.mundo.deitado:                        # caído: o clique ajuda a levantar
            self.mundo.levantar()
            return
        ux, uy = self.ponto_u(gx, gy)
        ponto = ponto_secreto(ux, uy, self._quadro)
        if ponto is not None:                        # antena ou patinha: fora da conta do "insistente"
            self.brincadeiras.tocar(self, ponto, ux)
            return
        t = self._t
        seguida = t - self._ultima_cutucada < CUTUCADA_SEGUIDA_S
        self._cutucadas = self._cutucadas + 1 if seguida else 1
        self._ultima_cutucada = t
        n = self._cutucadas
        if n <= 2:
            self.animador.pular()
            if self.banco.tem("cutucado") and self._rng.random() < 0.5:
                self.dizer("cutucado")                # "ah, é você": só cabe quando clicaram
            else:
                self.dizer("papo")
        elif n <= 6:
            self._reagir(Humor.BRAVO, BRAVO_S)
            f = self.banco.em_ordem("insistente", n - 3)
            if f is not None and not self.silenciado:
                self._falar(f)
        elif n == 7:
            self.expressao("comemorando")
            self.dizer("easter")                      # "absolutamente nada"... e o boné cai logo depois
            self._segredos_passo("cutucada_7")
        else:
            self.expressao("recusando")

    def _pode_brincar(self) -> bool:
        ativa = self.diretora.ativa
        return (self._sono == "acordado" and self._botao is None and self.mundo.estado != "arrastado"
                and not self._tela_cheia and (ativa is None or e_micro(ativa)))

    def rodinha(self, delta: float) -> str | None:
        """Rodinha do mouse girada em cima dele (o Qt manda 120 por passo)."""
        return self.brincadeiras.rodinha(self, self._t, delta / 120.0, self._pode_brincar())

    def _carinho(self) -> None:
        self._contar("carinhos")
        self.vinculo.ganhar("carinho", self.dia)
        self._reagir(Humor.FELIZ, CARINHO_DURA)
        self._corar_ate = self._t + CARINHO_DURA
        self.animador.corar = True
        self.animador.efeito(Efeito.CORACOES, CARINHO_DURA)
        self.dizer("carinho")

    def _botao_passo(self) -> None:
        b, t = self._botao, self._t
        if b is None:
            return
        if b.arrastando:
            self.mundo.arrastar(b.x, b.y, t)
            if self.pegada.maos_para_cima:
                self.animador.gesto(Gesto.PENDURADO, 0.2)
            self._fala_da_pegada()
            return
        if b.ignorar:
            return
        if not b.carinho and t - b.t0 >= CARINHO_S:
            b.carinho = True
            self._carinho()
        elif b.carinho:                       # segue segurando: o carinho continua
            self._reacao_ate = max(self._reacao_ate, t + 1.0)
            self._corar_ate = max(self._corar_ate, t + 1.0)
            if self.animador.efeito_ativo == Efeito.NENHUM:
                self.animador.efeito(Efeito.CORACOES, CARINHO_DURA)

    # ------------------------------------------------------------ mouse por perto
    def _ler_mouse(self, dt: float, mouse) -> bool:
        if mouse is None:
            self._parado += dt
            self._vel_cursor = 0.0
            return False
        mx, my = float(mouse[0]), float(mouse[1])
        if self.cursor is None:
            self.cursor = self._cursor_ref = (mx, my)
            self._parado += dt
            return False
        px, py = self.cursor
        self._vel_cursor = math.hypot(mx - px, my - py) / dt if dt > 0 else 0.0
        self.cursor = (mx, my)
        rx, ry = self._cursor_ref
        if math.hypot(mx - rx, my - ry) > MEXEU_PX:
            self._cursor_ref = (mx, my)
            self._parado = 0.0
            return True
        self._parado += dt
        return False

    def _atencao_passo(self, dt: float, mouse) -> None:
        a, t, k = self.animador, self._t, self.k
        if (mouse is None or self._sono != "acordado" or self._botao is not None
                or self._chegada is not None or self.mundo.estado == "arrastado"):
            self._dist_ant, self._hover = None, 0.0
            a.seguir(None)
            return
        ox, oy = self._olhos()
        dx, dy = mouse[0] - ox, mouse[1] - oy
        d = math.hypot(dx, dy)
        if d < RAIO_ATENTO * k * self.vinculo.raio_atento:
            self._atento_ate = t + FOLGA_ATENTO
        if (self._dist_ant is not None and self._dist_ant >= RAIO_SUSTO * k > d
                and self._vel_cursor > VEL_SUSTO * k and t >= self._susto_pode):
            self._susto_pode = t + RECARGA_SUSTO
            self._reagir(Humor.SURPRESO, SUSTO_S)
            a.efeito(Efeito.SUSTO)
        self._dist_ant = d
        if self.acerta(*mouse):
            self._hover += dt
        else:
            self._hover, self._hover_falou = 0.0, False
        if self._hover >= HOVER_S:
            a.olhar_para(_lim(dx / (ALCANCE_OLHAR * k)), -1.0, 0.3)
            if not self._hover_falou:
                self._hover_falou = True
                if self._rng.randrange(3) == 0 and not self.locutor.ativo:
                    self.dizer("hover")
        if t < self._atento_ate:
            a.seguir((_lim(dx / (ALCANCE_OLHAR * k)), _lim(dy / (ALCANCE_OLHAR * k))))
        else:
            a.seguir(None)

    # ------------------------------------------------------------ sono
    def definir_ocioso(self, segundos: float | None) -> None:
        """Segundos desde a última tecla ou mouse no Windows (~1×/s). None = não leu."""
        self.atividade.definir_ocioso(segundos)

    def _sono_passo(self, mexeu: bool) -> None:
        t, s = self._t, self._sono
        parado = min(self._parado, self.atividade.ocioso)    # digitando com o mouse parado: acordado
        if s == "acordado":
            if (parado >= SONOLENTO_S and self._botao is None and self._chegada is None
                    and self.diretora.ativa is None
                    and not self.mundo.no_ar and self.mundo.estado != "arrastado"):
                self._sono = "sonolento"
        elif s == "sonolento":
            if mexeu or self._botao is not None:
                self._sono = "acordado"
            elif parado >= DORMINDO_S:
                self._sono = "dormindo"
                self._prox_sonho = t + SONHO_S
                self.dizer("dormir")
        elif s == "dormindo":
            if mexeu:
                self._sono = "acordando"
                self._acordar_em = t + ACORDAR_S
            elif t >= self._prox_sonho:
                self._prox_sonho = t + SONHO_S
                if not self.locutor.ativo:
                    self.dizer("sonho")
        elif s == "acordando" and t >= self._acordar_em:
            self._sono = "acordado"
            self.animador.efeito(Efeito.BOCEJO)
            self._efeito_fila = [(t + EFEITO_DURACAO[Efeito.BOCEJO], Efeito.ESTICAR)]

    # ------------------------------------------------------------ fala sozinho
    def _intervalo(self) -> float:
        return INTERVALO_FALA.get(self._freq, INTERVALO_FALA["normal"])

    def gatilho_espontaneo(self) -> str:
        if noite(self.hora) and self.banco.tem("noite") and self._rng.random() < NOITE_CHANCE:
            return "noite"
        if self.pares_rede and self._rng.random() < REDE_PAPO_CHANCE:
            g = "rede_papo_um" if len(self.pares_rede) == 1 else "rede_papo"
            if self.banco.tem(g):
                return g
        if (self.vinculo.faixa == "apegado" and self._rng.random() < APEGO_CHANCE
                and self.banco.tem("apego")):
            return "apego"                        # raro, só no apegado: sempre desmentido
        return "papo"

    def _espontanea_passo(self, dt: float) -> None:
        if self._sono != "acordado" or self._chegada is not None:
            return
        self._falta -= dt
        if self._falta > 0:
            return
        if (self.silenciado or min(self._parado, self.atividade.ocioso) < QUIETO_PRA_FALAR_S
                or self.sossego.ativo(self._t) or self._botao is not None
                or self.diretora.ativa is not None or self.atualizando
                or self.mundo.estado not in ("chao", "janela") or self.locutor.ativo
                or not self.folego.pode("papo_sozinho", self._t)):
            return
        if self.dizer(self.gatilho_espontaneo()):
            self._mult = min(RECUO_MAX, self._mult * 2)
        self._falta = self._intervalo() * self._mult

    # ------------------------------------------------------------ eventos
    def _marca(self, m: Marca) -> None:
        if m.tipo == "pensar":
            if not self._fala_pensa:
                self._reagir(Humor.PENSANDO, 2.5)
                self.animador.olhar_para(0.7, -0.8, 2.5)
            return
        r = reacao(m.nome, m.ms)
        if r is not None:
            self._aplicar(r)

    def _evento(self, nome: str, v: float) -> None:
        k = self.k
        if nome == "saiu_topo":
            self.versao.saiu_topo = True
            return
        if nome == "escapou":                    # a antena (ou a patinha) escapou da mão do mouse
            b, self._botao = self._botao, None
            if b is not None and b.arrastando and self.mundo.estado == "arrastado":
                self.mundo.soltar(self._t)
                self.pegada.soltar()
                self._voo = math.hypot(*self.mundo.vel)
            return
        if nome == "tombou":                     # bateu girando: rola (a cara é de tonto)
            self._pouso_skate = False
            return
        if nome == "deitou":                     # parou deitado: nada de "jogado" nem "pousou"
            jogado, self._voo, self._freio_pendente = self._voo is not None, None, False
            if jogado and self._rng.randrange(2) == 0:   # foi a pessoa (numa cena, a cena fala)
                self.dizer("tombou")
            return
        if nome == "levantou":
            self.animador.pousou(0.35)
            return
        if nome == "pousou":
            # achata pela velocidade da queda: uma queda de QUEDA_LONGA é a força toda (teto)
            v_longa = math.sqrt(2 * GRAVIDADE * k * QUEDA_LONGA * k)
            if v > 0:
                self.animador.pousou(v / v_longa)
            if self._voo is not None:            # o dono acabou de soltar
                self._pouso_skate = True
            if self._pouso_skate and self.mundo.estado == "chao":
                self._pouso_skate = False        # assentou no chão: caiu em cima de um skate?
                if self._pousou_no_skate():
                    self._voo = None
                    return
        if nome == "caiu_janela":
            self._reagir(Humor.SURPRESO, SUSTO_S)
            self.animador.efeito(Efeito.SUSTO)
            self.dizer("janela_sumiu")
        elif nome == "tonto":
            self._reagir(Humor.ERRO, TONTO_S)          # zonzo de verdade: espiral (a bolada também)
            self.animador.efeito(Efeito.REVIRAR)
            self.dizer("tonto")
        elif nome == "pousou" and self._voo is not None:
            vel_solta, self._voo = self._voo, None
            g = GRAVIDADE * k
            if v > math.sqrt(2 * g * QUEDA_LONGA * k):
                self._reagir(Humor.SURPRESO, SUSTO_S)
                self.animador.efeito(Efeito.SUSTO)
                if self._rng.randrange(2) == 0:
                    self.dizer("pousou_longe")
            elif v > math.sqrt(2 * g * QUEDA_SENTIDA * k) or vel_solta > JOGADO_VEL * k:
                self.animador.efeito(Efeito.MENEIO, MENEIO_CURTO_S)
                if self._rng.randrange(2) == 0:
                    self.dizer("jogado")

    def _chegada_passo(self, dt: float) -> None:
        if self._chegada == "entrada":               # a cena de entrada acabou: livre
            if self.diretora.ativa is None:
                self._chegada = None
                anuncio = self.versao.pegar_anuncio()  # versão nova sem a caixa (a última foi caixa)
                if anuncio is not None:
                    self.dizer(anuncio)
                elif self.reencontro_dias:
                    self.expressao(self.vinculo.cara_reencontro)
                    self.dizer("reencontro_dias")
                self.reencontro_dias = False
            return
        if self._chegada in (None, "caixa", "esperando", "primeira", "primeira_cena"):
            return
        if self._chegada_espera > 0:
            self._chegada_espera -= dt
            if self._chegada_espera <= 0:
                self.mundo.sumir(0.0)
            return
        if self._espiada > 0:                    # espiando antes de subir
            self._espiada -= dt
            if self._espiada <= 0:
                self.mundo.sumir(0.0)
            return
        if self.mundo.sumir_valor >= 0.08:
            return
        motivo, self._chegada = self._chegada, None
        self.animador.pular()
        if motivo == "abrir":
            self.dizer("abrir")
        elif motivo == "chamado":
            self.dizer("chamado")

    def _humor_base(self) -> Humor:
        if self.mundo.estado == "arrastado":
            return Humor.PEGO
        if self.mundo.tombado:                   # rolando, deitado ou levantando: tonto
            return Humor.ERRO
        if self._sono == "dormindo":
            return Humor.DORMINDO
        if self._sono in ("sonolento", "acordando"):
            return Humor.SONOLENTO
        if self._hover >= HOVER_S:
            return Humor.PERGUNTA
        if self._t < self._atento_ate:
            return Humor.ATENTO
        return Humor.NORMAL

    def _humor_passo(self) -> None:
        t, a = self._t, self.animador
        if self._efeito_fila and t >= self._efeito_fila[0][0]:
            a.efeito(self._efeito_fila.pop(0)[1])
        if a.corar and t >= self._corar_ate:
            a.corar = False
        if self.primeira is not None and self.primeira.desligado:
            alvo = Humor.DESLIGADO
        elif self._reacao_humor is not None and t < self._reacao_ate:
            alvo = self._reacao_humor
        else:
            self._reacao_humor = None
            alvo = self._humor_base()
        if alvo != a.humor_alvo:
            a.definir(alvo)

    # ------------------------------------------------------------ quadro
    def tick(self, dt: float, mouse=None, hora: int = 12, dia: int = 0) -> Saida:
        dt = max(0.0, min(float(dt), 0.1))
        self._t += dt
        if self._agora_definido:                 # o dia segue a data informada (o app manda os dois)
            dia = self._agora.toordinal()
        self.hora, self.dia = hora, dia
        self.animador.no_chao = self.mundo.estado in ("chao", "janela", "tombado", "levantando")   # sombra: o estado do começo do quadro
        mexeu = self._ler_mouse(dt, mouse)
        self.atividade.passo(dt)
        self._botao_passo()
        for aviso in self.ritmo.passo(self._t, min(self._parado, self.atividade.ocioso), hora,
                                      self.dia, self._sono == "dormindo", self.pausa):
            self.ocasioes.sinal(self._t, aviso)                 # reencontro, almoço, foco longo
        self._sono_passo(mexeu or self.atividade.consumir_entrada())
        self._memoria_passo()
        self._recolhimento_passo(dt)
        if self.sossego.passo(self._t) == "acabou":      # volta sem fala: o fim não é motivo
            self._falta = max(self._falta, self._intervalo())
        self._atencao_passo(dt, self.cursor if mouse is not None else None)
        if mouse is not None:
            self.brincadeiras.cursor(self, self._t, self.cursor[0], self.acerta(*self.cursor),
                                     self._pode_brincar())
        if self.piscada.passo(dt, self._t, mouse is not None and self._t < self._atento_ate and self._parado > 0,
                              self._sono == "acordado" and self.diretora.ativa is None
                              and not self.locutor.ativo and self._botao is None,
                              self.vinculo.piscada_lenta):
            self.animador.piscar_devagar()
        self.fase.passo(self._t, hora, self.vinculo.afeto)
        if not self._tela_cheia:
            self._espontanea_passo(dt)
        self._janela_passo()
        self._atualizar_passo()
        if self.diretora.ativa is not None:
            self.diretora.passo(dt)
        elif self.atualizando:                   # esperando a hora da cena: nada de novo
            pass
        elif self.recolhimento.quieto:           # reunião: só respira e olha de canto
            pass
        elif self.sossego.ativo(self._t):         # sossegado (bandeja): idem
            pass
        elif self._buscar_chapeu_passo():
            pass
        elif self.pausa and self._recolher_passo():
            pass
        elif self.livre and self.pausa and (self._chapeu_novo_passo() or self._troca_do_dia_passo()
                                            or self._marco_passo() or self._progressao_passo()):
            pass
        elif self.livre:
            oc = self.ocasioes.tick(self._t, hora, dia, self.agitacao,   # programa e rotina: na pausa
                                    em_foco=not self.pausa)
            if oc is not None:
                self.ocasiao = oc
                if not self.diretora.iniciar(Evento.OCASIAO, self):
                    self.ocasiao = None
            else:
                ev = self.diretor.tick(self._t, self._contexto())
                if ev is not None:
                    self.diretora.iniciar(ev, self)
        for m in self.locutor.passo(dt):
            self._marca(m)
        if self.locutor.silaba and not self._fala_pensa and self._sono != "dormindo":
            self.animador.silaba()
        for nome, v in self.mundo.passo(dt):
            self._evento(nome, v)
        self._giro_passo()
        if self.mundo.area != self.area:          # passou para outro monitor (mundo.atravessar)
            self.area, self.monitor = self.mundo.area, self.mundo.monitor
        self._freio_passo()
        self._rede_passo()
        self._pipa_blip_passo()
        self._aderecos_passo(dt)
        self._linhas_passo(dt)
        self.manchas.passo(dt)
        self.animador.helice = self.mundo.estado == "helice"
        self._chegada_passo(dt)
        self._primeira_passo(dt)
        self._caixa_passo(dt)
        self._humor_passo()
        u = self._u()
        ax, ay = self.mundo.acel
        quadro = self.animador.passo(dt if dt > 0 else 1e-4, self.mundo.andando, (ax / u, ay / u))
        self._chapeu_voo_passo()
        self.chapeu.passo(dt, ay / u, ax / u, self._sono == "dormindo")
        quadro = replace(quadro, **self.chapeu.campos())
        if self.mundo.ang or self.pegada.tipo is not None:
            quadro = replace(quadro, **self._campos_giro(quadro))
        self._quadro = quadro
        return self._saida(quadro)

    def _giro_passo(self) -> None:
        """Virado demais, o chapéu cai; as antenas pendem para o "para baixo" de agora."""
        m, a = self.mundo, self.animador
        if self.chapeu.lugar == "cabeca" and chapeu_cai(m.ang):
            self._derrubar_chapeu(fala=False)
        a.gravidade = (math.sin(m.ang), math.cos(m.ang))
        a.antenas_deitadas = m.tombado and math.cos(m.ang) < -0.5

    def _campos_giro(self, q: Quadro) -> dict:
        m, u = self.mundo, self._u()
        qx, qy = self._canto()
        preso, preso_u = m.ponto_preso, None
        if preso is not None:
            ux, uy = _giro.para_quadro((preso[0] - qx) / u, (preso[1] - qy) / u, m.ang)
            preso_u = (ux, uy - q.bob)
        chao_u = (m.piso - qy) / u if m.tombado else None
        return self.pegada.campos(m.ang, preso_u, chao_u, q.maos)

    def _recolhimento_passo(self, dt: float) -> None:
        aviso = self.recolhimento.passo(dt)
        if aviso == "entrou":
            self.locutor.calar()
            if self.diretora.ativa is not None:
                self.diretora.cancelar("reuniao")
        elif aviso == "saiu_reuniao" and self._sono == "acordado":
            self.dizer("reuniao_fim")

    def _saida(self, quadro: Quadro) -> Saida:
        x, y = self._canto()
        balao = None
        if self.locutor.ativo and self.locutor.pos > 0:
            balao = Balao(self.locutor.visivel(), self._fala_pensa, self._fala_id, self._completo)
        m = self.mundo
        mao, soltos = self._saida_aderecos(quadro)
        repouso = (self.animador.em_repouso and balao is None and self._botao is None
                   and m.estado in ("chao", "janela") and m.vel == (0.0, 0.0)
                   and m.recorte() is None and mao is None
                   and all(not s.sumindo and s.obj.em_repouso for s in self._soltos.values())
                   and self.manchas.repouso and self.linhas_pipa.vazio
                   and self.caixa is None)
        return Saida(quadro=quadro, x=x, y=y, lado=self.lado, recorte=m.recorte(), balao=balao,
                     soltos=soltos, mao=mao, escondido=m.sumido, repouso=repouso,
                     manchas=self.manchas.lista(), linhas=self.linhas(),
                     caixa=None if self._tela_cheia else self.caixa)
