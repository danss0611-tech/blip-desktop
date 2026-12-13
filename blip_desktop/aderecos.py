"""Adereços soltos: a bola que rola e o aviãozinho que planeia.

Python puro. Posições em pixel lógico da tela (x, y = centro do adereço);
velocidades e gravidade escalam com k = lado / 64, como no mundo.
"""
from __future__ import annotations

import math
from dataclasses import dataclass, field
from typing import Callable

from . import rabisco as _grade
from .textos import t

GRAVIDADE = 2600.0
BOLA_R = 2.8                          # raio da bola, em u (u = lado / 26)
SUBPASSO = 1 / 120
MAX_DT = 0.1
# bola
QUIQUE, QUIQUE_PAREDE = 0.55, 0.6     # o que sobra da velocidade ao bater
QUIQUE_MIN = 45.0                     # abaixo disso (× k) para de quicar
ATRITO_CHAO = 1.2                     # 1/s, rolando
PARA_VX = 6.0                         # abaixo disso (× k) a bola para
PETELECO_VX, PETELECO_VY = 380.0, 320.0
# avião
AVIAO_VX = 260.0
AVIAO_DESCE = 40.0                    # px/s × k
AVIAO_SUBIDA, AVIAO_SUBIDA_S = 150.0, 0.4   # o arremesso sobe um pouco antes de planar
AVIAO_ONDA, AVIAO_ONDA_HZ = 30.0, 0.7
AVIAO_CAI_G = 1400.0                  # caindo (derrubado ou bateu na parede): papel, não pedra
AVIAO_LANCA_MIN = 140.0               # solto mais devagar que isso (× k), ele só cai
AVIAO_IMPULSO_MAX, AVIAO_IMPULSO_S = 900.0, 0.35   # arremesso para cima: sobe um pouco mais
AVIAO_REDE_VX = 520.0                 # × k: o aviãozinho do correio, saindo ou entrando pela borda
AVIAO_REDE_SOBE = 25.0                # × k px/s: saindo, ganha altura em vez de descer
# pegar e arrastar
SEGUE_S = 0.04                        # quanto o objeto na mão suaviza a velocidade que vai levar
MAX_JOGADA = 3200.0                   # velocidade máxima de um arremesso (× k)
# livro (corpo rígido: caixa que gira)
LIVRO_G = 2200.0
LIVRO_FECHADO, LIVRO_ABERTO = (8.8, 6.2), (15.2, 6.7)   # largura × altura, em u
LIVRO_QUIQUE, LIVRO_QUIQUE_MIN = 0.32, 70.0              # o que sobra ao bater; abaixo disso (× k) não quica
LIVRO_ATRITO = 0.55
LIVRO_DORME_S = 0.25
LIVRO_PULO = 90.0                     # o pulinho de abrir/fechar (× k)
LIVRO_PAGINA_S = 0.45
BATIDA_FORTE = 900.0                  # × k: livro que bate forte no chão (ele comenta)


def _sinal(v: float) -> float:
    return 1.0 if v >= 0 else -1.0


@dataclass
class Solto:
    """O que a janela de um adereço solto precisa para desenhar."""
    id: int
    nome: str
    x: float
    y: float
    angulo: float
    estado: dict = field(default_factory=dict)


class _Pegavel:
    """Pegar com o mouse: enquanto está na mão o objeto segue o ponto de pega e estima a
    velocidade (suavizada), que é a do arremesso quando solta.

    Cada objeto também responde ao clique (`clicar`), diz como se desenha
    (`estado_desenho`) e junta avisos para o cérebro (`avisos`):
    ("fala", gatilho, chance), ("mancha", x, y, cor) e ("acabou",)."""
    pego = False
    surpreende = True                 # o clique nele dá a cara de surpresa no Blip
    arrastavel = True                 # o dono pode pegar e arrastar (a caixinha do correio não)
    menu = ""                         # botão direito: "" guarda; "destinos" / "escrever" / "abrir"

    @property
    def guarda_algo(self) -> bool:
        """Tem algo que a pessoa fez (texto, desenho, coisas dentro, embrulho): ele nunca recolhe
        sozinho, porque guardar no inventário recria o item vazio."""
        return False

    def clicar(self, gx: float, gy: float) -> None:
        pass

    def estado_desenho(self) -> dict:
        return {}

    def avisar(self, *aviso) -> None:
        self.__dict__.setdefault("_avisos", []).append(tuple(aviso))

    def avisos(self) -> list[tuple]:
        a = self.__dict__.get("_avisos", [])
        self._avisos = []
        return a

    def pegar(self, gx: float, gy: float) -> None:
        self.pego = True
        self._dx, self._dy = self.x - gx, self.y - gy
        self._alvo = (float(gx), float(gy))
        self.vx = self.vy = 0.0

    def arrastar(self, gx: float, gy: float) -> None:
        self._alvo = (float(gx), float(gy))

    def soltar(self) -> None:
        self.pego = False
        teto = MAX_JOGADA * self.k
        v = math.hypot(self.vx, self.vy)
        if v > teto:
            self.vx, self.vy = self.vx * teto / v, self.vy * teto / v

    def _seguir(self, dt: float) -> None:
        nx, ny = self._alvo[0] + self._dx, self._alvo[1] + self._dy
        if dt > 0:
            a = 1 - math.exp(-dt / SEGUE_S)
            self.vx += ((nx - self.x) / dt - self.vx) * a
            self.vy += ((ny - self.y) / dt - self.vy) * a
        self.x, self.y = nx, ny

    @property
    def em_repouso(self) -> bool:
        return not self.pego and self.parada


class Bola(_Pegavel):
    nome = "bola"

    def __init__(self, x: float, y: float, raio: float, k: float = 1.0):
        self.x, self.y, self.raio, self.k = float(x), float(y), float(raio), float(k)
        self.vx = self.vy = 0.0
        self.angulo = 0.0
        self.no_chao = False

    def chutar(self, vx: float, vy: float) -> None:
        self.vx, self.vy = float(vx), float(vy)
        self.no_chao = False

    def peteleco(self, gx: float, gy: float) -> None:
        """Clicaram na bola: ela pula para longe do ponto do clique."""
        lado = _sinal(self.x - gx) if abs(self.x - gx) > 1e-6 else -_sinal(self.vx)
        self.chutar(lado * PETELECO_VX * self.k, -PETELECO_VY * self.k)

    def clicar(self, gx: float, gy: float) -> None:
        self.peteleco(gx, gy)
        self.avisar("fala", "bola_peteleco", 0.5)

    @property
    def parada(self) -> bool:
        return self.no_chao and self.vx == 0.0 and self.vy == 0.0

    def passo(self, dt: float, area) -> None:
        dt = max(0.0, min(float(dt), MAX_DT))
        if self.pego:
            self._seguir(dt)
            self.no_chao = False
            self.angulo += self.vx * dt / max(self.raio, 1.0)
            return
        while dt > 1e-9:
            h = min(dt, SUBPASSO)
            self._passo(h, area)
            dt -= h

    def _passo(self, h: float, area) -> None:
        k, r = self.k, self.raio
        x0, x1 = area[0] + r, area[0] + area[2] - r
        chao = area[1] + area[3] - r
        if self.no_chao:
            self.vx *= math.exp(-ATRITO_CHAO * h)
            if abs(self.vx) < PARA_VX * k:
                self.vx = 0.0
        else:
            self.vy += GRAVIDADE * k * h
        self.x += self.vx * h
        self.y += self.vy * h
        if self.x < x0 or self.x > x1:
            self.x = min(max(self.x, x0), x1)
            self.vx = -self.vx * QUIQUE_PAREDE
        if self.y >= chao:
            self.y = chao
            if self.vy > QUIQUE_MIN * k:
                self.vy = -self.vy * QUIQUE
            else:
                self.vy = 0.0
                self.no_chao = True
        elif self.y < chao - 0.5:
            self.no_chao = False
        self.angulo += self.vx * h / max(r, 1.0)


