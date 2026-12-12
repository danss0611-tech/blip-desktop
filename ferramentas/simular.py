"""Simulação headless do Blip (fora dos testes, como a folha.py).

  python ferramentas/simular.py [--horas 1] [--agitacao normal] [--semente 1] [--monitores 1]
                                [--itens bola,livro,skate]

Roda o `Comportamento` sem janela, com semente fixa e um perfil de uso que alterna três
modos: "mouse" (mexe no mouse), "digita" (mouse parado; na leitura de 1/s o ocioso do Windows
volta a 0 em 70% das vezes) e "pausa" (lê ou está ausente: não toca em nada). Como o app,
chama `definir_janela_ativa` a 10/s e `definir_ocioso` e `definir_sinais` a 1/s.

`--itens` solta esses itens do inventário no chão no começo (como se a pessoa tivesse largado),
espalhados pela tela; sem a opção, nada muda.

No fim imprime: cenas iniciadas por tipo, cenas e falas começadas em cada modo, as cenas que não
são micro no lugar começadas digitando, deslocamentos (`anda`) e travessias (`cruza`) por hora,
tempo de hélice e deslocamento em larguras de tela.
"""
from __future__ import annotations

import argparse
import math
import os
import random
import sys
from collections import Counter
from datetime import date

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from blip_desktop.comportamento import Comportamento  # noqa: E402
from blip_desktop.diretor import _ENTRADA, Categoria, Evento  # noqa: E402
from blip_desktop.falas import Banco, carregar_falas  # noqa: E402
from blip_desktop.folego import sozinho  # noqa: E402
from blip_desktop.tela_win import InfoJanela  # noqa: E402

LARGURA, ALTURA, BARRA = 1920, 1080, 40
MODOS = (("mouse", 0.30), ("digita", 0.45), ("pausa", 0.25))
DURACAO = {"mouse": (30.0, 180.0), "digita": (60.0, 600.0), "pausa": (20.0, 300.0)}
AUSENTE_CHANCE, AUSENTE = 0.15, (600.0, 1500.0)    # parte das pausas é sair da mesa
TECLA_CHANCE = 0.7                                  # digitando: leitura de 1/s com ocioso 0
APPS = {"mouse": ("chrome.exe", "excel.exe", "chrome.exe"), "digita": ("winword.exe", "notepad.exe")}
VEL_MOUSE = 900.0                                   # px/s do cursor indo a um ponto
DIA = date(2026, 12, 9).toordinal()                 # uma quarta-feira
HORA_INICIO = 9


# fora do catálogo, mas pagam orçamento: o recolher gasta um `anda`, a pista um `cruza`
_FORA_DO_CATALOGO = {Evento.GUARDAR: "anda", Evento.PISTA: "cruza"}


def _mov(ev: Evento) -> str:
    """O tipo de movimento do evento (`anda`, `cruza` ou `fica`), pelo catálogo do diretor."""
    e = _ENTRADA.get(ev)
    return e.mov if e is not None else _FORA_DO_CATALOGO.get(ev, "fica")


class Perfil:
    """O que a pessoa está fazendo: modo, cursor, ocioso do Windows e janela na frente."""

    def __init__(self, rng: random.Random):
        self.rng = rng
        self.modo, self.fim = "pausa", 0.0
        self.cursor = [LARGURA * 0.5, ALTURA * 0.4]
        self.alvo: list[float] | None = None
        self.espera = 0.0
        self.ultima_entrada = 0.0
        self.janela: InfoJanela | None = None
        self.hwnd = 100

    def _novo_bloco(self, t: float) -> None:
        r, acc = self.rng.random(), 0.0
        for modo, p in MODOS:
            acc += p
            if r < acc:
                break
        self.modo = modo
        dur = DURACAO[modo]
        if modo == "pausa" and self.rng.random() < AUSENTE_CHANCE:
            dur = AUSENTE
        self.fim = t + self.rng.uniform(*dur)
        if modo in APPS:
            self.hwnd += 1
            maxi = self.rng.random() < 0.5
            rect = (0.0, 0.0, LARGURA, ALTURA - BARRA) if maxi else (240.0, 180.0, 1300.0, 700.0)
            self.janela = InfoJanela(self.hwnd, rect, maxi, False, "Janela", False,
                                     self.rng.choice(APPS[modo]))

    def passo(self, t: float, dt: float) -> None:
        if t >= self.fim:
            self._novo_bloco(t)
        if self.modo != "mouse":
            return
        if self.alvo is None:
            self.espera -= dt
            if self.espera <= 0:
                self.alvo = [self.rng.uniform(0, LARGURA), self.rng.uniform(0, ALTURA - BARRA)]
            return
        dx, dy = self.alvo[0] - self.cursor[0], self.alvo[1] - self.cursor[1]
        d = math.hypot(dx, dy)
        passo = VEL_MOUSE * dt
        if d <= passo:
            self.cursor = list(self.alvo)
            self.alvo, self.espera = None, self.rng.uniform(0.2, 3.0)
        else:
            self.cursor[0] += dx / d * passo
            self.cursor[1] += dy / d * passo
        self.ultima_entrada = t

    def leitura_ocioso(self, t: float) -> float:
        if self.modo == "digita" and self.rng.random() < TECLA_CHANCE:
            self.ultima_entrada = t
        return t - self.ultima_entrada


