"""Mundo do Blip: posição na tela, andar, pular, gravidade, arrastar e jogar.

Tudo em pixel lógico. `x` é o centro do corpo e `y` a linha dos "pés"
(BASE_U do quadro). Velocidades e gravidade escalam com k = lado / 64.
"""
from __future__ import annotations

import math
from collections import deque
from dataclasses import dataclass

from .mola import Mola, mola_parada, mola_passo

GRAVIDADE = 2600.0
VEL_ANDAR, VEL_DEVAGAR = 45.0, 18.0
ACEL_ANDAR, FREIO_ANDAR = 110.0, 90.0
VEL_CORRER, ACEL_CORRER, FREIO_CORRER = 125.0, 320.0, 260.0   # correr atrás da bola
QUIQUE_PERDA = 0.65          # perde 65% da velocidade vertical ao quicar
QUIQUE_MIN = 120.0           # abaixo disso, para de quicar
PAREDE_PERDA = 0.5
ATRITO = 6.0                 # 1/s, deslizando no chão
JOGAR_JANELA_S = 0.08
JOGAR_MAX = 2500.0
TONTO_VEL, TONTO_INVERSOES, TONTO_JANELA_S, TONTO_RECARGA_S = 800.0, 4, 1.5, 10.0
ANTECIPA_S = 0.12
HELICE_LIMITE = 250.0
HELICE_VEL, HELICE_BALANCO = 140.0, 12.0
FREIO_S, FREIO_AMORTECE = 0.3, 12.0  # freio de hélice no ar: quanto dura e quanto segura (1/s)
VOO_VEL, VOO_ACEL = 280.0, 800.0     # passeio voando: velocidade de cruzeiro e aceleração (× k)
MARGEM = 0.45                # meia largura do corpo, em lados
DEGRAU = 0.4                 # lados: diferença de chão entre monitores que ele vence andando
JUNTA = 4.0                  # px: folga para dois monitores contarem como lado a lado
PASSAGEM_MIN = 2.0           # lados: altura em comum que a borda precisa ter para ele passar
SUBPASSO = 1 / 120
MAX_DT = 10.0


@dataclass
class Superficie:
    x0: float
    x1: float
    y: float
    dono: object = None