class Aviao(_Pegavel):
    """Planeia em onda descendo devagar; pousa no chão da área. Se bater na
    parede ou for derrubado (clique), cai."""
    nome = "aviao"

    def __init__(self, x0: float, y0: float, direcao: float, k: float, area):
        self.x0 = self.x = float(x0)
        self.y0 = self.y = float(y0)
        self.dir = _sinal(direcao)
        self.k = float(k)
        self.area = tuple(float(v) for v in area)
        self.vx = self.dir * AVIAO_VX * self.k
        self.vy = 0.0
        self.t = 0.0
        self.caindo = False
        self.pousou = False
        self.angulo = 0.0            # nariz: + para baixo (já no sentido do voo)
        self.impulso = 0.0           # arremesso para cima (px/s), vira uma subida a mais
        # correio: o que sai pela borda (para outro PC) e o que entra (de outro Blip)
        self.saindo = False          # não bate na parede: passa e avisa "saiu"
        self.entrando = False        # nasce fora da tela: só bate na parede depois de entrar
        self.texto = ""              # o papel dobrado dentro dele
        self.de = ""
        self._saiu = False

    @property
    def parada(self) -> bool:
        return self.pousou

    @property
    def guarda_algo(self) -> bool:
        return bool(self.texto)

    def pegar(self, gx: float, gy: float) -> None:
        super().pegar(gx, gy)
        self.pousou = self.caindo = self.entrando = False

    def sair(self) -> None:
        """Vai para outro PC: voa reto, mais rápido, e passa da borda da tela."""
        self.saindo, self.caindo = True, False
        self.arrastavel = False
        self.vx = self.dir * AVIAO_REDE_VX * self.k

    def entrar(self) -> None:
        """Chega de outro PC: nasce fora da tela e entra planando."""
        self.entrando = True
        self.vx = self.dir * AVIAO_REDE_VX * self.k

    def soltar(self) -> None:
        """Solto devagar, cai; arremessado, planeia para o lado do arremesso."""
        super().soltar()
        k = self.k
        if math.hypot(self.vx, self.vy) < AVIAO_LANCA_MIN * k:
            self.caindo = True
            self.vx *= 0.5
            self.vy = max(self.vy, 0.0)
            return
        self.dir = _sinal(self.vx) if abs(self.vx) > 20 * k else self.dir
        self.x0, self.y0, self.t = self.x, self.y, 0.0
        self.vx = self.dir * min(max(abs(self.vx), 0.7 * AVIAO_VX * k), 1.5 * AVIAO_VX * k)
        self.impulso = min(max(-self.vy, 0.0), AVIAO_IMPULSO_MAX * k)
        self.caindo = False
        self.avisar("fala", "aviao_voou", 0.7)

    def clicar(self, gx: float, gy: float) -> None:
        if self.saindo:                       # indo para outro PC: não se derruba
            return
        voava = not self.pousou and not self.caindo
        self.derrubar()
        if voava:
            self.avisar("fala", "aviao_caiu", 0.6)

    def estado_desenho(self) -> dict:
        return {"lado": self.dir, "de": self.de}

    def derrubar(self) -> None:
        if not self.pousou:
            self.caindo = True
            self.vy = max(self.vy, 0.0)
            self.vx *= 0.3

    def _base(self, t: float) -> float:
        k = self.k
        sobe = AVIAO_SUBIDA * k * AVIAO_SUBIDA_S * (1 - math.exp(-t / AVIAO_SUBIDA_S))
        onda = AVIAO_ONDA * k * (1 - math.exp(-t / 0.5)) * math.sin(2 * math.pi * AVIAO_ONDA_HZ * t)
        mais = self.impulso * AVIAO_IMPULSO_S * (1 - math.exp(-t / AVIAO_IMPULSO_S))
        desce = -AVIAO_REDE_SOBE if self.saindo else AVIAO_DESCE
        return self.y0 + desce * k * t - sobe - mais + onda

    def passo(self, dt: float, area=None) -> None:
        if area is not None:
            self.area = tuple(float(v) for v in area)
        dt = max(0.0, min(float(dt), MAX_DT))
        if self.pego:
            self._seguir(dt)
            self.angulo = 0.3 * max(-1.0, min(1.0, self.vy / (800.0 * self.k)))
            return
        if self.pousou:
            return
        a = self.area
        k = self.k
        chao = a[1] + a[3] - 2 * k
        y_antes = self.y
        self.t += dt
        if self.caindo:
            self.vy += AVIAO_CAI_G * k * dt
            self.vx *= math.exp(-2.0 * dt)
            self.x += self.vx * dt
            self.y += self.vy * dt
        else:
            self.x += self.vx * dt
            self.y = self._base(self.t)
            self.vy = (self.y - y_antes) / dt if dt > 0 else 0.0
        lo, hi = a[0] + 4 * k, a[0] + a[2] - 4 * k
        if self.saindo:
            if (self.x < a[0] - 60 * k or self.x > a[0] + a[2] + 60 * k) and not self._saiu:
                self._saiu = True
                self.avisar("saiu")
            self.angulo = math.atan2(self.vy, max(abs(self.vx), 1e-6))
            return
        if self.entrando and lo <= self.x <= hi:
            self.entrando = False
            self.vx = self.dir * AVIAO_VX * k
        if not self.entrando and (self.x < lo or self.x > hi):
            self.x = min(max(self.x, lo), hi)
            self.vx = -self.vx * 0.3
            self.caindo = True
        self.y = max(self.y, a[1])
        if self.y >= chao:
            self.y = chao
            self.vx = self.vy = 0.0
            self.pousou = True
            self.angulo = 0.0
            return
        self.angulo = math.atan2(self.vy, max(abs(self.vx), 1e-6))


class Livro(_Pegavel):
    """Livro como corpo rígido: uma caixa que cai, gira, bate no chão e nas paredes e
    pára deitada ou em pé. Clique abre/fecha (a caixa muda de tamanho)."""
    nome = "livro"
    surpreende = False

    def __init__(self, x: float, y: float, u: float, k: float = 1.0, aberto: bool = False):
        self.x, self.y, self.u, self.k = float(x), float(y), float(u), float(k)
        self.vx = self.vy = 0.0
        self.angulo = 0.0
        self.giro = 0.0                      # rad/s, + no sentido horário da tela
        self.aberto = bool(aberto)
        self._dorme = 0.0
        self._pag = 1.0
        self._medir()

    def _medir(self) -> None:
        w, h = LIVRO_ABERTO if self.aberto else LIVRO_FECHADO
        self.w, self.h = w * self.u, h * self.u
        self._inercia = (self.w ** 2 + self.h ** 2) / 12.0

    @property
    def pagina(self) -> float:
        return self._pag if self.aberto else 0.0

    @property
    def parada(self) -> bool:
        return self._dorme >= LIVRO_DORME_S and self._pag >= 1.0

    def alternar(self) -> None:
        self.aberto = not self.aberto
        self._medir()
        self._pag = 0.0
        self._dorme = 0.0
        self.vy = min(self.vy, -LIVRO_PULO * self.k)

    def clicar(self, gx: float, gy: float) -> None:
        self.alternar()
        self.avisar("fala", "livro_abriu" if self.aberto else "livro_fechou", 0.6)

    def abrir_quieto(self, sim: bool) -> None:
        """Abre ou fecha sem pulinho e sem aviso (ele lendo numa cena): só a caixa muda.
        Numa cena nunca usar `clicar` nem `alternar`: ele comentaria um clique que ninguém deu."""
        if self.aberto == bool(sim):
            return
        self.aberto = bool(sim)
        self._medir()
        self._pag = 1.0
        self._dorme = 0.0

    def estado_desenho(self) -> dict:
        return {"aberto": self.aberto, "pagina": self.pagina, "inclina": self.angulo, "solto": True}

    def pegar(self, gx: float, gy: float) -> None:
        super().pegar(gx, gy)
        self.giro = 0.0
        self._dorme = 0.0

    def soltar(self) -> None:
        super().soltar()
        self.giro = max(-9.0, min(9.0, self.vx / (220.0 * self.k)))
        self._dorme = 0.0

    def cantos(self) -> list[tuple[float, float]]:
        c, s = math.cos(self.angulo), math.sin(self.angulo)
        hw, hh = self.w / 2, self.h / 2
        return [(cx * c - cy * s, cx * s + cy * c)
                for cx, cy in ((-hw, -hh), (hw, -hh), (hw, hh), (-hw, hh))]

    def passo(self, dt: float, area) -> None:
        dt = max(0.0, min(float(dt), MAX_DT))
        if self._pag < 1.0:
            self._pag = min(1.0, self._pag + dt / LIVRO_PAGINA_S)
        if self.pego:
            self._seguir(dt)
            alvo = max(-0.45, min(0.45, self.vx / (1200.0 * self.k)))
            self.angulo += (alvo - self.angulo) * (1 - math.exp(-dt / 0.08))
            return
        if self.parada:
            return
        antes = math.hypot(self.vx, self.vy)
        while dt > 1e-9:
            h = min(dt, SUBPASSO)
            self._passo(h, area)
            dt -= h
        if antes > BATIDA_FORTE * self.k and math.hypot(self.vx, self.vy) < 0.4 * antes:
            self.avisar("fala", "livro_bateu", 0.5)

    def _passo(self, h: float, area) -> None:
        k = self.k
        self.vy += LIVRO_G * k * h
        self.x += self.vx * h
        self.y += self.vy * h
        self.angulo += self.giro * h
        self.vx *= math.exp(-0.1 * h)
        self.giro *= math.exp(-0.3 * h)
        x0, x1 = area[0], area[0] + area[2]
        chao = area[1] + area[3]
        tocou = self._colidir(x0, x1, chao)
        v = math.hypot(self.vx, self.vy)
        assenta = tocou and self._deitado() and v < 60.0 * k and abs(self.giro) < 4.0
        if assenta:                          # quase deitado: o balanço entre os cantos morre logo
            self.giro *= math.exp(-30.0 * h)
            self.vx *= math.exp(-6.0 * h)
        if assenta and v < 25.0 * k and abs(self.giro) < 1.2:
            self._dorme += h
            if self._dorme >= LIVRO_DORME_S:
                self.vx = self.vy = self.giro = 0.0
                meio = math.pi / 2
                self.angulo = (round(self.angulo / meio) * meio) % (2 * math.pi)
        else:
            self._dorme = 0.0

    def _deitado(self) -> bool:
        meio = math.pi / 2
        return abs(self.angulo - round(self.angulo / meio) * meio) < 0.07

    def _colidir(self, x0: float, x1: float, chao: float) -> bool:
        """Tira a caixa de dentro do chão e das paredes e resolve as batidas dos cantos que
        encostam, todas juntas (impulsos acumulados), para pousar de chapa sem rodopiar."""
        paredes = (((0.0, -1.0), lambda px, py: py - chao), ((1.0, 0.0), lambda px, py: x0 - px),
                   ((-1.0, 0.0), lambda px, py: px - x1))
        contatos = []
        for (nx, ny), prof in paredes:
            cs = self.cantos()
            ds = [prof(self.x + rx, self.y + ry) for rx, ry in cs]
            pior = max(ds)
            if pior <= 1e-3:
                continue
            self.x += nx * pior
            self.y += ny * pior
            for (rx, ry), d in zip(cs, ds):
                if d - pior > -0.6:
                    contatos.append([rx, ry, nx, ny])
        if not contatos:
            return False
        k, inercia = self.k, self._inercia
        pre = []
        for rx, ry, nx, ny in contatos:
            vn = (self.vx - self.giro * ry) * nx + (self.vy + self.giro * rx) * ny
            quique = LIVRO_QUIQUE if -vn > LIVRO_QUIQUE_MIN * k else 0.0
            pre.append([max(0.0, -quique * vn), 0.0, 0.0])         # velocidade pedida, jn, jt
        for _ in range(8):
            for (rx, ry, nx, ny), q in zip(contatos, pre):
                vn = (self.vx - self.giro * ry) * nx + (self.vy + self.giro * rx) * ny
                rn = rx * ny - ry * nx
                dj = (q[0] - vn) / (1.0 + rn * rn / inercia)
                novo = max(0.0, q[1] + dj)
                dj, q[1] = novo - q[1], novo
                self.vx += dj * nx
                self.vy += dj * ny
                self.giro += rn * dj / inercia
                tx, ty = -ny, nx
                vt = (self.vx - self.giro * ry) * tx + (self.vy + self.giro * rx) * ty
                rt = rx * ty - ry * tx
                dt_ = -vt / (1.0 + rt * rt / inercia)
                lim = LIVRO_ATRITO * q[1]
                novo = max(-lim, min(lim, q[2] + dt_))
                dt_, q[2] = novo - q[2], novo
                self.vx += dt_ * tx
                self.vy += dt_ * ty
                self.giro += rt * dt_ / inercia
        return True