def _largar_itens(c, itens) -> None:
    """Solta os itens do inventário no chão, espalhados (antes do primeiro quadro: ele ainda está
    chegando, então nada vira entrega)."""
    for i, nome in enumerate(itens):
        x, y = LARGURA * (0.2 + 0.25 * i), ALTURA * 0.5
        ident = c.pegar_do_menu(nome, x, y)
        if ident is not None:
            c.mover_solto(ident, x, y)
            c.soltar_solto(ident, x, y)


def simular(horas: float = 1.0, agitacao: str = "normal", semente: int = 1, monitores: int = 1,
            fps: int = 30, itens: tuple = ()) -> dict:
    raiz = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    falas = carregar_falas(os.path.join(raiz, "falas_desktop.md"))
    area = (0.0, 0.0, float(LARGURA), float(ALTURA - BARRA))
    monitor = (0.0, 0.0, float(LARGURA), float(ALTURA))
    c = Comportamento(area, 64, Banco(falas, random.Random(semente)), rng=random.Random(semente),
                      monitor=monitor)
    if monitores > 1:
        c.mundo.definir_telas([((LARGURA * i, 0.0, float(LARGURA), float(ALTURA - BARRA)),
                                (LARGURA * i, 0.0, float(LARGURA), float(ALTURA)))
                               for i in range(monitores)])
    c.definir_agitacao(agitacao)
    _largar_itens(c, itens)
    perfil = Perfil(random.Random(semente * 7919 + 1))
    dt = 1.0 / fps
    total = horas * 3600.0

    cenas: Counter = Counter()
    cenas_modo: Counter = Counter()
    falas_modo: Counter = Counter()
    sozinho_modo: Counter = Counter()
    gatilhos_digitando: Counter = Counter()
    cenas_digitando: Counter = Counter()      # o que não é micro no lugar, começado digitando

    iniciar = c.diretora.iniciar

    def contar_cena(ev, ator):
        ok = iniciar(ev, ator)
        if ok:
            cenas[ev.name] += 1
            cenas_modo[(perfil.modo, _mov(ev))] += 1
            cenas_modo[perfil.modo] += 1
            e = _ENTRADA.get(ev)
            micro_fica = e is not None and e.cat == Categoria.MICRO and e.mov == "fica"
            if perfil.modo == "digita" and not micro_fica:
                cenas_digitando[ev.name] += 1
            if e is not None and e.cat == Categoria.ATO:
                cenas_modo[(perfil.modo, "ato")] += 1
            elif ev == Evento.OCASIAO:
                cenas_modo[(perfil.modo, "ocasiao")] += 1
        return ok

    c.diretora.iniciar = contar_cena
    falar = c._falar

    def contar_fala(f):
        falas_modo[perfil.modo] += 1
        if sozinho(f.gatilho):
            sozinho_modo[perfil.modo] += 1
            if perfil.modo == "digita":
                gatilhos_digitando[f.gatilho] += 1
        falar(f)

    c._falar = contar_fala

    t, prox_tela, prox_sinal = 0.0, 0.0, 0.0
    helice, desloc, x_ant, area_ant = 0.0, 0.0, c.mundo.x, c.area
    tempo_modo: Counter = Counter()
    while t < total:
        perfil.passo(t, dt)
        if t >= prox_tela:
            prox_tela += 0.1
            c.definir_janela_ativa(perfil.janela)
        if t >= prox_sinal:
            prox_sinal += 1.0
            c.definir_ocioso(perfil.leitura_ocioso(t))
            c.definir_sinais(volume=0.5, caps=False, copias=0, spotify=False,
                             microfone=False, camera=False, aviso=None)
        hora = (HORA_INICIO + int(t // 3600)) % 24
        c.tick(dt, tuple(perfil.cursor), hora=hora, dia=DIA)
        tempo_modo[perfil.modo] += dt
        if c.mundo.estado == "helice":
            helice += dt
        if c.area == area_ant:
            desloc += abs(c.mundo.x - x_ant)
        x_ant, area_ant = c.mundo.x, c.area
        t += dt

    return {"horas": horas, "agitacao": agitacao, "semente": semente, "cenas": cenas,
            "cenas_modo": cenas_modo, "falas_modo": falas_modo, "sozinho_modo": sozinho_modo,
            "gatilhos_digitando": gatilhos_digitando, "cenas_digitando": cenas_digitando,
            "itens": tuple(itens), "helice_s": helice,
            "larguras": desloc / LARGURA, "tempo_modo": tempo_modo}


def resumo(r: dict) -> str:
    h = r["horas"]
    cm, fm, sm = r["cenas_modo"], r["falas_modo"], r["sozinho_modo"]
    anda = sum(cm[(m, "anda")] for m, _ in MODOS)
    cruza = sum(cm[(m, "cruza")] for m, _ in MODOS)
    itens = f", itens {','.join(r['itens'])}" if r.get("itens") else ""
    linhas = [f"== {h:g} h, {r['agitacao']}, semente {r['semente']}{itens} ==",
              "tempo em cada modo (min): " + ", ".join(
                  f"{m} {r['tempo_modo'][m] / 60:.0f}" for m, _ in MODOS),
              "cenas por tipo: " + ", ".join(f"{k} {v}" for k, v in r["cenas"].most_common())]
    for m, _ in MODOS:
        linhas.append(f"  {m:6}: {cm[m]:3} cenas ({cm[(m, 'ato')]} atos, {cm[(m, 'ocasiao')]} ocasiões,"
                      f" {cm[(m, 'anda')]} anda, {cm[(m, 'cruza')]} cruza), {fm[m]:3} falas ({sm[m]} sozinho)")
    atos = sum(cm[(m, "ato")] for m, _ in MODOS)
    linhas += [f"atos/h {atos / h:.1f}   anda/h {anda / h:.1f}   cruza/h {cruza / h:.1f}   "
               f"PASSEIO_VOANDO/h {r['cenas']['PASSEIO_VOANDO'] / h:.1f}",
               f"hélice {r['helice_s'] / h:.0f} s/h   deslocamento {r['larguras'] / h:.1f} larguras/h"]
    cd = r["cenas_digitando"]
    linhas.append(f"cenas começadas digitando (fora micro no lugar): {sum(cd.values())}"
                  + (" (" + ", ".join(f"{k} {v}" for k, v in cd.most_common()) + ")" if cd else ""))
    if r["gatilhos_digitando"]:
        linhas.append("falas sozinho digitando: " + ", ".join(
            f"{k} {v}" for k, v in r["gatilhos_digitando"].most_common()))
    return "\n".join(linhas)


def main(argv=None) -> None:
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--horas", type=float, default=1.0)
    p.add_argument("--agitacao", default="normal", choices=("calmo", "normal", "agitado"))
    p.add_argument("--semente", type=int, default=1)
    p.add_argument("--monitores", type=int, default=1)
    p.add_argument("--fps", type=int, default=30)
    p.add_argument("--itens", default="", help="itens do inventário soltos no chão no começo (bola,livro,skate)")
    a = p.parse_args(argv)
    itens = tuple(n for n in a.itens.split(",") if n)
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    print(resumo(simular(a.horas, a.agitacao, a.semente, a.monitores, a.fps, itens)))


if __name__ == "__main__":
    main()