class Mundo:
    def __init__(self, area: tuple[float, float, float, float], lado: float):
        self.area = tuple(float(v) for v in area)
        self.monitor = self.area          # o monitor inteiro da área (com a barra de tarefas)
        self.lado = float(lado)
        self._telas: list[tuple[tuple, tuple]] = []   # (área, monitor) de todos os monitores
        self._passagem: tuple[tuple, tuple] | None = None   # monitor vizinho para onde está indo
        self.x = self.area[0] + self.area[2] / 2
        self.y = self._chao_y()
        self.vx = self.vy = 0.0
        self.estado = "chao"
        self._janela: Superficie | None = None
        self._sobre: Superficie | None = None      # superfície onde está (janela)
        self._alvo_x: float | None = None
        self._devagar = False
        self._rapido = False
        self._ignorar = None              # dono da janela de onde ele acabou de descer
        self._antecipa: float | None = None
        self._salto: tuple[float, float] | None = None
        self._helice_alvo: tuple[float, float] | None = None
        self._voo_livre = False           # voo de passeio (qualquer ponto, paira ao chegar)
        self._sair_topo = False           # subindo para sair pela borda de cima (atualização)
        self._freio = 0.0                 # s de freada que faltam (freio de hélice no ar)
        self._cravar = False              # manobra de skate: pousa sem quicar e segue rolando
        self._t = 0.0
        self._hist: deque[tuple[float, float, float]] = deque(maxlen=40)
        self._grab = (0.0, 0.0)
        self._inversoes: deque[float] = deque()
        self._ultimo_sinal = 0
        self._tonto_em = -1e9
        self._eventos: list[tuple[str, float]] = []
        self._sumir = Mola()
        self._sumir_alvo = 0.0
        self._sumir_lado = "baixo"
        self._v_antes = (0.0, 0.0)
        self.acel = (0.0, 0.0)

    # ------------------------------------------------------------ geometria
    @property
    def k(self) -> float:
        return self.lado / 64.0

    altura_extra = 0.0                # px: o chão sobe isso (em cima do skate)

    def _chao_y(self) -> float:
        return self.area[1] + self.area[3] - self.altura_extra

    def _limites_x(self) -> tuple[float, float]:
        m = MARGEM * self.lado
        lo, hi = self.area[0] + m, self.area[0] + self.area[2] - m
        if self._passagem is not None:                  # indo para o vizinho: as duas áreas valem
            a = self._passagem[0]
            lo, hi = min(lo, a[0] + m), max(hi, a[0] + a[2] - m)
        return lo, hi

    def limites_x(self) -> tuple[float, float]:
        return self._limites_x()

    def _limita_x(self, x: float) -> float:
        lo, hi = self._limites_x()
        if self.estado == "janela" and self._sobre is not None:
            lo, hi = max(lo, self._sobre.x0), min(hi, self._sobre.x1)
        return max(lo, min(hi, x))

    @property
    def vel(self) -> tuple[float, float]:
        return self.vx, self.vy

    @property
    def andando(self) -> float:
        if self.estado not in ("chao", "janela"):
            return 0.0
        return max(-1.0, min(1.0, self.vx / (VEL_ANDAR * self.k)))

    @property
    def chegou(self) -> bool:
        return self._alvo_x is None and abs(self.vx) < 2 and self.estado in ("chao", "janela")

    @property
    def apoio(self):
        """Dono da janela em que está sentado (ou None)."""
        return self._sobre.dono if self.estado == "janela" and self._sobre is not None else None

    @property
    def voando(self) -> bool:
        """Em voo livre e ainda indo para um destino."""
        return self.estado == "helice" and self._voo_livre and self._helice_alvo is not None

    @property
    def no_ar(self) -> bool:
        return self.estado in ("ar", "helice") or self._antecipa is not None

    @property
    def acima_do_chao(self) -> float:
        return self._chao_y() - self.y

    # ------------------------------------------------------------ monitores
    def definir_telas(self, telas) -> None:
        """(área livre, monitor inteiro) de cada monitor ligado, em pixel lógico."""
        self._telas = [(tuple(float(v) for v in a), tuple(float(v) for v in g)) for a, g in telas]
        if self._passagem is not None and self._passagem not in self._telas:
            self._passagem = None                       # o monitor de destino saiu

    def saidas(self) -> list[tuple[str, tuple, tuple]]:
        """Monitores ao lado deste em que ele consegue entrar: ("esquerda" | "direita", área,
        monitor). Só lado a lado, com altura em comum para o corpo passar."""
        ax, ay, aw, ah = self.area
        chao = self._chao_y()
        r = []
        for a, g in self._telas:
            vx, vy, vw, vh = a
            if a == self.area:
                continue
            if abs(vx - (ax + aw)) <= JUNTA:
                qual = "direita"
            elif abs(vx + vw - ax) <= JUNTA:
                qual = "esquerda"
            else:
                continue
            if min(chao, vy + vh) - max(ay, vy) < PASSAGEM_MIN * self.lado:
                continue
            r.append((qual, a, g))
        return r

    def degrau(self, area) -> bool:
        """O chão do outro monitor está perto o bastante do daqui para ir andando."""
        return abs(area[1] + area[3] - self.altura_extra - self._chao_y()) <= DEGRAU * self.lado

    def atravessar(self, area, monitor, x: float) -> bool:
        """Vai para o monitor vizinho até `x`: andando (do chão) ou voando (de hélice, já no
        ar ao lado da borda). Ao entrar nele, a área passa a ser a de lá."""
        if self.estado not in ("chao", "helice") or self._antecipa is not None:
            return False
        area = tuple(float(v) for v in area)
        self._passagem = (area, tuple(float(v) for v in monitor))
        if self.estado == "helice":
            self._voo_livre, self._sair_topo = True, False
            self._helice_alvo = (float(x), area[1] + area[3] - self.altura_extra)
        else:
            self._alvo_x = float(x)
            self._devagar = self._rapido = False
        return True

    @property
    def atravessando(self) -> bool:
        return self._passagem is not None

    def _conferir_passagem(self) -> None:
        """Entrou no monitor vizinho: a área passa a ser a dele. Chão mais baixo: cai o
        degrau; mais alto (até um degrau): sobe."""
        p = self._passagem
        if p is None:
            return
        vx, vy, vw, vh = p[0]
        if not (vx <= self.x < vx + vw):
            return
        self._passagem = None
        self.area, self.monitor = p
        self._janela = None
        if self.estado == "chao":
            if self._chao_y() > self.y + 1:
                self.estado, self.vy = "ar", 0.0
            else:
                self.y = self._chao_y()

    # ------------------------------------------------------------ comandos
    def definir_area(self, area, monitor=None) -> None:
        self.area = tuple(float(v) for v in area)
        self.monitor = tuple(float(v) for v in monitor) if monitor else self.area
        if self._passagem is not None and self._passagem[0] == self.area:
            self._passagem = None
        self.x = max(self._limites_x()[0], min(self._limites_x()[1], self.x))
        if self.estado == "chao" or self.y > self._chao_y():
            self.y = self._chao_y()
        if self._alvo_x is not None:
            self._alvo_x = self._limita_x(self._alvo_x)

    def definir_lado(self, lado: float) -> None:
        self.lado = float(lado)
        self.definir_area(self.area)

    def definir_janela(self, sup: Superficie | None) -> None:
        antes = self._janela
        self._janela = sup
        if self.estado == "janela" and self._sobre is not None:
            if sup is None or sup.dono != self._sobre.dono:
                self._cair_da_janela()
            else:
                self.x += sup.x0 - self._sobre.x0
                self.y = sup.y
                self._sobre = sup
                if not (sup.x0 - 1 <= self.x <= sup.x1 + 1):
                    self._cair_da_janela()
        elif self._sair_topo:
            pass                                          # saindo pela borda de cima: janela não importa
        elif self.estado == "helice" and self._voo_livre:
            # passeio voando: a janela só importa se ele ia pousar no topo dela. Sumiu ou
            # trocou: segue voando e pousa no chão embaixo do ponto (nunca despenca).
            alvo = self._helice_alvo
            if alvo is not None and antes is not None and abs(alvo[1] - antes.y) < 1 \
                    and (sup is None or sup.dono != antes.dono):
                self._helice_alvo = (alvo[0], self._chao_y())
        elif self._helice_alvo is not None and (sup is None or (antes and sup.dono != antes.dono)):
            self._helice_alvo = None if sup is None else self._helice_alvo
            if sup is None:
                self.estado, self.vy = "ar", 0.0

    def _cair_da_janela(self) -> None:
        self.estado = "ar"
        self._sobre = None
        self._alvo_x = None
        self.vy = 0.0
        self._eventos.append(("caiu_janela", 0))

    def andar_para(self, x: float, devagar: bool = False, rapido: bool = False) -> None:
        if self.estado not in ("chao", "janela"):
            return
        self._alvo_x = self._limita_x(x)
        self._devagar, self._rapido = devagar, rapido and not devagar

    def parar(self) -> None:
        self._alvo_x = None
        self._passagem = None

    def descer(self) -> None:
        """Pula da janela para o chão (sem pousar nela de novo no caminho)."""
        if self.estado != "janela" or self._sobre is None:
            return
        self._ignorar = self._sobre.dono
        self.pular_para(self.x, self._chao_y())

    def colocar(self, x: float) -> None:
        """Põe no chão em x, parado (abrir o app, "Chamar o Blip")."""
        self.estado, self._sobre = "chao", None
        self._alvo_x = self._antecipa = self._helice_alvo = self._salto = self._passagem = None
        self._voo_livre = False
        self.vx = self.vy = 0.0
        self.x = self._limita_x(x)
        self.y = self._chao_y()

    def voar_para(self, x: float, y: float) -> None:
        """Passeio de hélice: vai (em linha reta, com aceleração) até o ponto e paira ali. Se o
        ponto é o chão ou o topo da janela ativa, pousa. Pode ser chamado de novo no ar."""
        if self.estado not in ("chao", "janela", "helice") or self._antecipa is not None:
            return
        lo, hi = self._limites_x()
        self._alvo_x = None
        self._sobre = None
        self._ignorar = None
        self.estado, self._voo_livre = "helice", True
        self._helice_alvo = (max(lo, min(hi, x)), max(self.area[1] + self.lado, min(self._chao_y(), y)))

    def subir_e_sair(self) -> None:
        """Liga a hélice e sobe reto até sumir pela borda de cima (sai para se atualizar).
        Lá em cima avisa "saiu_topo" e fica parado, sem pousar."""
        if self.estado not in ("chao", "janela", "helice") or self._antecipa is not None:
            return
        self._alvo_x = self._salto = None
        self._sobre = self._ignorar = None
        self.estado, self._voo_livre, self._sair_topo = "helice", True, True
        self._helice_alvo = (self.x, self.area[1] - 2 * self.lado)

    @property
    def fora_do_topo(self) -> bool:
        return self.y < self.area[1]

    def encerrar_voo(self) -> None:
        """Largou o voo no meio (cena cancelada): desce até o chão."""
        self._sair_topo = False
        self._passagem = None
        if self.estado == "helice" and self._voo_livre:
            self._helice_alvo = (self.x, self._chao_y())

    def frear_no_ar(self) -> bool:
        """Caindo (jogado): liga a hélice, segura o tranco e desce devagar até o chão."""
        if self.estado != "ar":
            return False
        self.estado, self._voo_livre, self._sobre = "helice", False, None
        self._helice_alvo = self._salto = None
        self._freio = FREIO_S
        return True

    def pular_para(self, x: float, y: float) -> None:
        if self.estado not in ("chao", "janela"):
            return
        self._alvo_x = None
        alto = self.y - y
        if alto > HELICE_LIMITE * self.k:
            self.estado, self._voo_livre = "helice", False
            self._sobre = None
            self._helice_alvo = (x, y)
            self._freio = 0.0
            self.vx = self.vy = 0.0
            return
        self._antecipa = ANTECIPA_S
        self._salto = (x, y)

    def _lancar(self, x: float, y: float) -> None:
        g = GRAVIDADE * self.k
        topo = max(0.0, self.y - y) + 30 * self.k          # sobe um pouco além do alvo
        vy0 = math.sqrt(2 * g * topo)
        t_sobe = vy0 / g
        t_desce = math.sqrt(2 * max(1.0, topo - (self.y - y)) / g)
        self.vx = (x - self.x) / (t_sobe + t_desce)
        self.vy = -vy0
        self.estado = "ar"
        self._sobre = None
        self._eventos.append(("pulou", 0))

    def manobra(self, vx: float, vy: float) -> None:
        """Pulo de skate (ollie): sai do chão com essa velocidade e, ao pousar, crava sem
        quicar e segue com o vx que tinha."""
        if self.estado != "chao" or self._antecipa is not None:
            return
        self._alvo_x = self._salto = None
        self.vx, self.vy = float(vx), float(vy)
        self.estado, self._sobre, self._cravar = "ar", None, True
        self._eventos.append(("pulou", 0))

    def pegar(self, gx: float, gy: float, t: float) -> None:
        self.estado = "arrastado"
        self._sobre = None
        self._alvo_x = self._antecipa = self._helice_alvo = self._salto = self._passagem = None
        self._voo_livre = self._sair_topo = self._cravar = False
        self._grab = (self.x - gx, self.y - gy)
        self._hist.clear()
        self._hist.append((t, self.x, self.y))
        self._inversoes.clear()
        self._ultimo_sinal = 0

    def arrastar(self, gx: float, gy: float, t: float) -> None:
        if self.estado != "arrastado":
            return
        lo, hi = self._limites_x()
        x = max(lo, min(hi, gx + self._grab[0]))
        y = max(self.area[1] + self.lado, min(self._chao_y(), gy + self._grab[1]))
        if self._hist:
            t0, x0, y0 = self._hist[-1]
            if t > t0:
                vx = (x - x0) / (t - t0)
                sinal = (vx > TONTO_VEL * self.k) - (vx < -TONTO_VEL * self.k)
                if sinal and self._ultimo_sinal and sinal != self._ultimo_sinal:
                    self._inversoes.append(t)
                if sinal:
                    self._ultimo_sinal = sinal
                while self._inversoes and t - self._inversoes[0] > TONTO_JANELA_S:
                    self._inversoes.popleft()
                if len(self._inversoes) >= TONTO_INVERSOES and t - self._tonto_em > TONTO_RECARGA_S:
                    self._tonto_em = t
                    self._inversoes.clear()
                    self._eventos.append(("tonto", 0))
        self.x, self.y = x, y
        self._hist.append((t, x, y))

    def saltar(self, vx: float, vy: float) -> None:
        """Impulso sem dono (sair da caixa): cai com a física normal."""
        self._alvo_x = self._antecipa = self._helice_alvo = self._salto = None
        self.vx, self.vy = vx, vy
        self.estado, self._sobre = "ar", None

    def soltar(self, t: float) -> None:
        if self.estado != "arrastado":
            return
        recentes = [h for h in self._hist if t - h[0] <= JOGAR_JANELA_S + 1e-9]
        if len(recentes) >= 2 and recentes[-1][0] > recentes[0][0]:
            (t0, x0, y0), (t1, x1, y1) = recentes[0], recentes[-1]
            vx, vy = (x1 - x0) / (t1 - t0), (y1 - y0) / (t1 - t0)
        else:
            vx = vy = 0.0
        mod = math.hypot(vx, vy)
        teto = JOGAR_MAX * self.k
        if mod > teto:
            vx, vy = vx * teto / mod, vy * teto / mod
        self.vx, self.vy = vx, vy
        self.estado = "ar"

    def sumir(self, alvo: float, lado: str = "baixo", ja: bool = False) -> None:
        self._sumir_alvo = max(0.0, min(1.0, alvo))
        if alvo > 0:
            self._sumir_lado = lado
        if ja:
            self._sumir.x, self._sumir.v = self._sumir_alvo, 0.0

    @property
    def sumido(self) -> bool:
        return self._sumir_alvo >= 1 and self._sumir.x >= 0.98

    @property
    def sumir_valor(self) -> float:
        return max(0.0, self._sumir.x)

    def deslocamento(self) -> tuple[float, float]:
        """Quanto o desenho sai do lugar (sumir pela borda, balanço da hélice)."""
        s = max(0.0, self._sumir.x)
        dx, dy = 0.0, 0.0
        if self._sumir_lado == "baixo":
            dy = s * self.lado * 1.08
        elif self._sumir_lado == "esquerda":
            dx = -s * self.lado * 1.0
        else:
            dx = s * self.lado * 1.0
        if self.estado == "helice":
            dx += HELICE_BALANCO * self.k * math.sin(self._t * 2.2)
        return dx, dy

    def recorte(self) -> tuple[float, float, float, float] | None:
        if self._sumir.x <= 0.002 and self._sumir_alvo == 0:
            return None
        G = 1e6
        ax, ay, aw, ah = self.area
        if self._sumir_lado == "baixo":
            return (-G, -G, G, ay + ah)
        if self._sumir_lado == "esquerda":
            return (ax, -G, G, G)
        return (-G, -G, ax + aw, G)

    # ------------------------------------------------------------ passo
    def passo(self, dt: float) -> list[tuple[str, float]]:
        dt = max(0.0, min(dt, MAX_DT))
        vx0, vy0 = self.vx, self.vy
        restante = dt
        while restante > 1e-9:
            h = min(SUBPASSO, restante)
            restante -= h
            self._sub(h)
            self._conferir_passagem()
        indo = self._sumir_alvo > self._sumir.x
        mola_passo(self._sumir, self._sumir_alvo, dt, 1.6 if indo else 2.4, 1.0 if indo else 0.55)
        if mola_parada(self._sumir, self._sumir_alvo):
            self._sumir.x, self._sumir.v = self._sumir_alvo, 0.0
        if self.estado == "arrastado" and len(self._hist) >= 2:
            (t0, x0, y0), (t1, x1, y1) = self._hist[-2], self._hist[-1]
            if t1 > t0:
                self.vx, self.vy = (x1 - x0) / (t1 - t0), (y1 - y0) / (t1 - t0)
        if dt > 0:
            ax, ay = (self.vx - vx0) / dt, (self.vy - vy0) / dt
            self.acel = (0.6 * self.acel[0] + 0.4 * ax, 0.6 * self.acel[1] + 0.4 * ay)
        ev, self._eventos = self._eventos, []
        return ev

    def _superficies(self):
        lo, hi = self._limites_x()
        yield Superficie(lo, hi, self._chao_y(), "chao")
        if self._janela is not None and (self._ignorar is None or self._janela.dono != self._ignorar):
            yield self._janela

    def _sub(self, h: float) -> None:
        self._t += h
        k = self.k
        if self.estado == "arrastado":
            return
        if self._antecipa is not None:
            self._antecipa -= h
            if self._antecipa <= 0:
                self._antecipa = None
                self._lancar(*self._salto)
            return
        if self.estado == "helice":
            self._passo_helice(h)
            return
        if self.estado in ("chao", "janela"):
            self._passo_andar(h)
            return
        # no ar
        g = GRAVIDADE * k
        y_antes = self.y
        self.vy += g * h
        self.x += self.vx * h
        self.y += self.vy * h
        lo, hi = self._limites_x()
        if self.x < lo or self.x > hi:
            self.x = max(lo, min(hi, self.x))
            self._eventos.append(("parede", abs(self.vx)))
            self.vx = -self.vx * PAREDE_PERDA
        topo = self.area[1] + self.lado
        if self.y < topo:
            self.y = topo
            self.vy = abs(self.vy) * PAREDE_PERDA
        if self.vy > 0:
            for s in self._superficies():
                if y_antes <= s.y + 0.5 and self.y >= s.y and s.x0 <= self.x <= s.x1:
                    self._pousar(s)
                    break
            else:
                if self.y > self._chao_y():          # o chão subiu debaixo dele (pista de skate)
                    lo, hi = self._limites_x()
                    self._pousar(Superficie(lo, hi, self._chao_y(), "chao"))

    def _pousar(self, s: Superficie) -> None:
        k = self.k
        self.y = s.y
        self._ignorar = None
        self._eventos.append(("pousou", self.vy))
        if self._cravar:
            self._cravar = False
            if s.dono == "chao":
                self.vy, self.estado, self._sobre, self._salto = 0.0, "chao", None, None
                return
        if self.vy > QUIQUE_MIN * k:
            self.vy = -self.vy * (1 - QUIQUE_PERDA)
            return
        self.vy = 0.0
        if self._salto is not None:      # pulo com alvo: pousa e fica
            self.vx = 0.0
            self._salto = None
        if s.dono == "chao":
            self.estado, self._sobre = "chao", None
        else:
            self.estado, self._sobre = "janela", s

    def _passo_andar(self, h: float) -> None:
        k = self.k
        if self.estado == "chao":
            self.y = self._chao_y()
        elif self._sobre is not None:
            self.y = self._sobre.y
        if self._alvo_x is None:
            self.vx *= math.exp(-ATRITO * h)
            if abs(self.vx) < 0.5:
                self.vx = 0.0
        else:
            falta = self._alvo_x - self.x
            if self._rapido:
                vmax, freio, acel = VEL_CORRER, FREIO_CORRER, ACEL_CORRER
            else:
                vmax, freio, acel = (VEL_DEVAGAR if self._devagar else VEL_ANDAR), FREIO_ANDAR, ACEL_ANDAR
            desejada = math.copysign(min(vmax * k, math.sqrt(2 * freio * k * abs(falta))), falta)
            dv = desejada - self.vx
            amax = acel * k * h
            self.vx += max(-amax, min(amax, dv))
            if abs(falta) < 0.5 and abs(self.vx) < 3 * k:
                self.x, self.vx, self._alvo_x = self._alvo_x, 0.0, None
                self._eventos.append(("chegou", 0))
        self.x += self.vx * h
        x = self._limita_x(self.x)
        if x != self.x:
            self.x, self.vx = x, 0.0

    def _passo_voo(self, h: float) -> None:
        k = self.k
        if self._helice_alvo is None:                      # paira esperando o próximo destino
            f = math.exp(-5.0 * h)
            self.vx *= f
            self.vy *= f
            self.x += self.vx * h
            self.y += self.vy * h
            return
        ax, ay = self._helice_alvo
        dx, dy = ax - self.x, ay - self.y
        d = math.hypot(dx, dy)
        if d < 1.5 * k:
            self.x, self.y = ax, ay
            self.vx = self.vy = 0.0
            self._helice_alvo = None
            if self._sair_topo:                           # saiu pela borda de cima: fica lá
                self._sair_topo = False
                self._eventos.append(("saiu_topo", 0.0))
                return
            chao = abs(ay - self._chao_y()) < 1
            j = self._janela
            if chao:
                self.estado, self._sobre, self._voo_livre = "chao", None, False
            elif j is not None and abs(j.y - ay) < 1 and j.x0 - 1 <= ax <= j.x1 + 1:
                self.estado, self._sobre, self._voo_livre = "janela", j, False
            else:
                return                                    # paira no ponto
            self._eventos.append(("pousou", 0.0))
            return
        v = min(VOO_VEL * k, d * 3.0)
        amax = VOO_ACEL * k * h
        self.vx += max(-amax, min(amax, dx / d * v - self.vx))
        self.vy += max(-amax, min(amax, dy / d * v - self.vy))
        self.x += self.vx * h
        self.y += self.vy * h

    def _passo_helice(self, h: float) -> None:
        if self._voo_livre:
            self._passo_voo(h)
            return
        if self._freio > 0:                                # segurando o tranco do arremesso
            self._freio -= h
            f = math.exp(-FREIO_AMORTECE * h)
            self.vx *= f
            self.vy *= f
            self.x = self._limita_x(self.x + self.vx * h)
            self.y = max(self.area[1] + self.lado, min(self._chao_y(), self.y + self.vy * h))
            return
        k = self.k
        ax, ay = self._helice_alvo if self._helice_alvo else (self.x, self._chao_y())
        dx = ax - self.x
        self.vx = math.copysign(min(80 * k, abs(dx) * 2), dx)
        self.vy = -HELICE_VEL * k if ay < self.y else HELICE_VEL * k
        self.x += self.vx * h
        self.y += self.vy * h
        if (self.vy < 0 and self.y <= ay) or (self.vy > 0 and self.y >= ay):
            self.y = ay
            self.vx = self.vy = 0.0
            alvo = self._janela if self._janela is not None and abs(self._janela.y - ay) < 1 else None
            self.x = ax
            self._helice_alvo = None
            if alvo is not None:
                self.estado, self._sobre = "janela", alvo
            else:
                self.estado, self._sobre = ("chao" if abs(ay - self._chao_y()) < 1 else "ar"), None
            self._eventos.append(("pousou", 0.0))