# balão de festa (u = lado / 26; o resto × k)
BALAO_R = 3.4                         # raio do corpo, em u
BALAO_EMPUXO = 330.0                  # px/s² para cima
BALAO_ARRASTO = 2.0                   # 1/s: leve, o ar segura
BALAO_QUIQUE = 0.3
BALAO_ASSENTA_S = 4.0                 # quieto no teto por isso: para de balançar
BALAO_MURCHA_S = 30.0                 # no teto por isso: murcha e desce
BALAO_MURCHO_G = 120.0                # murcho, desce devagar
BALAO_MURCHAR_S = 2.0                 # o tanto que leva para murchar
BALAO_ESTOURO_S = 0.5
BALAO_QUIETO = 15.0                   # abaixo disso (× k) conta como parado


class BalaoFesta(_Pegavel):
    """Sobe até o teto da área, quica mole e assenta. Depois de um tempo no teto murcha e desce
    devagar até o chão. Clique estoura (confete) e avisa que acabou: volta ao inventário."""
    nome = "balao"

    def __init__(self, x: float, y: float, u: float, k: float = 1.0, area=None):
        self.x, self.y, self.u, self.k = float(x), float(y), float(u), float(k)
        self.vx = self.vy = 0.0
        self.angulo = 0.0
        self.murcho = False
        self.estourando = False
        self._murcha = 0.0                   # 0..1, o quanto já murchou
        self._estouro = 0.0
        self._acabou = False
        self._quieto = 0.0
        self._no_teto = 0.0
        self._no_chao = False
        self._t = 0.0
        self._fio = 0.0

    @property
    def raio(self) -> float:
        return BALAO_R * self.u * (1.0 - 0.25 * self._murcha)

    @property
    def parada(self) -> bool:
        if self.estourando:
            return self._acabou
        if self.murcho:
            return self._no_chao and self._quieto >= 0.3 and self._murcha >= 1.0
        return self._quieto >= BALAO_ASSENTA_S

    def pegar(self, gx: float, gy: float) -> None:
        super().pegar(gx, gy)
        self._quieto = self._no_teto = 0.0
        self._no_chao = False

    def clicar(self, gx: float, gy: float) -> None:
        if self.estourando:
            return
        self.estourando = True
        self.pego = False
        self.avisar("fala", "balao_estourou", 1.0)

    def estado_desenho(self) -> dict:
        balanco = 0.0 if self.parada else 0.12 * math.sin(self._t * 1.7) * (1.0 - self._murcha)
        e = {"murcho": self._murcha, "fio": self._fio, "inclina": balanco, "t": self._t,
             "no_chao": self._no_chao}
        if self.estourando:
            e["estouro"] = min(1.0, self._estouro / BALAO_ESTOURO_S)
        return e

    def passo(self, dt: float, area) -> None:
        dt = max(0.0, min(float(dt), MAX_DT))
        self._t += dt
        if self.estourando:
            self._estouro += dt
            if self._estouro >= BALAO_ESTOURO_S and not self._acabou:
                self._acabou = True
                self.avisar("acabou")
            return
        if self.murcho and self._murcha < 1.0:
            self._murcha = min(1.0, self._murcha + dt / BALAO_MURCHAR_S)
        if self.pego:
            self._seguir(dt)
        else:
            while dt > 1e-9:
                h = min(dt, SUBPASSO)
                self._passo(h, area)
                dt -= h
        alvo = max(-1.0, min(1.0, -self.vx / (500.0 * self.k)))
        self._fio += (alvo - self._fio) * (1 - math.exp(-max(dt, 1 / 60) / 0.25))

    def _passo(self, h: float, area) -> None:
        k, r = self.k, self.raio
        g = BALAO_MURCHO_G * k if self.murcho else -BALAO_EMPUXO * k
        self.vy += g * h
        amortece = math.exp(-BALAO_ARRASTO * h)
        self.vx *= amortece
        self.vy *= amortece
        self.x += self.vx * h
        self.y += self.vy * h
        x0, x1 = area[0] + r, area[0] + area[2] - r
        teto, chao = area[1] + r, area[1] + area[3] - (1.2 * r + 0.9 * self.u)   # o nó e o barbante no chão
        if self.x < x0 or self.x > x1:
            self.x = min(max(self.x, x0), x1)
            self.vx = -self.vx * BALAO_QUIQUE
        no_teto = no_chao = False
        if self.y <= teto:
            self.y = teto
            self.vy = -self.vy * BALAO_QUIQUE if self.vy < -BALAO_QUIETO * k else 0.0
            no_teto = True
        elif self.y >= chao:
            self.y = chao
            self.vy = 0.0
            self.vx *= math.exp(-4.0 * h)
            no_chao = True
        self._no_chao = no_chao
        if no_teto and not self.murcho:
            self._no_teto += h
            if self._no_teto >= BALAO_MURCHA_S:
                self.murcho = True
                self._quieto = 0.0
        if (no_teto or no_chao) and abs(self.vx) < BALAO_QUIETO * k and abs(self.vy) < BALAO_QUIETO * k:
            if no_chao and abs(self.vx) < 2.0 * k:
                self.vx = 0.0
            self._quieto += h
        else:
            self._quieto = 0.0


# skate (u = lado / 26; o resto × k)
SKATE_MEIO = 8.25                     # meio comprimento, em u (1,5× o primeiro)
SKATE_ALTO = 1.6                      # da tábua ao chão (rodas), em u: o centro fica nessa altura
SKATE_ATRITO = 0.25                   # 1/s, rolando: pouco
SKATE_PARA = 4.0                      # abaixo disso (× k) para
SKATE_FREIO = 45.0                    # px/s² × k: resistência das rodinhas (para não rolar para sempre)
SKATE_QUIQUE, SKATE_QUIQUE_MIN = 0.2, 260.0
SKATE_PAREDE = 0.5                    # o que sobra do vx ao bater na parede
SKATE_PULO = 520.0                    # kickflip
SKATE_FLIP_S = 0.45
SKATE_GIRO_S = 0.4                    # bateu na parede: a tábua dá uma volta


class Skate(_Pegavel):
    """Tábua com rodinhas: rola longe no chão, bate na parede e volta dando uma volta.
    Clique no chão: kickflip (pulinho com a tábua girando no eixo comprido)."""
    nome = "skate"

    def __init__(self, x: float, y: float, u: float, k: float = 1.0):
        self.x, self.y, self.u, self.k = float(x), float(y), float(u), float(k)
        self.vx = self.vy = 0.0
        self.angulo = 0.0
        self.no_chao = False
        self.rodas = 0.0
        self._flip: float | None = None      # 0..1 durante o kickflip
        self._giro: float | None = None      # 0..1 durante a volta da parede

    @property
    def parada(self) -> bool:
        return (self.no_chao and self.vx == 0.0 and self.vy == 0.0 and self._flip is None
                and self._giro is None)

    def pegar(self, gx: float, gy: float) -> None:
        super().pegar(gx, gy)
        self.no_chao = False
        self._flip = None

    def clicar(self, gx: float, gy: float) -> None:
        if not self.no_chao or self._flip is not None:
            return
        self.vy = -SKATE_PULO * self.k
        self.no_chao = False
        self._flip = 0.0
        self.avisar("fala", "skate_kickflip", 0.5)

    def estado_desenho(self) -> dict:
        e = {"rodas": self.rodas, "inclina": self.angulo}
        if self._flip is not None:
            e["flip"] = self._flip
        if self._giro is not None:
            e["giro"] = self._giro
        return e

    def passo(self, dt: float, area) -> None:
        dt = max(0.0, min(float(dt), MAX_DT))
        if self._flip is not None:
            self._flip += dt / SKATE_FLIP_S
            if self._flip >= 1.0 and self.no_chao:
                self._flip = None
            else:
                self._flip = min(self._flip, 0.999)
        if self._giro is not None:
            self._giro += dt / SKATE_GIRO_S
            if self._giro >= 1.0:
                self._giro = None
        if self.pego:
            self._seguir(dt)
            alvo = max(-0.4, min(0.4, self.vx / (1500.0 * self.k)))
            self.angulo += (alvo - self.angulo) * (1 - math.exp(-dt / 0.08))
            return
        if self.parada:
            return
        while dt > 1e-9:
            h = min(dt, SUBPASSO)
            self._passo(h, area)
            dt -= h

    def _passo(self, h: float, area) -> None:
        k, u = self.k, self.u
        x0, x1 = area[0] + SKATE_MEIO * u, area[0] + area[2] - SKATE_MEIO * u
        teto, chao = area[1] + SKATE_ALTO * u, area[1] + area[3] - SKATE_ALTO * u
        if self.no_chao:
            self.vx *= math.exp(-SKATE_ATRITO * h)
            self.vx -= _sinal(self.vx) * min(abs(self.vx), SKATE_FREIO * k * h)
            if abs(self.vx) < SKATE_PARA * k:
                self.vx = 0.0
        else:
            self.vy += GRAVIDADE * k * h
        self.x += self.vx * h
        self.y += self.vy * h
        if self.x < x0 or self.x > x1:
            self.x = min(max(self.x, x0), x1)
            if abs(self.vx) > 60 * k:
                self._giro = 0.0
            self.vx = -self.vx * SKATE_PAREDE
        if self.y < teto:
            self.y, self.vy = teto, max(self.vy, 0.0)
        if self.y >= chao:
            self.y = chao
            if self.vy > SKATE_QUIQUE_MIN * k:
                self.vy = -self.vy * SKATE_QUIQUE
            else:
                self.vy = 0.0
                self.no_chao = True
        alvo = 0.0 if self.no_chao else max(-0.5, min(0.5, self.vy / (2400.0 * k))) * _sinal(self.vx)
        self.angulo += (alvo - self.angulo) * (1 - math.exp(-h / 0.06))
        if self.no_chao and abs(self.angulo) < 1e-3:
            self.angulo = 0.0
        self.rodas += self.vx * h / (0.9 * u)


