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
from .aderecos import (FABRICAS, Chapeu, PIPA_LINHA, PISTA_MEIO, SKATE_ALTO, SKATE_MEIO, Aviao, BombaTinta, CaixaPapelao,
                       Carta, N_ESTAMPAS, Papel, PapelPresente, Pipa, Pista, Rabisco, Skate, Solto)
from . import rabisco as grade_rabisco
from . import arara as _arara
from . import chapeus as _chapeus
from .chapeu_cabeca import ChapeuCabeca
from .colecao import Colecao
from .linhas import LINHA_FADE_S, Linha, dist_param, ponto
from .animacao import Animador, Gesto, Quadro
from .cenas import CENAS, SO_NO_CHAO, TRAVESSURAS, Diretora
from .diretor import Contexto, Diretor, Evento, noite
from .fala import Locutor, Marca, preparar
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
VOO_PRIMEIRO = (45.0, 120.0)                   # s: o primeiro passeio voando por conta própria
VOO_INTERVALO = (100.0, 240.0)                 # s: depois, de tanto em tanto (mesmo com o mouse mexendo)
VOO_DEPOIS_DE_PARADO = 30.0                    # s: voltou a mexer no mouse, espera isso para voar
VOO_ATE_PARADO = 60.0                          # s: com o mouse parado mais que isso, fica com o diretor (e o sono)
SKATE_ANTES = 0.4                              # chance de dar uma volta no skate antes de guardar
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
QUEDA_LONGA, QUEDA_SENTIDA = 400.0, 20.0
JOGADO_VEL = 600.0
FREIO_CHANCE, FREIO_ALTURA = 3, 200.0   # jogado com força e alto: 1 em 3 freia com a hélice
MENEIO_CURTO_S = 0.7
CHEGADA_ESPERA_S = 0.5      # escondido um instante antes de subir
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
SONHO_S, ACORDAR_S = 40.0, 2.0
# fala sozinho
INTERVALO_FALA = {"pouco": 900.0, "normal": 240.0, "muito": 90.0}
RECUO_MAX = 4
NOITE_CHANCE = 0.4      # de noite, essa parte das falas espontâneas é do banco `noite`
QUIETO_PRA_FALAR_S = 5.0
PENSAMENTOS = ("sonho", "pensamento", "spotify")
# adereços
ADERECO_S = 0.2             # o da mão aparece (e some encolhendo) nesse tempo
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
MAX_CAIXINHAS = 4           # cartas, caixas e aviões de fora esperando na tela (mais que isso, recusa)
ESTADO_FALA_GAP_S = 150.0   # entre dois comentários sobre o que os outros Blips estão fazendo
ESTADO_FALA_CHANCE = 0.6    # nem toda mudança de estado de outro Blip rende comentário
CENA_PENDENTE_S = 25.0      # "vou dançar junto": espera ele ficar livre por até isso
BOMBA_VOO_S = (0.9, 1.5)    # a bomba que veio de outro Blip voa isso até estourar
PAPEL_PULO_DESDOBRA = 260.0  # × k: o aviãozinho desdobrado vira papel com um pulinho
# o que os outros Blips estão fazendo que rende comentário (rede_<estado> em falas_desktop.md)
ESTADOS_FALA = ("dormindo", "dancando", "skate", "voando", "lendo", "pipa", "cafe")
REDE_PAPO_CHANCE = 0.2      # com outros Blips na rede, essa parte das falas sozinho é sobre eles
REDE_CHEGOU_GAP_S = 120.0   # entre dois "chegou um Blip na rede"
FALA_PENDENTE_S = 60.0      # uma fala de rede espera o Blip ficar livre por até isso
PERGUNTA_NOME_S = 45.0      # depois de chegar, pergunta o nome (se ainda não sabe)
_VARIAVEL = re.compile(r"\{(nome|nomes|quantos|eu)\}")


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


@dataclass
class _NaMao:
    nome: str
    qual: str                                # "esq" | "dir" | "ambas"
    desloc: tuple[float, float]
    estado: dict
    f: float = 0.0                           # 0..1: aparecendo / sumindo
    sumindo: bool = False


@dataclass
class _Solto:
    obj: object                              # um _Pegavel (aderecos)
    alfa: float = 1.0
    sumindo: bool = False
    do_menu: bool = False                    # veio do inventário: o dono pega, arrasta e guarda
    passou: bool = False                     # skate cruzando o Blip: já levou o susto desta passagem
    parado_s: float = 0.0                    # há quanto tempo está esquecido no chão
    ja_andou: bool = False                   # skate: já deu a volta antes de ser guardado
    fica: bool = False                       # não é do inventário, mas o dono arrasta (a pista)
    sem_carta_ate: float = 0.0               # acabou de sair de uma carta: não volta para dentro já
    do_chapeu: bool = False                  # o chapéu que estava na cabeça dele: vai buscar logo


@dataclass
class _Arrasto:
    ident: int
    x0: float
    y0: float
    arrastando: bool


def _lim(v: float) -> float:
    return max(-1.0, min(1.0, v))


def _volta(x: float) -> float:
    """Sai de 0, passa um pouco de 1 e volta (pop de mola)."""
    c = 1.70158
    x -= 1.0
    return 1 + (c + 1) * x ** 3 + c * x ** 2


def _trechos(letras: str, pensa: list[bool]) -> list[tuple[str, bool]]:
    saida: list[tuple[str, bool]] = []
    for c, p in zip(letras, pensa):
        if saida and saida[-1][1] == p:
            saida[-1] = (saida[-1][0] + c, p)
        else:
            saida.append((c, p))
    return saida