# pipa (u = lado / 26; o resto × k)
PIPA_ALTO, PIPA_LARGO = 3.5, 2.6      # meia altura e meia largura do losango, em u
PIPA_LINHA = 3.25                     # comprimento da linha, em lados (26 u)
PIPA_G, PIPA_ARRASTO = 700.0, 1.6     # sem linha cai: px/s² e 1/s (chega a ~440 px/s)
PIPA_BALANCO, PIPA_BALANCO_HZ = 30.0, 0.22   # px × k: o vento empurra de lado
PIPA_ATRASO_S = 0.25                  # a mola que leva a pipa até o lugar dela na linha
PIPA_SOBE = 300.0                     # px/s × k: quem segura andando assim faz ela subir tudo
PIPA_PULINHO = 200.0                  # clique na pipa caída
PIPA_PUXAO = 260.0                    # px/s × k: o tranco quando quem segura puxa a linha
PIPA_DEITA_S = 0.2                    # tombando de lado ao pousar
CAUDA_N, CAUDA_SEG = 6, 1.6           # pontos da cauda e distância entre eles (u)
CAUDA_QUIETA = 0.02                   # u por passo: abaixo disso a cauda está parada
CAUDA_PESO = 260.0                    # px/s × k: a cauda pende (mais que a pipa desce)


class Pipa(_Pegavel):
    """Sem ninguém segurando a linha, cai e fica deitada de lado no chão, como o avião que
    pousou. Com a linha na mão de alguém (o cursor ou o Blip), voa acima e atrás de quem segura,
    balançando com o vento; parado, ela baixa um pouco. A linha nunca estica além do comprimento.
    Clique na pipa caída: pulinho."""
    nome = "pipa"

    def __init__(self, x: float, y: float, u: float, k: float = 1.0):
        self.x, self.y, self.u, self.k = float(x), float(y), float(u), float(k)
        self.vx = self.vy = 0.0
        self.angulo = 0.0
        self.no_chao = False
        self.segura: tuple[float, float] | None = None
        self.comprimento = PIPA_LINHA * 26.0 * u
        self._sentido = 1.0
        self._mao_v = 0.0                     # velocidade (suavizada, px/s) de quem segura
        self._mao_ant: tuple[float, float] | None = None   # onde a mão estava no passo anterior
        self._t = 0.0
        self._quieta = 0.0
        self._lado_cauda = -1.0
        self._pedaco: float | None = None     # linha cortada: o comprimento que ficou pendurado
        self._ponta = (self.x, self.y)
        self._cauda = [(self.x, self.y + (PIPA_ALTO + CAUDA_SEG * (i + 1)) * u) for i in range(CAUDA_N)]

    # ---------------------------------------------------------- estado
    @property
    def velocidade_mao(self) -> float:
        """Quanto quem segura a linha anda (px/s, suavizado)."""
        return self._mao_v

    @property
    def deitada(self) -> bool:
        return self.no_chao and self.segura is None

    @property
    def parada(self) -> bool:
        return self.deitada and self.vx == 0.0 and self.vy == 0.0 and self._quieta >= 0.5

    def estado_desenho(self) -> dict:
        u = self.u
        return {"inclina": self.angulo, "t": self._t, "deitada": self.deitada,
                "cauda": tuple(((cx - self.x) / u, (cy - self.y) / u) for cx, cy in self._cauda)}

    # ---------------------------------------------------------- linha
    def segurar_linha(self, px: float, py: float) -> None:
        """Quem segura a linha diz, a cada quadro, onde está a mão."""
        if self.segura is not None:
            dx = px - self.segura[0]
            if abs(dx) > 0.3:
                self._sentido = _sinal(dx)
        else:
            self._mao_v, self._mao_ant = 0.0, None
        self.segura = (float(px), float(py))
        if self.no_chao:
            self.no_chao = False
            self.vy = -PIPA_PULINHO * self.k          # desgruda do chão
        self._quieta = 0.0

    def soltar_linha(self) -> None:
        self.segura = None

    def cortar(self, ponta: tuple[float, float]) -> None:
        """Cortaram a linha em `ponta`: a pipa cai arrastando o pedaço que ficou preso nela."""
        self.segura = None
        self._ponta = (float(ponta[0]), float(ponta[1]))
        self._pedaco = max(1.0, math.hypot(self._ponta[0] - self.x, self._ponta[1] - self.y))

    @property
    def ponta_solta(self) -> tuple[float, float] | None:
        return self._ponta if self._pedaco is not None else None

    def puxar(self) -> None:
        """Puxão na linha: a pipa dá um tranco para cima."""
        if self.segura is not None:
            self.vy -= PIPA_PUXAO * self.k

    def pegar(self, gx: float, gy: float) -> None:
        self.pego = True
        self.segura = None
        self._pedaco = None
        self.comprimento = PIPA_LINHA * 26.0 * self.u
        self.segurar_linha(gx, gy)

    def arrastar(self, gx: float, gy: float) -> None:
        self.segurar_linha(gx, gy)

    def soltar(self) -> None:
        self.pego = False
        self.soltar_linha()
        self.avisar("fala", "pipa_caiu", 0.3)

    def clicar(self, gx: float, gy: float) -> None:
        if self.deitada:
            self.vy = -PIPA_PULINHO * self.k
            self.no_chao = False
            self._quieta = 0.0

    # ---------------------------------------------------------- física
    def _medir_mao(self, dt: float) -> None:
        """Velocidade de quem segura, por segundo e medida a cada passo (cai quando a mão para)."""
        if self.segura is None:
            self._mao_v, self._mao_ant = 0.0, None
            return
        if self._mao_ant is not None and dt > 0:
            v = (self.segura[0] - self._mao_ant[0]) / dt
            self._mao_v += (v - self._mao_v) * (1 - math.exp(-dt / 0.15))
        self._mao_ant = self.segura

    def passo(self, dt: float, area) -> None:
        dt = max(0.0, min(float(dt), MAX_DT))
        self._t += dt
        self._medir_mao(dt)
        if not self.parada:
            n = max(1, math.ceil(dt / SUBPASSO))
            for _ in range(n):
                self._passo(dt / n, area)
            self._mover_cauda(dt, area)
        if self._pedaco is not None:
            self._mover_ponta(dt, area)
        if self.deitada:
            alvo = -self._lado_cauda * math.pi / 2          # tomba com a ponta para o lado da cauda
            a = 1 - math.exp(-max(dt, 1e-6) / (PIPA_DEITA_S / 3))
        elif self.segura is not None:
            dx, dy = self.segura[0] - self.x, self.segura[1] - self.y
            alvo = max(-0.6, min(0.6, math.atan2(dx, dy) * 0.5))   # puxada pela linha
            a = 1 - math.exp(-max(dt, 1e-6) / 0.2)
        else:
            alvo = max(-0.5, min(0.5, self.vx / (500.0 * self.k)))
            a = 1 - math.exp(-max(dt, 1e-6) / 0.2)
        self.angulo += (alvo - self.angulo) * a

    def _passo(self, h: float, area) -> None:
        k, u = self.k, self.u
        x0, x1 = area[0] + PIPA_LARGO * u, area[0] + area[2] - PIPA_LARGO * u
        teto = area[1] + PIPA_ALTO * u
        chao_em_pe, chao_deitada = area[1] + area[3] - PIPA_ALTO * u, area[1] + area[3] - PIPA_LARGO * u
        if self.segura is not None:
            px, py = self.segura
            L = self.comprimento
            sobe = min(1.0, abs(self._mao_v) / (PIPA_SOBE * k))
            ax = px - self._sentido * 0.35 * L + PIPA_BALANCO * k * math.sin(2 * math.pi * PIPA_BALANCO_HZ * self._t)
            ay = py - L * (0.7 + 0.25 * sobe)
            w = 2.0 / PIPA_ATRASO_S
            self.vx += (w * w * (ax - self.x) - 2 * w * self.vx) * h
            self.vy += (w * w * (ay - self.y) - 2 * w * self.vy) * h
            self.x += self.vx * h
            self.y += self.vy * h
            dx, dy = self.x - px, self.y - py
            d = math.hypot(dx, dy)
            if d > L:                                    # a linha é corda: não estica
                nx, ny = dx / d, dy / d
                self.x, self.y = px + nx * L, py + ny * L
                vr = self.vx * nx + self.vy * ny
                if vr > 0:
                    self.vx -= vr * nx
                    self.vy -= vr * ny
            if abs(self.vx) > 20.0 * k:
                self._lado_cauda = -_sinal(self.vx)
        elif self.no_chao:
            self.vx *= math.exp(-6.0 * h)
            if abs(self.vx) < 3.0 * k:
                self.vx = 0.0
            self.x += self.vx * h
            self.y += (chao_deitada - self.y) * (1 - math.exp(-h / (PIPA_DEITA_S / 3)))
            if abs(self.y - chao_deitada) < 0.05:
                self.y = chao_deitada
        else:
            self.vy += (PIPA_G * k - PIPA_ARRASTO * self.vy) * h
            self.vx += (-PIPA_ARRASTO * self.vx
                        + PIPA_BALANCO * k * math.cos(2 * math.pi * PIPA_BALANCO_HZ * self._t)) * h
            self.x += self.vx * h
            self.y += self.vy * h
        if self.x < x0 or self.x > x1:
            self.x = min(max(self.x, x0), x1)
            self.vx = -self.vx * 0.3
        if self.y < teto:
            self.y, self.vy = teto, max(self.vy, 0.0)
        chao = chao_deitada if self.no_chao else chao_em_pe
        if self.y >= chao and (self.no_chao or self.vy >= 0):     # subindo do chão (pulinho) passa
            self.y, self.vy = chao, 0.0
            if self.segura is None and not self.no_chao:
                self.no_chao = True
                if abs(self.vx) > 20.0 * k:
                    self._lado_cauda = -_sinal(self.vx)

    def _mover_ponta(self, dt: float, area) -> None:
        """O pedaço de linha cortado pende da pipa (com peso, sem esticar); some ao pousar."""
        if self.no_chao:
            self._pedaco = None
            return
        qx, qy = self._ponta[0], min(self._ponta[1] + CAUDA_PESO * self.k * dt, area[1] + area[3])
        dx, dy = qx - self.x, qy - self.y
        d = math.hypot(dx, dy)
        if d > self._pedaco:
            qx, qy = self.x + dx / d * self._pedaco, self.y + dy / d * self._pedaco
        self._ponta = (qx, qy)

    def _mover_cauda(self, dt: float, area) -> None:
        """Segue-o-líder com um pouco de peso: cada ponto cai e é puxado a CAUDA_SEG do anterior."""
        u = self.u
        seg, cai = CAUDA_SEG * u, CAUDA_PESO * self.k * dt
        chao = area[1] + area[3]
        if abs(self.vx) > 20.0 * self.k:
            self._lado_cauda = -_sinal(self.vx)     # a cauda fica para trás
        c, s = math.cos(self.angulo), math.sin(self.angulo)
        px, py = self.x - s * PIPA_ALTO * u, self.y + c * PIPA_ALTO * u
        anda = 0.0
        novos = []
        for qx, qy in self._cauda:
            qy += cai
            dx, dy = qx - px, qy - py
            d = math.hypot(dx, dy) or 1e-6
            nx, ny = px + dx / d * seg, py + dy / d * seg
            if ny >= chao:
                # no chão o pedaço deita para o lado em vez de afundar: guarda o comprimento
                if abs(qx - px) > 0.05 * u and not self.deitada:
                    self._lado_cauda = _sinal(qx - px)
                ny = chao
                nx = px + self._lado_cauda * math.sqrt(max(seg * seg - (chao - py) ** 2, 0.0))
            anda = max(anda, math.hypot(nx - qx, ny - (qy - cai)) / u)
            novos.append((nx, ny))
            px, py = nx, ny
        self._cauda = novos
        self._quieta = self._quieta + dt if anda < CAUDA_QUIETA and self.no_chao else 0.0


# bomba de tinta (u = lado / 26; o resto × k)
TINTA_R = 2.6                         # raio, em u
TINTA_ESTOURA = 250.0                 # batida mais forte que isso (× k) estoura
TINTA_ATRITO = 2.5                    # 1/s, rolando no chão


class BombaTinta(_Pegavel):
    """Bolota de tinta: cai como a bola, mas não quica. Bateu forte no chão ou na parede (ou
    clicaram): estoura, pede uma mancha ali e acaba (volta ao inventário)."""
    nome = "tinta"

    def __init__(self, x: float, y: float, u: float, k: float = 1.0, cor: int = 0):
        self.x, self.y, self.u, self.k = float(x), float(y), float(u), float(k)
        self.cor = int(cor)
        self.vx = self.vy = 0.0
        self.angulo = 0.0
        self.no_chao = False
        self.estourou = False
        self._voo: tuple[float, float, float, float, float, float] | None = None

    @property
    def raio(self) -> float:
        return TINTA_R * self.u

    def lancar_ate(self, tx: float, ty: float, dur: float = 1.2, arco: float = 0.0) -> None:
        """Voa num arco até (tx, ty) e estoura lá (a bomba que veio de outro Blip)."""
        self._voo = (self.x, self.y, float(tx), float(ty), max(0.2, float(dur)), float(arco))
        self._voo_t = 0.0
        self.no_chao = False

    @property
    def voando(self) -> bool:
        return self._voo is not None

    @property
    def parada(self) -> bool:
        return self.estourou or (self._voo is None and self.no_chao and self.vx == 0.0 and self.vy == 0.0)

    def estourar(self, x: float | None = None, y: float | None = None) -> None:
        if self.estourou:
            return
        self.estourou = True
        self.pego = False
        self.vx = self.vy = 0.0
        self.avisar("mancha", self.x if x is None else x, self.y if y is None else y, self.cor)
        self.avisar("fala", "tinta_estourou", 0.7)
        self.avisar("acabou")

    def clicar(self, gx: float, gy: float) -> None:
        self.estourar()

    def estado_desenho(self) -> dict:
        return {"estourou": self.estourou, "cor": self.cor, "inclina": self.angulo}

    def passo(self, dt: float, area) -> None:
        dt = max(0.0, min(float(dt), MAX_DT))
        if self.estourou:
            return
        if self.pego:
            self._voo = None
            self._seguir(dt)
            self.no_chao = False
            return
        if self._voo is not None:
            x0, y0, tx, ty, dur, arco = self._voo
            self._voo_t += dt
            f = min(1.0, self._voo_t / dur)
            nx = x0 + (tx - x0) * f
            ny = y0 + (ty - y0) * f - arco * 4 * f * (1 - f)
            if dt > 0:
                self.vx, self.vy = (nx - self.x) / dt, (ny - self.y) / dt
            self.x, self.y = nx, ny
            self.angulo += 9.0 * dt
            if f >= 1.0:
                self._voo = None
                self.estourar(tx, ty)
            return
        if self.parada:
            return
        while dt > 1e-9 and not self.estourou:
            h = min(dt, SUBPASSO)
            self._passo(h, area)
            dt -= h

    def _passo(self, h: float, area) -> None:
        k, r = self.k, self.raio
        x0, x1 = area[0] + r, area[0] + area[2] - r
        teto, chao = area[1] + r, area[1] + area[3] - r
        if self.no_chao:
            self.vx *= math.exp(-TINTA_ATRITO * h)
            if abs(self.vx) < PARA_VX * k:
                self.vx = 0.0
        else:
            self.vy += GRAVIDADE * k * h
        self.x += self.vx * h
        self.y += self.vy * h
        self.angulo += self.vx * h / max(r, 1.0) * 0.3
        if self.x < x0 or self.x > x1:
            parede = area[0] if self.x < x0 else area[0] + area[2]
            self.x = min(max(self.x, x0), x1)
            if abs(self.vx) > TINTA_ESTOURA * k:
                self.estourar(parede, self.y)
                return
            self.vx = -self.vx * 0.3
        if self.y < teto:
            self.y = teto
            if -self.vy > TINTA_ESTOURA * k:
                self.estourar(self.x, area[1])
                return
            self.vy = 0.0
        if self.y >= chao:
            self.y = chao
            if self.vy > TINTA_ESTOURA * k:
                self.estourar(self.x, area[1] + area[3])
                return
            self.vy = 0.0
            self.no_chao = True


# pista de skate (u = lado / 26; o resto × k). y é a linha do chão debaixo dela.
PISTA_MEIO, PISTA_TOPO, PISTA_ALTO = 31.0, 10.0, 11.0  # meio comprimento, meio topo plano, altura (u)
PISTA_CAIXA = (11.0, 15.0)            # meia largura e altura da caixa, em u
PISTA_QUIQUE, PISTA_QUIQUE_MIN = 0.3, 260.0
PISTA_ATRITO = 5.0                    # 1/s: arrastada no chão, para logo
PISTA_ABRE_S = 0.7                    # a caixa se abrindo e a pista crescendo
PISTA_ABRE_SOZINHA_S = 15.0           # caixa fechada no chão: abre sozinha depois disso
PISTA_VIDA_S = 20.0                   # aberta e sem ninguém andando nela: some depois disso
PISTA_PULINHO = 260.0                 # clique na pista aberta: dá um pulinho