class Comportamento:
    voo_espontaneo = True                          # sai voando sozinho de tempos em tempos (testes desligam)
    inventario_aberto = False                      # o app avisa: com o inventário aberto ele não começa nada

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
        self.colecao = Colecao([])                    # chapéus ganhos (o app troca pela da config)
        self.chapeu = ChapeuCabeca()                  # o chapéu que ele está usando (cabeça, mão ou fora)
        self._puxando: int | None = None              # o chapéu que o dono puxou da cabeça (o botão é dele)
        self._buscar_alvo: int | None = None
        self._chapeu_novo_alvo: str | None = None     # o chapéu que a cena CHAPEU_NOVO vai dar
        self._troca: tuple[str, str, bool] | None = None   # (alvo, fala, guarda o atual) da TROCAR_CHAPEU
        self.memoria = Memoria()                      # contadores (o app troca pela da config)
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
        self._sono = "acordado"
        self._prox_sonho = 0.0
        self._acordar_em = 0.0
        self._freq = "normal"
        self._mult = 1
        self._falta = INTERVALO_FALA["normal"]
        self._chegada: str | None = None
        self._chegada_espera = 0.0
        self.dia = 0
        self.diretor = Diretor(self._rng, 0.0)
        self.diretora = Diretora()
        self.ocasioes = Ocasioes(self._rng)         # reações ao app em uso, à hora e ao sistema
        self.ocasiao = None                         # a que a cena OCASIAO está encenando
        self._mao: _NaMao | None = None
        self._soltos: dict[int, _Solto] = {}
        self._id_solto = 0
        self._arrasto: _Arrasto | None = None
        self.zona_guardar = None                   # (gx, gy) -> bool: soltar ali guarda o objeto
        self._fala_solto_em = -1e9
        self._skate_entregue: int | None = None
        self._skate_ja_em_cima = False             # largado em cima do skate: pula a caminhada
        self._pouso_skate = False                  # solto pelo dono: confere o skate ao assentar
        self._linhas: dict[int, Linha] = {}         # pipa (id do solto) -> a linha que alguém segura
        self._linhas_fade: list[Linha] = []         # largadas ou cortadas, sumindo
        self._id_linha = 0
        self.pipa_do_blip: int | None = None       # a pipa cuja linha está na mão dele
        self._pipa_entregue: int | None = None
        self._recolher_em = 0.0                    # antes disso não recolhe (a pausa entre itens)
        self._voar_em: float | None = None         # o próximo passeio voando por conta própria
        self._guardar_alvo: int | None = None
        self._recolhendo = False                   # a cena em curso veio do recolhimento
        self._skate_para_guardar = False           # a volta de skate é antes de guardá-lo
        self.manchas = Manchas()
        self._reservados: set[str] = set()         # itens do menu fora da tela, mas em uso (skate nos pés)
        self._quadro: Quadro | None = None
        self.superficie = None                    # topo da janela ativa, se dá para sentar
        self._ativa: InfoJanela | None = None
        self._fora_desde: float | None = None
        self._tela_cheia = False
        self._espiada = 0.0
        self.caixa: Caixa | None = None
        # atualização (o app informa a fase; a cena ATUALIZAR encena)
        self.fase_atualizacao = "ociosa"            # baixando / pronto / falhou / ociosa
        self.versao_nova: str | None = None
        self._atualizar_pendente = False            # tem versão nova esperando a hora da cena
        self._em_atualizacao = False                # a cena ATUALIZAR está rodando
        self.retomando_atualizacao = False          # a cena foi interrompida e vai recomeçar
        self._preso_para_sair = False               # já decolando: não dá mais para arrastar
        self.saiu_topo = False
        self.pedido_instalar = False                # saiu pela borda de cima: o app instala e fecha
        self._anuncio: str | None = None            # o que dizer ao sair da caixa (versão nova)
        # rede e correio (o app informa; o cérebro só decide o que dizer e o que aparece)
        self.rede_ativa = False
        self.pares_rede: list[tuple[str, str]] = []  # (id, rótulo) dos outros Blips na rede
        self._pares_vistos: set[str] = set()
        self._rede_chegou_em = -1e9
        self._falas_pendentes: list[tuple[str, dict, float]] = []
        self.nome_rede = ""                         # o nome que a pessoa escolheu ("" = não disse)
        self._nome_fase = "nada"                    # nada / esperando / falando / feito
        self._nome_em = 0.0
        self._pedido_menu: tuple[int | None, str] | None = None   # (solto, "destinos"/"escrever"/"nome")
        self._estados_rede: dict[str, str] = {}     # id -> o que o outro Blip está fazendo
        self._estado_fala_em = -1e9
        self._chapeus_rede: dict[str, str] = {}     # id -> o chapéu do outro Blip
        self._pistas_dia: dict[str, int] = {}       # chapéu -> dia da última pista (só na sessão)
        self._cena_pendente: tuple[Evento, float] | None = None   # dançar junto, quando ficar livre
        self._envios: list[tuple[str, str, list[dict], str]] = []  # (par, tipo, itens, rótulo) prontos
        self._aviao_rede: dict | None = None        # o aviãozinho que a cena vai jogar
        self._chegar("abrir")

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
        """O clique cai na cabeça ou no chapéu na cabeça."""
        if self.mundo.sumido:
            return False
        return self._na_cabeca(gx, gy) or self._no_chapeu(gx, gy)

    def _na_cabeca(self, gx: float, gy: float) -> bool:
        x, y, w, h = self.cabeca()
        m = self._u()
        return x - m <= gx <= x + w + m and y - m <= gy <= y + h + m

    def caixa_chapeu(self) -> tuple[float, float, float, float] | None:
        """Retângulo do chapéu na cabeça, na tela (x, y, largura, altura); None sem chapéu."""
        c = self.chapeu
        if c.lugar != "cabeca":
            return None
        from .desenho_chapeus import CAIXA          # (o desenho puxa o Qt: só quando precisa)
        caixa = CAIXA.get(c.modelo)
        if caixa is None:
            return None
        bx, by, bw, bh = caixa
        u = self._u()
        qx, qy = self._canto()
        q = self._quadro
        topo, dx = CAB_Y, 0.0
        if q is not None:
            topo = CAB_BASE - CAB_A * q.rosto.sy + q.bob + q.chapeu_dy
            dx = q.rosto.virar
        return qx + (CENTRO_X + dx + bx) * u, qy + (topo + by) * u, bw * u, bh * u

    def _no_chapeu(self, gx: float, gy: float) -> bool:
        cx = self.caixa_chapeu()
        if cx is None:
            return False
        x, y, w, h = cx
        return x <= gx <= x + w and y <= gy <= y + h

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
        """Ponto da tela no quadro do Blip (u), como as mãos usam."""
        u = self._u()
        qx, qy = self._canto()
        bob = self._quadro.bob if self._quadro is not None else 0.0
        return (gx - qx) / u, (gy - qy) / u - bob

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
    @property
    def atualizando(self) -> bool:
        return self._atualizar_pendente or self._em_atualizacao

    def definir_atualizacao(self, fase: str, versao: str | None = None) -> None:
        """O app avisa a fase do download (baixando / pronto / falhou / ociosa)."""
        self.fase_atualizacao = fase
        if versao is not None:
            self.versao_nova = versao
        if fase in ("baixando", "pronto"):
            if not self._em_atualizacao:
                self._atualizar_pendente = True
        else:                                       # se a cena roda, ela lê a fase e termina
            self._atualizar_pendente = self.retomando_atualizacao = False
            self.pedido_instalar = False

    def travar_para_sair(self) -> None:
        self._preso_para_sair = True
        if self._botao is not None:
            self._botao.ignorar = True

    def pedir_instalacao(self) -> None:
        self.pedido_instalar = True

    def anunciar_versao(self, nova: str | None, falhou: bool) -> None:
        """Antes de abrir: ao sair da caixa diz que atualizou (ou que a atualização falhou)."""
        self._anuncio = "atualizou" if nova else ("atualizacao_falhou" if falhou else None)

    def dizer_nada_novo(self) -> None:
        self.dizer("atualizacao_nada")

    def _atualizar_passo(self) -> None:
        """Começa a cena quando dá: fora da tela cheia, sem caixa nem chegada, pés no chão,
        ninguém segurando. Dormindo, acorda (sem a fala); outra cena, acaba."""
        if not self._atualizar_pendente or self._em_atualizacao:
            return
        m = self.mundo
        if (self._tela_cheia or self.caixa is not None or self._chegada is not None or m.sumido
                or m.estado not in ("chao", "janela") or m.no_ar or self._botao is not None):
            return
        if self._sono != "acordado":
            self._sono, self._parado = "acordado", 0.0
        if self.diretora.ativa is not None:
            self.diretora.cancelar("atualizar")
        self.locutor.calar()
        self._atualizar_pendente, self._em_atualizacao = False, True
        self.saiu_topo = self.pedido_instalar = False
        if not self.diretora.iniciar(Evento.ATUALIZAR, self):
            self._atualizar_pendente, self._em_atualizacao = True, False

    def fim_de_cena(self, motivo: str) -> None:
        if self._em_atualizacao:
            self._em_atualizacao = self._preso_para_sair = False
            if motivo != "fim" and self.fase_atualizacao in ("baixando", "pronto") and not self.pedido_instalar:
                self._atualizar_pendente = self.retomando_atualizacao = True
            else:
                self.retomando_atualizacao = False
        self._skate_para_guardar = self._skate_ja_em_cima = False   # valiam só para esta cena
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
        if not self.pode_pista():
            permitidos -= {Evento.PISTA}
        if (self.chapeu.lugar != "cabeca"               # sem chapéu = o dono quer ele sem
                or sum(1 for c in _chapeus.CHAPEUS if c.id in self._revelados()) < 2):
            permitidos -= {Evento.TROCAR_CHAPEU}
        return Contexto(agitacao=self.agitacao, pode_falar=not self.silenciado,
                        mouse_parado_s=self._parado, permitidos=permitidos,
                        tem_janela=no_chao and self.superficie is not None,
                        cursor_cacavel=no_chao and self._cursor_cacavel(),
                        dia=self.dia, hora=self.hora)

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
        if comum(info):
            self.ocasioes.app(self._t, categoria_app(info.exe, info.classe), info.hwnd, self.agitacao)
        else:
            self.ocasioes.app(self._t, None, None, self.agitacao)
        cheia = tela_cheia(info, self.monitor)
        if cheia != self._tela_cheia:
            self._tela_cheia = cheia
            if cheia:
                self._esconder_tela_cheia()
            else:
                self._voltar_espiando("tela_cheia")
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
        que a cena pode mexer (página, vapor...)."""
        est = {"t": 0.0, **estado}
        self._mao = _NaMao(nome, qual, (float(desloc[0]), float(desloc[1])), est, 1.0 if ja else 0.0)
        est["escala"] = 1.0 if ja else 0.0
        return est

    def guardar(self) -> None:
        """O adereço da mão some encolhendo."""
        if self._mao is not None:
            self._mao.sumindo = True

    def largar(self) -> None:
        """Tira da mão na hora (jogou, chutou)."""
        self._mao = None

    def ponto_da_mao(self, qual: str = "dir") -> tuple[float, float]:
        u = self._u()
        qx, qy = self._canto()
        q = self._quadro
        if q is None:
            return qx + CENTRO_X * u, qy + CAB_Y * u
        (ex, ey), (dx, dy) = q.maos
        mx, my = {"esq": (ex, ey), "dir": (dx, dy)}.get(qual, ((ex + dx) / 2, (ey + dy) / 2))
        return qx + mx * u, qy + (my + q.bob) * u

    def soltar(self, obj) -> int:
        self._id_solto += 1
        self._soltos[self._id_solto] = _Solto(obj)
        return self._id_solto

    def solto(self, ident: int):
        s = self._soltos.get(ident)
        return None if s is None else s.obj

    def recolher(self, ident: int) -> None:
        self._soltos.pop(ident, None)

    def sumir_solto(self, ident: int) -> None:
        s = self._soltos.get(ident)
        if s is not None:
            s.sumindo = True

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
        fora = {self._nome_menu(s.obj) for s in self._soltos.values() if s.do_menu and not s.sumindo}
        fora |= self._reservados
        if self.chapeu.lugar != "fora" and self.chapeu.modelo:      # na cabeça ou na mão
            fora.add(_chapeus.menu_de(self.chapeu.modelo))
        for s in self._soltos.values():             # o que está dentro de uma carta ou caixa na tela
            if isinstance(s.obj, (Carta, CaixaPapelao)) and not s.sumindo:
                fora |= correio.menus_dentro(s.obj.conteudo)
        return fora

    @staticmethod
    def _nome_menu(obj) -> str:
        """Nome do objeto no inventário (o chapéu é "chapeu:<id>")."""
        return _chapeus.menu_de(obj.modelo) if isinstance(obj, Chapeu) else obj.nome

    def _revelados(self) -> set[str]:
        """Chapéus ganhos que já tiveram a cena de chapéu novo (o pendente ainda é surpresa)."""
        return self.colecao.ganhos - set(self.colecao.pendentes)

    def itens_menu(self) -> list[tuple[str, str]]:
        """(nome, rótulo) do carrossel do inventário: os adereços e, se já tem algum
        acessório, o cabide no fim (ele abre a arara com os acessórios)."""
        itens = [(nome, rotulo) for nome, (rotulo, _) in FABRICAS.items()]
        if self.itens_acessorios():
            itens.append((_arara.CABIDE, "Acessórios"))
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
        elif nome not in NOMES_MENU or nome in self.nomes_fora():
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
        falou = self._tratar_avisos(s)
        if not falou and math.hypot(o.vx, o.vy) > JOGADA_FORTE * self.k:
            self._falar_solto("jogou", 0.6)

    def guardar_solto(self, ident: int) -> None:
        s = self._soltos.get(ident)
        if s is None or s.sumindo or not s.do_menu:
            return
        s.sumindo = True
        if self._arrasto is not None and self._arrasto.ident == ident:
            self._arrasto = None
        o = s.obj
        if isinstance(o, Chapeu) and o.modelo == self.colecao.cabeca and self.chapeu.lugar == "fora":
            self.colecao.tirar()                      # guardou o chapéu dele: fica sem nenhum
        self._falar_solto("inv_guarda", 0.7)

    # ------------------------------------------------------------ chapéu
    def vestir_chapeu(self, id: str, pop: bool = True) -> None:
        """Põe o chapéu `id` na cabeça (com um pop; sem pop, já assentado)."""
        self.chapeu.vestir(id, pop)

    def _derrubar_chapeu(self) -> None:
        """Jogado para cima: o chapéu sai da cabeça com a velocidade dele (e um pouco mais para
        cima) e cai no chão como objeto. Ele vai buscar depois (`colecao.cabeca` não muda)."""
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
        if self._rng.random() < 0.5:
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
        del self._soltos[ident]
        if self._arrasto is not None and self._arrasto.ident == ident:
            self._arrasto = None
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
        id, self._chapeu_novo_alvo = self._chapeu_novo_alvo, None
        return id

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
            if self._arrasto is not None and self._arrasto.ident == ident:
                self._arrasto = None
        self.vestir_chapeu(id)
        self.colecao.cena_feita(id, self.dia)

    def consumir_troca(self) -> tuple[str, str, bool] | None:
        """(alvo, fala, guarda o atual) da troca: a do dia, se tem; senão sorteia outro chapéu
        ganho, revelado e conhecido (fora o da cabeça e os que estão na tela). Sem chapéu na
        cabeça não sorteia: o dono deixou ele sem."""
        t, self._troca = self._troca, None
        if t is not None:
            return t
        if self.chapeu.lugar != "cabeca":
            return None
        atual = self.chapeu.modelo
        fora, ganhos = self.nomes_fora(), self._revelados()
        cands = [c.id for c in _chapeus.CHAPEUS
                 if c.id in ganhos and c.id != atual and _chapeus.menu_de(c.id) not in fora]
        return (self._rng.choice(cands), "chapeu_troca", True) if cands else None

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
        col = self.colecao
        for id in list(col.pendentes):
            if not _chapeus.conhecido(id):
                continue
            if self._na_cabeca_dele(id):
                col.cena_feita(id, self.dia)
                continue
            if self._fora_da_cabeca(id):
                col.pendentes.remove(id)
                col.mudou = True
                continue
            self._chapeu_novo_alvo = id
            if self.diretora.iniciar(Evento.CHAPEU_NOVO, self):
                return True
            self._chapeu_novo_alvo = None
            return False
        return False

    def _troca_do_dia_passo(self) -> bool:
        """O dia virou (ou é data especial): na primeira vez livre do dia, troca de chapéu."""
        data = chapeu_do_dia(self._agora.date())
        alvo = self.colecao.troca_do_dia(self.dia, data)
        if alvo is None or (alvo and self._fora_da_cabeca(alvo)):
            return False
        if not self.memoria.primeira_vez_hoje("dia_cena_data", self.dia):
            return False
        fala = f"chapeu_data_{alvo}" if alvo and alvo == data else ("chapeu_troca" if alvo else "")
        self._troca = (alvo, fala, False)
        if self.diretora.iniciar(Evento.TROCAR_CHAPEU, self):
            return True
        self._troca = None
        return False

    def _marco_passo(self) -> bool:
        """Um marco novo na memória ("décima vez que você me joga"): comenta, um por vez."""
        if self._t - self._marco_em < MARCO_GAP_S:
            return False
        p = self.memoria.marco_pendente()
        if p is None:
            return False
        nome, marco = p
        self._marco_em = self._t
        self.memoria.marco_comentado(nome, marco)
        return self.dizer(f"memoria_{nome}", quantos=marco)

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

    def _memoria_passo(self) -> None:
        """A cada quadro: o dia de convivência, o sono em curso e a checagem dos segredos."""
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
        """Dá para entregar algo a ele agora? (acordado, no chão, sem cena nem botão)"""
        return (self._sono == "acordado" and self.diretora.ativa is None and self._botao is None
                and self._chegada is None and not self._tela_cheia and self.mundo.estado == "chao"
                and not self.mundo.no_ar)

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
        """O dono entregou o skate: se ele pode (acordado, no chão, sem cena), sobe."""
        if not self._pode_receber():
            self._falar_solto("skate_depois", 0.5)
            return
        self.locutor.calar()
        self._reacao_humor, self._reacao_ate = None, 0.0
        self._skate_entregue = ident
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
                self._skate_entregue, self._skate_ja_em_cima = ident, True
                self.locutor.calar()
                self._reacao_humor, self._reacao_ate = None, 0.0
                if not self.diretora.iniciar(Evento.SKATE, self):
                    self._skate_entregue, self._skate_ja_em_cima = None, False
                    return False
                if self._rng.randrange(2) == 0:
                    self.dizer("skate_em_cima")
                return True
        return False

    def consumir_skate_ja_em_cima(self) -> bool:
        """A cena do skate pergunta uma vez se ele já está em cima (pula a caminhada)."""
        ja, self._skate_ja_em_cima = self._skate_ja_em_cima, False
        return ja

    def skate_largado(self, so_parado: bool = False) -> int | None:
        """O skate do inventário que ele pode pegar: o recém-entregue ou um parado no chão."""
        e = self._skate_entregue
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
        del self._soltos[ident]
        if self._arrasto is not None and self._arrasto.ident == ident:
            self._arrasto = None
        self._skate_entregue = None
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
        x0, x1 = self.area[0] + SKATE_MEIO * u, self.area[0] + self.area[2] - SKATE_MEIO * u
        x = self.mundo.x + 0.8 * self.lado
        if x > x1:
            x = self.mundo.x - 0.8 * self.lado
        x = min(max(x, x0), x1)
        sk = Skate(x, self.area[1] + self.area[3] - SKATE_ALTO * u, u, self.k)
        sk.no_chao = True
        ident = self.soltar(sk)
        self._soltos[ident].do_menu = True
        if self._skate_para_guardar and terminou:   # a volta antes de guardar: guarda em seguida
            self._soltos[ident].parado_s, self._soltos[ident].ja_andou = RECOLHE_S, True
        self._skate_para_guardar = False
        return ident

    # ------------------------------------------------------------ pista de skate
    def pode_pista(self) -> bool:
        """O skate está no inventário e cabe uma pista com espaço para embalar dos dois lados."""
        precisa = 2 * (PISTA_MEIO * self._u() + 2.5 * self.lado)
        return "skate" not in self.nomes_fora() and self.area[2] >= precisa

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

    def montar_skate_do_inventario(self) -> dict | None:
        """Tira o skate do inventário direto para os pés (o chão sobe junto)."""
        if "skate" in self.nomes_fora():
            return None
        self._reservados.add("skate")
        self.mundo.altura_extra = self.altura_skate
        return self.segurar("skate", "pes", rodas=0.0)

    def guardar_skate_dos_pes(self) -> None:
        """Desce do skate e ele volta ao inventário (some encolhendo)."""
        if "skate" not in self._reservados:
            return
        self._reservados.discard("skate")
        self.mundo.altura_extra = 0.0
        if self._mao is not None and self._mao.nome == "skate":
            self.guardar()

    @property
    def altura_skate(self) -> float:
        return (SKATE_ALTO + SKATE_DECK) * self._u()

    def _skate_passando(self, s: _Solto) -> None:
        """Skate arremessado cruzando o Blip: susto, uma vez por passagem."""
        o, m = s.obj, self.mundo
        dx = abs(o.x - m.x)
        if dx > self.lado:
            s.passou = False
            return
        chao = self.area[1] + self.area[3]
        if (s.passou or o.pego or abs(o.vx) < 300.0 * self.k or dx > 0.4 * self.lado
                or o.y < chao - self.lado):
            return
        s.passou = True
        if self._sono == "acordado" and self._reacao_humor is None:
            self._reagir(Humor.SURPRESO, 0.6)
            self.olhar_ponto(o.x, o.y, 0.8)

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
            elif tipo == "pousou":
                g = ("presente_chegou" if aviso[1:] == ("presente",)
                     else "caixa_chegou" if isinstance(s.obj, CaixaPapelao) else "carta_chegou")
                self._fala_rede(g, nome=s.obj.de)
            elif tipo == "rasgou":
                if getattr(s.obj, "de", ""):
                    self._fala_rede("presente_rasgou", nome=s.obj.de)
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
        self.guardar()
        for s in self._soltos.values():
            if not s.do_menu and not s.fica:   # os do inventário só somem quando o dono guarda
                s.sumindo = True

    # ------------------------------------------------------------ recolher o que ficou no chão
    def _esquecido(self, ident: int, s: _Solto) -> bool:
        """Conta para o recolhimento: do inventário, parado no chão, sem ninguém usando."""
        o = s.obj
        return (s.do_menu and not s.sumindo and not o.pego and o.em_repouso
                and not isinstance(o, BombaTinta) and ident not in self._linhas
                and ident != self.pipa_do_blip
                and o.y >= self.area[1] + self.area[3] - 0.5 * self.lado)

    def _contar_esquecidos(self, dt: float) -> None:
        for ident, s in self._soltos.items():
            s.parado_s = s.parado_s + dt if self._esquecido(ident, s) else 0.0

    def item_esquecido(self) -> int | None:
        """O item há mais tempo esquecido, se já passou de RECOLHE_S."""
        cands = [(s.parado_s, i) for i, s in self._soltos.items() if s.parado_s >= RECOLHE_S]
        return max(cands)[1] if cands else None

    def ainda_esquecido(self, ident: int) -> bool:
        s = self._soltos.get(ident)
        return s is not None and s.parado_s > 0.0

    def zerar_esquecido(self, ident: int) -> None:
        s = self._soltos.get(ident)
        if s is not None:
            s.parado_s = 0.0

    def consumir_guardar_alvo(self) -> int | None:
        ident, self._guardar_alvo = self._guardar_alvo, None
        return ident

    def _voo_passo(self) -> bool:
        """De tanto em tanto ele sai voando pela tela por conta própria, sem esperar o mouse
        parar nem a vez dos atos (o sorteio do diretor sozinho deixava o voo raro demais)."""
        if not self.voo_espontaneo:
            return False
        if self._voar_em is None:
            self._voar_em = self._t + self._rng.uniform(*VOO_PRIMEIRO)
        if self._parado >= VOO_ATE_PARADO:           # largado (ou pegando no sono): só depois de mexer
            self._voar_em = max(self._voar_em, self._t + VOO_DEPOIS_DE_PARADO)
            return False
        if not self.livre or self._arrasto is not None or self._t < self._voar_em:
            return False
        self._voar_em = self._t + self._rng.uniform(*VOO_INTERVALO)
        return self.diretora.iniciar(Evento.PASSEIO_VOANDO, self)

    def _recolher_passo(self) -> bool:
        """Livre e com algo esquecido há 40 s: vai recolher (às vezes anda no skate antes)."""
        if (not self.livre or self.mundo.estado != "chao" or self._arrasto is not None
                or self._t < self._recolher_em):
            return False
        ident = self.item_esquecido()
        if ident is None:
            return False
        s = self._soltos[ident]
        if isinstance(s.obj, Chapeu) and self.chapeu.lugar == "fora":    # sem chapéu: veste
            if self._buscar(ident):
                self._recolhendo = True
                return True
            return False
        if isinstance(s.obj, Skate) and not s.ja_andou and self._rng.random() < SKATE_ANTES:
            self._skate_entregue, self._skate_para_guardar = ident, True
            if self.diretora.iniciar(Evento.SKATE, self):
                self._recolhendo = True
                return True
            self._skate_entregue, self._skate_para_guardar = None, False
            return False
        self._guardar_alvo = ident
        if self.diretora.iniciar(Evento.GUARDAR, self):
            self._recolhendo = True
            return True
        self._guardar_alvo = None
        return False

    def recolher_item(self, ident: int) -> bool:
        """Pega o item do chão: some da tela, aparece um instante na mão e volta ao inventário
        (a cena chama guardar() depois)."""
        s = self._soltos.get(ident)
        if s is None or s.sumindo or s.obj.pego:
            return False
        o = s.obj
        del self._soltos[ident]
        if self._arrasto is not None and self._arrasto.ident == ident:
            self._arrasto = None
        if isinstance(o, Chapeu):
            self.segurar(o.nome, "dir", modelo=o.modelo)
        else:
            self.segurar(o.nome, "dir")
        if self._rng.random() < 0.5:
            self.dizer("guarda_item")
        return True

    def _aderecos_passo(self, dt: float) -> None:
        m = self._mao
        if m is not None:
            m.estado["t"] = m.estado.get("t", 0.0) + dt
            if m.sumindo:
                m.f -= dt / ADERECO_S
                if m.f <= 0:
                    self._mao = None
                else:
                    m.estado["escala"] = m.f * m.f
            else:
                m.f = min(1.0, m.f + dt / ADERECO_S)
                m.estado["escala"] = _volta(m.f)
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
            if s.sumindo:
                s.alfa -= dt / SUMIR_SOLTO_S
                if s.alfa <= 0:
                    del self._soltos[ident]

    # ------------------------------------------------------------ linha da pipa
    def _linhas_passo(self, dt: float) -> None:
        """Uma linha para cada pipa com a linha na mão de alguém; a largada vira fade."""
        for l in self._linhas_fade:
            l.alfa -= dt / LINHA_FADE_S
        self._linhas_fade = [l for l in self._linhas_fade if l.alfa > 0]
        for ident in list(self._linhas):
            s = self._soltos.get(ident)
            o = None if s is None else s.obj
            if o is not None and s.sumindo and o.segura is not None:
                o.soltar_linha()                        # guardaram voando: a linha some junto
            if o is None or (o.segura is None and (s.sumindo or o.ponta_solta is None)):
                l = self._linhas.pop(ident)
                l.dono = "fade"
                self._linhas_fade.append(l)
        for ident, s in self._soltos.items():
            o = s.obj
            if not isinstance(o, Pipa) or s.sumindo:
                continue
            mao = o.segura if o.segura is not None else o.ponta_solta
            if mao is None:
                continue
            l = self._linhas.get(ident)
            if l is None:
                self._id_linha += 1
                l = self._linhas[ident] = Linha(self._id_linha, 0, 0, 0, 0, 1.0, "cursor")
            l.x0, l.y0 = mao
            l.x1, l.y1 = o.x, o.y
            if o.segura is None:
                l.dono = "solta"
            else:
                l.dono = "blip" if ident == self.pipa_do_blip else "cursor"

    def pipa_da_linha(self, lid: int) -> int | None:
        """A pipa (id do solto) presa à linha viva `lid`."""
        return next((i for i, l in self._linhas.items() if l.id == lid), None)

    def clicar_linha(self, lid: int, gx: float, gy: float) -> str:
        """Clique na linha: corta a do Blip, agarra a solta. Devolve "cortou", "agarrou" ou ""."""
        ident = self.pipa_da_linha(lid)
        if ident is None:
            return ""
        l, s = self._linhas[ident], self._soltos.get(ident)
        if s is None or s.sumindo:
            return ""
        o = s.obj
        self._interagiu()
        if l.dono == "blip":
            _, t = dist_param(l, gx, gy)
            cx, cy = ponto(l, t)
            self._id_linha += 1
            self._linhas_fade.append(Linha(self._id_linha, l.x0, l.y0, cx, cy, 1.0, "fade"))
            o.cortar((cx, cy))
            self.pipa_do_blip = None
            l.x0, l.y0, l.dono = cx, cy, "solta"
            if self.diretora.ativa is not None:
                self.diretora.cancelar("corte")
            if self._sono == "acordado":
                self.locutor.calar()
                self._reacao_humor = None
                self._reagir(Humor.SURPRESO, 0.8)
                self.dizer("pipa_cortou")
            return "cortou"
        if l.dono == "solta" and s.do_menu:
            self._arrasto = _Arrasto(ident, gx, gy, True)
            o.pegar(gx, gy)
            l.x0, l.y0, l.dono = gx, gy, "cursor"
            return "agarrou"
        return ""

    def linhas(self) -> list[Linha]:
        return [Linha(**vars(l)) for l in (*self._linhas.values(), *self._linhas_fade)]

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
            if self._arrasto is not None and self._arrasto.ident == ident:
                self._arrasto = None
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
            self._fala_rede("rabisco_visto", nome=s.obj.de)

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
        if self._arrasto is not None and self._arrasto.ident == ident:
            self._arrasto = None
        itens = [dict(i) for i in s.obj.conteudo]
        s.obj.enviar()
        self._interagiu()
        self.olhar_ponto(s.obj.x, s.obj.y - self.lado, 1.5)
        return itens

    def carta_resultado(self, ok: bool, rotulo: str, tipo: str = "carta") -> None:
        """O app avisa se a carta (caixa, avião) chegou no outro PC."""
        g = {"caixa": ("caixa_enviada", "caixa_falhou"), "aviao": ("aviao_enviado", "aviao_falhou")}.get(
            tipo, ("carta_enviada", "carta_falhou"))
        self._fala_rede(g[0] if ok else g[1], nome=rotulo)

    def _esperando(self) -> int:
        """Quantas coisas de fora estão na tela esperando abrir."""
        n = 0
        for s in self._soltos.values():
            o = s.obj
            if s.sumindo or s.do_menu or not getattr(o, "de", ""):
                continue
            if isinstance(o, (Carta, CaixaPapelao)) and o.conteudo and not o.aberta:
                n += 1
            elif isinstance(o, Aviao):
                n += 1
        return n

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
            sentido = self._rng.choice((-1.0, 1.0))
            x = a[0] - 40 * k if sentido > 0 else a[0] + a[2] + 40 * k
            y = a[1] + self._rng.uniform(0.15, 0.4) * a[3]
            av = Aviao(x, y, sentido, k, a)
            av.entrar()
            av.de, av.texto = de, papel.get("texto", "")
            ident = self.soltar(av)
            self._soltos[ident].fica = True
            self._fala_rede("aviao_chegou", nome=de)
            self._contar("cartas")
            return True
        margem = 0.1 * a[2]
        x = self._rng.uniform(a[0] + margem, a[0] + a[2] - margem)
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
            del self._soltos[ident]
            if self._arrasto is not None and self._arrasto.ident == ident:
                self._arrasto = None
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
            del self._soltos[ident]
            if self._arrasto is not None and self._arrasto.ident == ident:
                self._arrasto = None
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
            obj.vx = (i - (len(itens) - 1) / 2) * 120 * k
            obj.vy = -150 * k                    # um pulinho (a tinta não pode cair forte e estourar)
            if isinstance(obj, Aviao):
                obj.x0, obj.y0, obj.t = obj.x, obj.y - 20 * k, 0.0
            nid = self.soltar(obj)
            ns = self._soltos[nid]
            ns.do_menu = bool(d.get("_menu"))
            ns.sem_carta_ate = self._t + 1.5         # o pulinho para fora não cai de volta
            ns.fica = not ns.do_menu
            if isinstance(obj, BombaTinta) and d.get("_de") and not ns.do_menu:
                r = self._rng
                tx = r.uniform(a[0] + 0.08 * a[2], a[0] + 0.92 * a[2])
                ty = r.uniform(a[1] + 0.1 * a[3], a[1] + 0.85 * a[3])
                obj.lancar_ate(tx, ty, r.uniform(*BOMBA_VOO_S), r.uniform(150, 400) * k)
        if itens and dentro.de:
            if any(i.get("tipo") == "rabisco" for i in itens):
                self._fala_rede("rabisco_chegou", nome=dentro.de)
            else:
                self._fala_rede("caixa_lida" if isinstance(dentro, CaixaPapelao) else "carta_lida", nome=dentro.de)

    # ------------------------------------------------------------ aviãozinho pela rede
    def mandar_aviao(self, ident: int, par: str, rotulo: str) -> bool:
        """O papel vira aviãozinho para `par`: o Blip dobra e joga para fora da tela (se não
        puder agora, o papel mesmo sai voando). Quando passa da borda, vai para a rede."""
        s = self._soltos.get(ident)
        if s is None or s.sumindo or not isinstance(s.obj, Papel) or s.obj.de:
            return False
        if self._arrasto is not None and self._arrasto.ident == ident:
            self._arrasto = None
        o = s.obj
        del self._soltos[ident]
        self._interagiu()
        self._aviao_rede = {"para": par, "rotulo": rotulo, "texto": o.texto}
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
        envio, self._aviao_rede = self._aviao_rede, None
        if envio is None:
            return None
        av = Aviao(x, y, sentido, self.k, self.area)
        av.sair()
        av.texto = envio["texto"]
        av._envio = envio
        return self.soltar(av)

    def _aviao_saiu(self, s: _Solto) -> None:
        envio = getattr(s.obj, "_envio", None)
        s.sumindo = True
        s.alfa = 0.0
        if envio is not None:
            self._envios.append((envio["para"], "aviao", [{"tipo": "papel", "texto": envio["texto"]}],
                                 envio["rotulo"]))

    def consumir_envios(self) -> list[tuple[str, str, list[dict], str]]:
        """O que já pode ir para a rede: (par, tipo, itens, rótulo). O app manda."""
        e, self._envios = self._envios, []
        return e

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
        self.pares_rede = [(str(p[0]), correio.limpar_nome(p[1]) or "Blip") for p in pares]
        self._estados_passo({str(p[0]): (correio.limpar_nome(p[1]) or "Blip", p[2] if len(p) > 2 else "")
                             for p in pares})
        novos = [r for i, r in self.pares_rede if i not in self._pares_vistos]
        self._pares_vistos |= {i for i, _ in self.pares_rede}
        if novos and self._t - self._rede_chegou_em >= REDE_CHEGOU_GAP_S:
            self._rede_chegou_em = self._t
            if len(novos) == 1:
                self._fala_rede("rede_chegou", nome=novos[0])
            else:
                self._fala_rede("rede_chegaram", quantos=len(novos), nomes=", ".join(novos[:3]))
        self._chapeus_passo({str(p[0]): (correio.limpar_nome(p[1]) or "Blip", p[3] if len(p) > 3 else "")
                             for p in pares})

    def _estados_passo(self, estados: dict[str, tuple[str, str]]) -> None:
        mudou = []
        for i, (rotulo, estado) in estados.items():
            antes = self._estados_rede.get(i)
            if antes is not None and estado and estado != antes and estado in ESTADOS_FALA:
                mudou.append((rotulo, estado))
        self._estados_rede = {i: e for i, (_, e) in estados.items()}
        if not mudou or self._t - self._estado_fala_em < ESTADO_FALA_GAP_S:
            return
        if self._rng.random() >= ESTADO_FALA_CHANCE:
            return
        rotulo, estado = self._rng.choice(mudou)
        self._estado_fala_em = self._t
        self._fala_rede("rede_" + estado, nome=rotulo)
        if estado == "dancando":                     # o do outro está dançando: dança junto
            self._cena_pendente = (Evento.DANCAR, self._t + CENA_PENDENTE_S)

    def _chapeus_passo(self, chapeus: dict[str, tuple[str, str]]) -> None:
        """Repara no chapéu dos outros: igual ao dele, um que ele não tem (pista) ou um que não conhece."""
        mudou = []
        for i, (rotulo, chapeu) in chapeus.items():
            chapeu = _chapeus.conferir_id(chapeu)
            if chapeu and chapeu != self._chapeus_rede.get(i):
                mudou.append((rotulo, chapeu))
        self._chapeus_rede = {i: _chapeus.conferir_id(c) for i, (_, c) in chapeus.items()}
        ganhos = self.colecao.ganhos
        candidatos = []
        for rotulo, chapeu in mudou:
            if chapeu in ganhos:
                candidatos.append((rotulo, chapeu, "rede_chapeu_igual"))
            elif _chapeus.conhecido(chapeu):
                if self._pistas_dia.get(chapeu) != self.dia:
                    candidatos.append((rotulo, chapeu, f"pista_{chapeu}"))
            else:
                candidatos.append((rotulo, chapeu, "rede_chapeu_novo"))
        if not candidatos or self._t - self._estado_fala_em < ESTADO_FALA_GAP_S:
            return
        if self._rng.random() >= ESTADO_FALA_CHANCE:
            return
        rotulo, chapeu, gatilho = self._rng.choice(candidatos)
        self._estado_fala_em = self._t
        if gatilho.startswith("pista_"):
            self._pistas_dia[chapeu] = self.dia
        self._fala_rede(gatilho, nome=rotulo)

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

    def _fala_rede(self, gatilho: str, **valores) -> None:
        """Fala sobre a rede ou o correio: espera ele estar livre (sem atropelar cena nem fala)."""
        self._falas_pendentes = [p for p in self._falas_pendentes if p[0] != gatilho]
        self._falas_pendentes.append((gatilho, valores, self._t + FALA_PENDENTE_S))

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
        self._fala_rede("nome_ok", nome=nome)

    def _rede_passo(self) -> None:
        t = self._t
        self._falas_pendentes = [p for p in self._falas_pendentes if p[2] > t]
        if self._nome_fase == "esperando" and t >= self._nome_em and self.livre and not self.silenciado:
            if self.dizer("pergunta_nome"):
                self._nome_fase = "falando"
        elif self._nome_fase == "falando" and not self.locutor.falando:
            self._nome_fase = "feito"
            self.locutor.calar()                 # o balão de escrever toma o lugar da pergunta
            self._pedido_menu = (None, "nome")
        if self._falas_pendentes and self.livre:
            gatilho, valores, _ = self._falas_pendentes.pop(0)
            self.dizer(gatilho, **valores)
        cp = self._cena_pendente
        if cp is not None and (t > cp[1] or self._sono != "acordado"):
            self._cena_pendente = None
        elif cp is not None and self.livre and not self._falas_pendentes:
            self._cena_pendente = None
            self.diretora.iniciar(cp[0], self)

    # ------------------------------------------------------------ comandos
    def silenciar(self, sim: bool) -> None:
        self.silenciado = bool(sim)
        if self.silenciado:
            self.locutor.calar()

    def definir_frequencia(self, nome: str) -> None:
        self._freq = nome if nome in INTERVALO_FALA else "normal"
        self._falta = self._intervalo() * self._mult

    def definir_sinais(self, volume: float | None = None, caps: bool | None = None,
                       copias: int | None = None, spotify: bool | None = None) -> None:
        """Leitura do sistema (a cada ~1 s): volume mestre 0..1, Caps Lock ligado, número de
        sequência da área de transferência. None = não conseguiu ler."""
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
        self.mundo.definir_area(self.area)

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

    def clicar_caixa(self, gx: float, gy: float) -> bool:
        if self.caixa is None or not self.caixa.acerta(gx, gy):
            return False
        self.caixa.abrir()
        return True

    def _caixa_passo(self, dt: float) -> None:
        cx = self.caixa
        if cx is None:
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
            anuncio, self._anuncio = self._anuncio, None
            if anuncio is not None:
                self.dizer(anuncio)
            elif not self.dizer("caixa"):
                self.dizer("abrir")
        if cx.acabou:
            self.caixa = None

    def dizer(self, gatilho: str, **valores) -> bool:
        """Diz uma fala do gatilho. `{nome}`, `{nomes}`, `{quantos}` e `{eu}` no texto viram os
        valores dados (ou, sem eles, os da rede: o primeiro Blip, todos, quantos, o seu nome)."""
        if self.silenciado or self._tela_cheia:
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
        self._interagiu()
        self.diretor.clique(self._t)
        self._hover, self._dist_ant = 0.0, None
        self._pouso_skate = False
        flagra = False
        ativa = self.diretora.ativa
        self._puxando = None
        if self._em_atualizacao:                 # atualizando: o clique não interrompe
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
            self.mundo.pegar(b.x0, b.y0, self._t)
            self._freio_pendente = False
            if self._rng.randrange(3) == 0:
                self.dizer("arrastado")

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
            self._voo = math.hypot(*self.mundo.vel)
            if self._voo > JOGADA_FORTE * self.mundo.k:
                self._contar("arremessos")
            if self.mundo.vel[1] < -CHAPEU_CAI_VY * self.mundo.k and self.chapeu.lugar == "cabeca":
                self._derrubar_chapeu()
            self._freio_pendente = self._voo > JOGADO_VEL * self.mundo.k and self._sortear_freio()
            return
        if b.ignorar or b.carinho or self._t - b.t0 >= TOQUE_S:
            return
        self._toque()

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

    def _toque(self) -> None:
        self._contar("cutucadas")
        if self.locutor.falando:
            self.locutor.completar()
            return
        t = self._t
        seguida = t - self._ultima_cutucada < CUTUCADA_SEGUIDA_S
        self._cutucadas = self._cutucadas + 1 if seguida else 1
        self._ultima_cutucada = t
        n = self._cutucadas
        if n <= 2:
            self.animador.pular()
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

    def _carinho(self) -> None:
        self._contar("carinhos")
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
            self.animador.gesto(Gesto.PENDURADO, 0.2)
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
        if d < RAIO_ATENTO * k:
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
    def _sono_passo(self, mexeu: bool) -> None:
        t, s = self._t, self._sono
        if s == "acordado":
            if (self._parado >= SONOLENTO_S and self._botao is None and self._chegada is None
                    and self.diretora.ativa is None
                    and not self.mundo.no_ar and self.mundo.estado != "arrastado"):
                self._sono = "sonolento"
        elif s == "sonolento":
            if mexeu or self._botao is not None:
                self._sono = "acordado"
            elif self._parado >= DORMINDO_S:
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
        return "papo"

    def _espontanea_passo(self, dt: float) -> None:
        if self._sono != "acordado" or self._chegada is not None:
            return
        self._falta -= dt
        if self._falta > 0:
            return
        if (self.silenciado or self._parado < QUIETO_PRA_FALAR_S or self._botao is not None
                or self.diretora.ativa is not None or self.atualizando
                or self.mundo.estado not in ("chao", "janela") or self.locutor.ativo):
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
            self.saiu_topo = True
            return
        if nome == "pousou":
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
            self._reagir(Humor.CONFUSO, TONTO_S)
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
        if self._chegada is None or self._chegada == "caixa":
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
        if self._reacao_humor is not None and t < self._reacao_ate:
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
        mexeu = self._ler_mouse(dt, mouse)
        self._botao_passo()
        self._sono_passo(mexeu)
        self._memoria_passo()
        self._atencao_passo(dt, self.cursor if mouse is not None else None)
        if not self._tela_cheia:
            self._espontanea_passo(dt)
        self._janela_passo()
        self._atualizar_passo()
        if self.diretora.ativa is not None:
            self.diretora.passo(dt)
        elif self.atualizando:                   # esperando a hora da cena: nada de novo
            pass
        elif self._buscar_chapeu_passo():
            pass
        elif self._recolher_passo():
            pass
        elif self._voo_passo():
            pass
        elif self.livre and (self._chapeu_novo_passo() or self._troca_do_dia_passo()
                             or self._marco_passo()):
            pass
        elif self.livre:
            oc = self.ocasioes.tick(self._t, hora, dia, self.agitacao)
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
        self._freio_passo()
        self._rede_passo()
        self._pipa_blip_passo()
        self._aderecos_passo(dt)
        self._linhas_passo(dt)
        self.manchas.passo(dt)
        self.animador.helice = self.mundo.estado == "helice"
        self._chegada_passo(dt)
        self._caixa_passo(dt)
        self._humor_passo()
        u = self._u()
        ax, ay = self.mundo.acel
        quadro = self.animador.passo(dt if dt > 0 else 1e-4, self.mundo.andando, (ax / u, ay / u))
        self._chapeu_voo_passo()
        self.chapeu.passo(dt, ay / u, ax / u, self._sono == "dormindo")
        quadro = replace(quadro, **self.chapeu.campos())
        self._quadro = quadro
        return self._saida(quadro)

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
                   and self.manchas.repouso and not self._linhas and not self._linhas_fade
                   and self.caixa is None)
        return Saida(quadro=quadro, x=x, y=y, lado=self.lado, recorte=m.recorte(), balao=balao,
                     soltos=soltos, mao=mao, escondido=m.sumido, repouso=repouso,
                     manchas=self.manchas.lista(), linhas=self.linhas(), caixa=self.caixa)