class Pista(_Pegavel):
    """Pista de skate (um funbox: rampa, topo plano, rampa). Chega fechada numa caixa que cai
    do céu, quica e assenta; abrir (o Blip ou um clique) solta a pista. Aberta, dura
    PISTA_VIDA_S sem uso e some ("acabou"). Dá para arrastar e jogar, mas não é do inventário."""
    nome = "pista"
    surpreende = False

    def __init__(self, x: float, y: float, u: float, k: float = 1.0):
        self.x, self.y, self.u, self.k = float(x), float(y), float(u), float(k)
        self.vx = self.vy = 0.0
        self.angulo = 0.0
        self.no_chao = False
        self.aberta = False
        self.abre = 0.0                       # 0..1: a caixa abrindo e a pista crescendo
        self.ocupada = False                  # o Blip está andando nela (a vida não corre)
        self._fechada_s = 0.0
        self._vida = 0.0
        self._acabou = False
        self._balanco = 0.0                   # quique ao pousar (desenho)

    @property
    def parada(self) -> bool:
        return (self.no_chao and self.vx == 0.0 and self.vy == 0.0
                and (not self.aberta or self.abre >= 1.0))

    @property
    def pronta(self) -> bool:
        """Aberta, no chão e quieta: dá para andar nela."""
        return self.aberta and self.abre >= 1.0 and self.no_chao and not self.pego

    def abrir(self) -> bool:
        if self.aberta or not self.no_chao or self.pego:
            return False
        self.aberta = True
        self.abre = 0.0
        return True

    def altura_em(self, gx: float) -> float:
        """Altura (px) da superfície da pista em gx; 0 fora dela ou se não está pronta."""
        if not self.pronta:
            return 0.0
        d = abs(gx - self.x) / self.u
        if d >= PISTA_MEIO:
            return 0.0
        if d <= PISTA_TOPO:
            return PISTA_ALTO * self.u
        return PISTA_ALTO * self.u * (PISTA_MEIO - d) / (PISTA_MEIO - PISTA_TOPO)

    def inclinacao_em(self, gx: float) -> float:
        """Giro (rad, no sentido do Qt: + horário) de uma tábua apoiada na rampa em gx."""
        if not self.pronta:
            return 0.0
        d = (gx - self.x) / self.u
        if PISTA_TOPO < abs(d) < PISTA_MEIO:
            return _sinal(d) * math.atan2(PISTA_ALTO, PISTA_MEIO - PISTA_TOPO)
        return 0.0

    def clicar(self, gx: float, gy: float) -> None:
        if not self.aberta:
            self.abrir()
        elif self.no_chao:
            self.vy = -PISTA_PULINHO * self.k
            self.no_chao = False

    def estado_desenho(self) -> dict:
        return {"aberta": self.aberta, "abre": self.abre, "balanco": self._balanco}

    def passo(self, dt: float, area) -> None:
        dt = max(0.0, min(float(dt), MAX_DT))
        if self.aberta and self.abre < 1.0:
            self.abre = min(1.0, self.abre + dt / PISTA_ABRE_S)
        self._balanco *= math.exp(-6.0 * dt)
        if self.aberta and self.abre >= 1.0 and not self.ocupada and not self.pego:
            self._vida += dt
            if self._vida >= PISTA_VIDA_S and not self._acabou:
                self._acabou = True
                self.avisar("acabou")
        elif self.ocupada:
            self._vida = min(self._vida, PISTA_VIDA_S * 0.5)   # depois da volta ainda fica um tempo
        if not self.aberta and self.no_chao and not self.pego:
            self._fechada_s += dt
            if self._fechada_s >= PISTA_ABRE_SOZINHA_S:
                self.abrir()
        if self.pego:
            self._fechada_s = 0.0
            self._seguir(dt)
            return
        if self.no_chao and self.vx == 0.0 and self.vy == 0.0:
            return
        while dt > 1e-9:
            h = min(dt, SUBPASSO)
            self._passo(h, area)
            dt -= h

    def _passo(self, h: float, area) -> None:
        k, u = self.k, self.u
        meia = (PISTA_MEIO if self.aberta else PISTA_CAIXA[0]) * u
        x0, x1 = area[0] + meia, area[0] + area[2] - meia
        chao = area[1] + area[3]
        teto = area[1] + PISTA_CAIXA[1] * u
        if self.no_chao:
            self.vx *= math.exp(-PISTA_ATRITO * h)
            if abs(self.vx) < 6.0 * k:
                self.vx = 0.0
        else:
            self.vy += GRAVIDADE * k * h
        self.x += self.vx * h
        self.y += self.vy * h
        if self.x < x0 or self.x > x1:
            self.x = min(max(self.x, x0), x1)
            self.vx = -self.vx * 0.3
        if self.y < teto and self.vy < 0:
            self.y, self.vy = teto, 0.0
        if self.y >= chao:
            self.y = chao
            if self.vy > PISTA_QUIQUE_MIN * k:
                self._balanco = min(1.0, self.vy / (1200.0 * k))
                self.vy = -self.vy * PISTA_QUIQUE
            else:
                if not self.no_chao and self.vy > 0:
                    self._balanco = max(self._balanco, 0.3)
                self.vy = 0.0
                self.no_chao = True

    def pegar(self, gx: float, gy: float) -> None:
        super().pegar(gx, gy)
        self.no_chao = False


# ------------------------------------------------------------------ correio
PAPEL_W, PAPEL_H = 7.0, 9.0           # folha, em u
PAPEL_G = 600.0                       # cai devagar (o ar segura)
PAPEL_VMAX = 170.0                    # px/s × k: velocidade máxima caindo
PAPEL_BALANCO, PAPEL_BALANCO_HZ = 70.0, 0.9   # vai e vem enquanto cai (px/s × k)
PAPEL_PULINHO = 220.0
CARTA_W, CARTA_H = 11.0, 7.0          # envelope, em u
CARTA_G = 1500.0
CARTA_QUIQUE, CARTA_QUIQUE_MIN = 0.2, 160.0
CARTA_PULINHO = 160.0
CARTA_SOBE = 700.0                    # px/s × k: enviada, sobe e some
CARTA_SOME_S = 0.9
MAX_NA_CARTA = 6
CAIXINHA_W, CAIXINHA_H = 9.0, 7.0     # caixa do correio, em u
CAIXINHA_ABRE_S = 0.35
CAIXINHA_SOME_S = 2.5                 # a que chegou, aberta e vazia: espera e some
PRESENTE_RASGA_S = 0.6                # o papel de presente rasgando e voando
N_ESTAMPAS = 4                        # papel de presente: listras, bolinhas, estrelas, xadrez


class _Assenta(_Pegavel):
    """Caixa sem giro que cai até o chão da área e fica deitada (base de papel e carta)."""
    meia_w = meia_h = 1.0

    def _chao(self, h: float, area, g: float, vmax: float | None, quique: float, quique_min: float) -> None:
        k = self.k
        x0, x1 = area[0] + self.meia_w, area[0] + area[2] - self.meia_w
        chao = area[1] + area[3] - self.meia_h
        if self.no_chao:
            self.vx *= math.exp(-6.0 * h)
            if abs(self.vx) < PARA_VX * k:
                self.vx = 0.0
        else:
            self.vy += g * k * h
            if vmax is not None:
                self.vy = min(self.vy, vmax * k)
        self.x += self.vx * h
        self.y += self.vy * h
        if self.x < x0 or self.x > x1:
            self.x = min(max(self.x, x0), x1)
            self.vx = -self.vx * 0.3
        self.y = max(self.y, area[1] + self.meia_h)
        if self.y >= chao:
            self.y = chao
            if self.vy > quique_min * k:
                self.vy = -self.vy * quique
            else:
                if not self.no_chao:
                    self._pousou()
                self.vy = 0.0
                self.no_chao = True
        elif self.y < chao - 0.5:
            self.no_chao = False

    def _pousou(self) -> None:
        pass

    @property
    def parada(self) -> bool:
        return self.no_chao and self.vx == 0.0 and self.vy == 0.0

    def pegar(self, gx: float, gy: float) -> None:
        super().pegar(gx, gy)
        self.no_chao = False


class _Folha(_Assenta):
    """Folha solta (papel, rabisco, papel de presente): cai balançando como folha seca e assenta
    no chão. Clique dá um pulinho."""
    menu = ""

    def __init__(self, x: float, y: float, u: float, k: float = 1.0):
        self.x, self.y, self.u, self.k = float(x), float(y), float(u), float(k)
        self.meia_w, self.meia_h = PAPEL_W / 2 * u, PAPEL_H / 2 * u
        self.vx = self.vy = 0.0
        self.angulo = 0.0
        self.no_chao = False
        self.de = ""                         # veio numa carta de alguém (só lê)
        self._t = 0.0

    def clicar(self, gx: float, gy: float) -> None:
        if self.no_chao:
            self.vy = -PAPEL_PULINHO * self.k
            self.no_chao = False

    def estado_desenho(self) -> dict:
        return {"inclina": self.angulo, "de": self.de, "deitado": self.no_chao}

    def passo(self, dt: float, area) -> None:
        dt = max(0.0, min(float(dt), MAX_DT))
        self._t += dt
        if self.pego:
            self._seguir(dt)
            alvo = max(-0.4, min(0.4, self.vx / (900.0 * self.k)))
            self.angulo += (alvo - self.angulo) * (1 - math.exp(-dt / 0.1))
            return
        if self.parada:
            return
        while dt > 1e-9:
            h = min(dt, SUBPASSO)
            if not self.no_chao and self.vy > 0:       # caindo: vai e vem
                onda = math.sin(2 * math.pi * PAPEL_BALANCO_HZ * self._t)
                self.vx += (PAPEL_BALANCO * self.k * onda - self.vx) * (1 - math.exp(-h / 0.3))
                self.angulo = 0.35 * onda
            self._chao(h, area, PAPEL_G, PAPEL_VMAX, 0.0, 1e9)
            if self.no_chao:
                self.angulo = 0.0
            dt -= h


class Papel(_Folha):
    """Folha de papel. Clique (ou botão direito) abre o balão de escrever (ou de ler, se veio
    de outro Blip). Jogado em cima de uma carta aberta, entra nela."""
    nome = "papel"
    surpreende = False
    menu = "escrever"

    def __init__(self, x: float, y: float, u: float, k: float = 1.0):
        super().__init__(x, y, u, k)
        self.texto = ""

    @property
    def guarda_algo(self) -> bool:
        return bool(self.texto.strip())

    def estado_desenho(self) -> dict:
        return {**super().estado_desenho(), "escrito": bool(self.texto.strip())}


class Rabisco(_Folha):
    """Folhinha de bloquinho com um desenho feito com o mouse (`pontos`, a grade de
    `rabisco.py`). Botão direito abre o balão de rabiscar (ou de ver, se veio de outro Blip).
    Cabe na carta e na caixa."""
    nome = "rabisco"
    surpreende = False
    menu = "rabiscar"

    def __init__(self, x: float, y: float, u: float, k: float = 1.0):
        super().__init__(x, y, u, k)
        self.pontos = _grade.VAZIO

    @property
    def guarda_algo(self) -> bool:
        return self.pontos != _grade.VAZIO

    def estado_desenho(self) -> dict:
        return {**super().estado_desenho(), "pontos": self.pontos}


class PapelPresente(_Folha):
    """Papel de presente: jogado numa caixa fechada, embrulha a caixa (ela vira presente) e
    some. Não vai pelo correio sozinho."""
    nome = "embrulho"
    surpreende = False
    menu = ""

    def __init__(self, x: float, y: float, u: float, k: float = 1.0):
        super().__init__(x, y, u, k)
        self.estampa = 0

    def estado_desenho(self) -> dict:
        return {**super().estado_desenho(), "estampa": self.estampa}


class Carta(_Assenta):
    """Envelope: clique abre e fecha. Aberto, aceita papel solto em cima (vai para dentro,
    `conteudo`). Botão direito: balão com os Blips da rede para mandar. Mandada, sobe e some.
    A que chegou de outro Blip (`de`) cai do alto; ao abrir, espalha o que tem."""
    nome = "carta"
    surpreende = False
    menu = "destinos"

    def __init__(self, x: float, y: float, u: float, k: float = 1.0):
        self.x, self.y, self.u, self.k = float(x), float(y), float(u), float(k)
        self.meia_w, self.meia_h = CARTA_W / 2 * u, CARTA_H / 2 * u
        self.vx = self.vy = 0.0
        self.angulo = 0.0
        self.no_chao = False
        self.aberta = False
        self.conteudo: list[dict] = []       # itens de carta (correio)
        self.de = ""
        self.enviando = False
        self._some = 0.0
        self._foi = False

    @property
    def parada(self) -> bool:
        return not self.enviando and super().parada

    @property
    def guarda_algo(self) -> bool:
        return bool(self.conteudo)

    def alternar(self) -> None:
        self.aberta = not self.aberta
        if self.no_chao:
            self.vy = -CARTA_PULINHO * self.k
            self.no_chao = False
        if self.aberta and self.de and self.conteudo:
            self.avisar("espalhar")
        else:
            self.avisar("fala", "carta_abriu" if self.aberta else "carta_fechou", 0.4)

    def clicar(self, gx: float, gy: float) -> None:
        if not self.enviando:
            self.alternar()

    def por(self, item: dict) -> bool:
        """Põe um item dentro (só aberta, só até MAX_NA_CARTA)."""
        if not self.aberta or self.enviando or len(self.conteudo) >= MAX_NA_CARTA:
            return False
        self.conteudo.append(dict(item))
        return True

    def tirar_tudo(self) -> list[dict]:
        itens, self.conteudo = self.conteudo, []
        return itens

    def _pousou(self) -> None:
        if self.de and not getattr(self, "_avisou_pouso", False):
            self._avisou_pouso = True
            self.avisar("pousou")

    def acerta(self, gx: float, gy: float, folga: float = 0.0) -> bool:
        f = folga + 2 * self.u
        return abs(gx - self.x) <= self.meia_w + f and abs(gy - self.y) <= self.meia_h + f

    def enviar(self) -> None:
        """Foi para a rede: fecha, sobe e some."""
        self.enviando = True
        self.aberta = False
        self.pego = False
        self.vx, self.vy = 0.0, -CARTA_SOBE * self.k

    def estado_desenho(self) -> dict:
        tintas = [int(i.get("cor", 0)) for i in self.conteudo if i.get("tipo") == "tinta"]
        papeis = sum(1 for i in self.conteudo if i.get("tipo") in ("papel", "rabisco"))
        return {"aberta": self.aberta, "papeis": papeis, "tintas": tintas, "de": self.de,
                "inclina": self.angulo, "outros": len(self.conteudo) - papeis - len(tintas),
                "some": self._some}

    def passo(self, dt: float, area) -> None:
        dt = max(0.0, min(float(dt), MAX_DT))
        if self.enviando:
            self._some = min(1.0, self._some + dt / CARTA_SOME_S)
            self.y += self.vy * dt
            self.angulo = 0.15 * math.sin(self._some * 12.0)
            if (self._some >= 1.0 or self.y < area[1] - 4 * self.meia_h) and not self._foi:
                self._foi = True
                self.avisar("acabou")
            return
        if self.pego:
            self._seguir(dt)
            alvo = max(-0.35, min(0.35, self.vx / (1000.0 * self.k)))
            self.angulo += (alvo - self.angulo) * (1 - math.exp(-dt / 0.08))
            return
        self.angulo *= math.exp(-dt / 0.08)
        if self.parada:
            return
        while dt > 1e-9:
            h = min(dt, SUBPASSO)
            self._chao(h, area, CARTA_G, None, CARTA_QUIQUE, CARTA_QUIQUE_MIN)
            dt -= h


class CaixaPapelao(_Assenta):
    """Caixa de papelão: clique abre e fecha (as abas). Aberta, aceita qualquer objeto do
    inventário solto ou jogado em cima (menos outra caixa): vai para dentro (`conteudo`).
    Fechada, o papel de presente embrulha a caixa (`embrulho`, a estampa): ela vira presente e
    não abre nem aceita nada; o primeiro clique rasga o papel, o seguinte abre.
    Botão direito: balão com os Blips da rede para mandar. Mandada, fecha com fita, sobe e
    some. A que chegou de outro Blip (`de`) cai do alto e espera; aberta, o que tem pula para
    fora e ela some. A de item novo (`novos`, progressao.py) faz o mesmo, sem rede: não vai
    para ninguém nem aceita nada; aberta, avisa `novos` e o `Comportamento` solta os itens."""
    nome = "caixa"
    surpreende = False
    menu = "destinos"

    def __init__(self, x: float, y: float, u: float, k: float = 1.0):
        self.x, self.y, self.u, self.k = float(x), float(y), float(u), float(k)
        self.meia_w, self.meia_h = CAIXINHA_W / 2 * u, CAIXINHA_H / 2 * u
        self.vx = self.vy = 0.0
        self.angulo = 0.0
        self.no_chao = False
        self.aberta = False
        self.abre = 0.0                      # 0 fechada .. 1 abas abertas
        self.conteudo: list[dict] = []
        self.de = ""
        self.enviando = False
        self._balanco = 0.0
        self._some = 0.0
        self._foi = False
        self._vazia_s = 0.0                  # a que chegou, aberta e vazia: some depois de um tempo
        self._avisou_pouso = False
        self.embrulho: int | None = None     # estampa do papel de presente (None: sem embrulho)
        self.rasgado: int | None = None      # estampa do papel que está rasgando
        self.rasgo = 1.0                     # 0..1: o papel rasgando (1 = nada acontecendo)
        self.novos: tuple[str, ...] = ()     # itens novos da progressão (os nomes do inventário)
        self.brinde = False                  # é a caixa de item novo

    def trazer(self, novos: tuple[str, ...]) -> None:
        """Vira a caixa de item novo: fechada, sem menu de rede, avisa no pouso e na abertura."""
        self.novos, self.brinde = tuple(novos), True
        self.menu = ""

    @property
    def _chegou(self) -> bool:
        return bool(self.de) or self.brinde

    @property
    def parada(self) -> bool:
        animando = abs(self.abre - (1.0 if self.aberta else 0.0)) > 1e-6 or self._balanco >= 0.01
        sumindo = self._chegou and self.aberta and not self.conteudo and not self.novos and not self._foi
        return (not self.enviando and not animando and not sumindo and self.rasgo >= 1.0
                and super().parada)

    @property
    def guarda_algo(self) -> bool:
        return bool(self.conteudo) or bool(self.novos) or self.embrulho is not None

    def embrulhar(self, estampa: int) -> bool:
        """Vira presente (só fechada, parada nas abas e sem estar indo embora)."""
        if self.aberta or self.abre > 0 or self.enviando or self.embrulho is not None:
            return False
        self.embrulho = int(estampa) % N_ESTAMPAS
        self._balanco = 0.6
        return True

    def rasgar(self) -> None:
        """O papel de presente rasga e voa; a caixa fica fechada, sem embrulho."""
        if self.embrulho is None:
            return
        self.rasgado, self.embrulho, self.rasgo = self.embrulho, None, 0.0
        if self.no_chao:
            self.vy = -CARTA_PULINHO * self.k
            self.no_chao = False
        self.avisar("rasgou")

    def alternar(self) -> None:
        if self.embrulho is not None:
            return
        self.aberta = not self.aberta
        if self.no_chao:
            self.vy = -CARTA_PULINHO * self.k
            self.no_chao = False
        if self.aberta and self.novos:
            self.avisar("novos")
        elif self.aberta and self.de and self.conteudo:
            self.avisar("espalhar")
        else:
            self.avisar("fala", "caixa_abriu" if self.aberta else "caixa_fechou", 0.4)

    def clicar(self, gx: float, gy: float) -> None:
        if self.enviando or self.rasgo < 1.0:
            return
        if self.embrulho is not None:
            self.rasgar()
        else:
            self.alternar()

    def tirar_novos(self) -> tuple[str, ...]:
        novos, self.novos = self.novos, ()
        return novos

    def por(self, item: dict) -> bool:
        if self.brinde or self.embrulho is not None or not self.aberta or self.enviando or len(self.conteudo) >= MAX_NA_CARTA:
            return False
        self.conteudo.append(dict(item))
        return True

    def tirar_tudo(self) -> list[dict]:
        itens, self.conteudo = self.conteudo, []
        return itens

    def acerta(self, gx: float, gy: float, folga: float = 0.0) -> bool:
        f = folga + 3 * self.u
        return abs(gx - self.x) <= self.meia_w + f and self.y - self.meia_h - 2 * f <= gy <= self.y + self.meia_h + f

    def enviar(self) -> None:
        """Foi para a rede: fecha, sobe e some."""
        self.enviando = True
        self.aberta = False
        self.pego = False
        self.vx, self.vy = 0.0, -CARTA_SOBE * self.k

    def _pousou(self) -> None:
        self._balanco = 0.6
        if self._chegou and not self._avisou_pouso:
            self._avisou_pouso = True
            self.avisar(*(("pousou", "presente") if self.embrulho is not None else ("pousou",)))

    def estado_desenho(self) -> dict:
        alfa = 1.0 - self._some
        if self._vazia_s > CAIXINHA_SOME_S:
            alfa = min(alfa, max(0.0, 1.0 - (self._vazia_s - CAIXINHA_SOME_S) / 0.5))
        return {"abre": self.abre, "balanco": self._balanco, "de": self.de, "sumindo": alfa,
                "dentro": ([i.get("tipo", "") for i in self.conteudo[:3]] or list(self.novos[:3])),
                "cheia": bool(self.conteudo) or bool(self.novos),
                "inclina": self.angulo, "embrulho": self.embrulho, "rasgo": self.rasgo,
                "rasgado": self.rasgado}

    def passo(self, dt: float, area) -> None:
        dt = max(0.0, min(float(dt), MAX_DT))
        self._balanco *= math.exp(-7.0 * dt)
        if self.rasgo < 1.0:
            self.rasgo = min(1.0, self.rasgo + dt / PRESENTE_RASGA_S)
            if self.rasgo >= 1.0:
                self.rasgado = None
        alvo = 1.0 if self.aberta else 0.0
        passo_abas = dt / CAIXINHA_ABRE_S
        self.abre = min(alvo, self.abre + passo_abas) if self.abre < alvo else max(alvo, self.abre - passo_abas)
        if self.enviando:
            self._some = min(1.0, self._some + dt / CARTA_SOME_S)
            self.y += self.vy * dt
            self.angulo = 0.12 * math.sin(self._some * 12.0)
            if (self._some >= 1.0 or self.y < area[1] - 4 * self.meia_h) and not self._foi:
                self._foi = True
                self.avisar("acabou")
            return
        if self._chegou and self.aberta and not self.conteudo and not self.novos:
            self._vazia_s += dt
            if self._vazia_s > CAIXINHA_SOME_S + 0.5 and not self._foi:
                self._foi = True
                self.avisar("acabou")
        if self.pego:
            self._seguir(dt)
            alvo_a = max(-0.3, min(0.3, self.vx / (1000.0 * self.k)))
            self.angulo += (alvo_a - self.angulo) * (1 - math.exp(-dt / 0.08))
            return
        self.angulo *= math.exp(-dt / 0.08)
        if self.no_chao and self.vx == 0.0 and self.vy == 0.0:
            return
        while dt > 1e-9:
            h = min(dt, SUBPASSO)
            vy = self.vy
            self._chao(h, area, GRAVIDADE, None, 0.3, 300.0)
            if vy > 300.0 * self.k and self.vy < 0:
                self._balanco = min(1.0, vy / (1500.0 * self.k))
            dt -= h


class Chapeu(_Assenta):
    """Chapéu solto: cai com um quiquezinho e fica no chão. Não está em `FABRICAS`: o
    inventário dos chapéus vem da coleção. `modelo` é o id em `chapeus`."""
    nome = "chapeu"
    surpreende = False
    arrastavel = True
    menu = ""

    def __init__(self, x: float, y: float, u: float, k: float, modelo: str):
        from .desenho_chapeus import CAIXA          # (o desenho puxa o Qt: só quando precisa)
        self.x, self.y, self.u, self.k = float(x), float(y), float(u), float(k)
        self.modelo = modelo
        _, _, w, h = CAIXA.get(modelo, (0.0, 0.0, 14.0, 9.0))
        self.meia_w, self.meia_h = w / 2 * u, h / 2 * u
        self.vx = self.vy = 0.0
        self.angulo = 0.0
        self.no_chao = False

    def estado_desenho(self) -> dict:
        return {"modelo": self.modelo, "inclina": self.angulo}

    def passo(self, dt: float, area) -> None:
        dt = max(0.0, min(float(dt), MAX_DT))
        if self.pego:
            self._seguir(dt)
            alvo = max(-0.4, min(0.4, self.vx / (900.0 * self.k)))
            self.angulo += (alvo - self.angulo) * (1 - math.exp(-dt / 0.1))
            return
        self.angulo *= math.exp(-dt / 0.08)
        if self.parada:
            return
        while dt > 1e-9:
            h = min(dt, SUBPASSO)
            self._chao(h, area, GRAVIDADE, None, 0.3, 300.0)
            dt -= h


class RelogioPonto(_Assenta):
    """O relógio de ponto da entrada `ponto`: adereço de cena, fora do inventário (como o
    `Chapeu`, não está em `FABRICAS`). Aparece no chão com um pop (`cresce`), dá um tranco
    quando bate (`bater`) e some quando a cena manda. Não se arrasta nem reage ao clique."""
    nome = "ponto"
    surpreende = False
    arrastavel = False
    menu = ""
    MEIA_W, MEIA_H = 5.5, 7.9               # em u (o desenho, 4,6 × 6,6, vai a 1,2×)
    FENDA_X, FENDA_Y = -2.4, 2.5            # a fenda, do centro, em u, com lado=1 (fica do lado dele)
    CRESCE_S, TRANCO_S = 0.25, 0.12

    def __init__(self, x: float, chao: float, u: float, k: float = 1.0, lado: float = 1.0):
        self.u, self.k, self.lado = float(u), float(k), 1.0 if lado >= 0 else -1.0
        self.meia_w, self.meia_h = self.MEIA_W * u, self.MEIA_H * u
        self.x, self.y = float(x), float(chao) - self.meia_h
        self.vx = self.vy = 0.0
        self.angulo = 0.0
        self.no_chao = True
        self.cresce = 0.0                    # 0..1: o pop de aparecer
        self.tranco = 0.0                    # 1 no instante do tec, cai rápido

    def bater(self) -> None:
        self.tranco = 1.0

    def estado_desenho(self) -> dict:
        return {"escala": self.cresce, "tranco": self.tranco, "lado": self.lado}

    def passo(self, dt: float, area) -> None:
        dt = max(0.0, min(float(dt), MAX_DT))
        self.cresce = min(1.0, self.cresce + dt / self.CRESCE_S)
        self.tranco *= math.exp(-dt / self.TRANCO_S)


class AviaoGigante(_Pegavel):
    """O avião de papel gigante da entrada `aviao` (uns 3 lados), com ele sentado dentro. Fora do
    inventário. Quem move é a cena: (x, y) é o assento, onde ficam os pés dele; `lado` é para
    onde o bico aponta. Tem janela própria (como todo solto, só o desenho pega clique) e não se
    arrasta nem reage ao clique."""
    nome = "aviao_gigante"
    surpreende = False
    arrastavel = False
    menu = ""
    em_repouso = True
    parada = True

    def __init__(self, x: float, y: float, u: float, k: float = 1.0, lado: float = 1.0):
        self.x, self.y, self.u, self.k = float(x), float(y), float(u), float(k)
        self.lado = 1.0 if lado >= 0 else -1.0
        self.vx = self.vy = 0.0
        self.angulo = 0.0
        self.no_chao = False
        self.inclina = 0.0
        self.t = 0.0

    def estado_desenho(self) -> dict:
        return {"lado": self.lado, "inclina": self.inclina * self.lado, "t": self.t}

    def passo(self, dt: float, area) -> None:
        self.t += max(0.0, min(float(dt), MAX_DT))


# o que o inventário oferece, na ordem do carrossel: nome -> (chave do nome na tabela de textos,
# fábrica(gx, gy, u, k, area))
FABRICAS: dict[str, tuple[str, Callable[[float, float, float, float, tuple], _Pegavel]]] = {
    "bola": ("item.bola", lambda gx, gy, u, k, area: Bola(gx, gy, BOLA_R * u, k)),
    "livro": ("item.livro", lambda gx, gy, u, k, area: Livro(gx, gy, u, k)),
    "aviao": ("item.aviao", lambda gx, gy, u, k, area: Aviao(gx, gy, 1.0, k, area)),
    "balao": ("item.balao", lambda gx, gy, u, k, area: BalaoFesta(gx, gy, u, k)),
    "skate": ("item.skate", lambda gx, gy, u, k, area: Skate(gx, gy, u, k)),
    "pipa": ("item.pipa", lambda gx, gy, u, k, area: Pipa(gx, gy, u, k)),
    "tinta": ("item.tinta", lambda gx, gy, u, k, area: BombaTinta(gx, gy, u, k)),
    "papel": ("item.papel", lambda gx, gy, u, k, area: Papel(gx, gy, u, k)),
    "rabisco": ("item.rabisco", lambda gx, gy, u, k, area: Rabisco(gx, gy, u, k)),
    "carta": ("item.carta", lambda gx, gy, u, k, area: Carta(gx, gy, u, k)),
    "caixa": ("item.caixa", lambda gx, gy, u, k, area: CaixaPapelao(gx, gy, u, k)),
    "embrulho": ("item.embrulho", lambda gx, gy, u, k, area: PapelPresente(gx, gy, u, k)),
}


def rotulo(nome: str) -> str:
    """O nome do item no inventário, no idioma escolhido (tabela de textos)."""
    return t(FABRICAS[nome][0])
