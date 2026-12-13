"""Folha de conferência do Blip (fora dos testes).

  python ferramentas/folha.py caras SAIDA.png       todas as caras, em 64 e 128 px
  python ferramentas/folha.py fundos SAIDA.png [ESCALA] [LADO]   64 px reais em 5 papéis de parede
                                                    (ESCALA 2 amplia sem suavizar; LADO 48 = Pequeno)
  python ferramentas/folha.py comparar ANTES.png DEPOIS.png SAIDA.png   antes em cima, depois embaixo
  python ferramentas/folha.py idle SAIDA.png        8 s parado em NORMAL e os gráficos de bob e led
  python ferramentas/folha.py pecas SAIDA.png [ESCALA]   chapéus e adereços ao lado do Blip de 64 px,
                                                    no branco e no escuro, e os ícones do inventário
  python ferramentas/folha.py pulo SAIDA.png        o pulinho e 1 s de caminhada, com sx, sy e bob
  python ferramentas/folha.py gif SAIDA.gif [ROTEIRO]   animação de um roteiro
  python ferramentas/folha.py cena SAIDA.gif EVENTO [SEMENTE]   uma cena do diretor (BOLA, LIVRO...)
                                                    ou uma ocasião: OCASIAO:app_editor, OCASIAO:volume_max...
                                                    ATUALIZAR: a atualização fingida (rodinha, falas, subida)
  python ferramentas/folha.py balao SAIDA.png [TEMA]   o balão em todas as posições, entrada e saída
                                                    (TEMA: escuro ou claro, como no Windows)
  python ferramentas/folha.py balao SAIDA.png [TEMA] ID [ID...]   falas de verdade (ids do
                                                    falas_desktop.md, ex.: app_editor-2 spotify-3),
                                                    inteiras, no tamanho de 64 px, no escuro e no claro
  python ferramentas/folha.py entrada SAIDA.gif ID [SEMENTE]   a abertura do app com a entrada ID
                                                    (caixa, subir, acordar...; a tela inteira, reduzida)
  python ferramentas/folha.py primeira SAIDA.gif [CLIQUE_S|-] [SEMENTE]   a primeira vez (caixa, desligado;
                                                    com CLIQUE_S, liga e passa pela projeção)
  python ferramentas/folha.py solto SAIDA.gif NOME [cair|jogar|clicar] [SEGUNDOS] [ESCALA]
                                                    um objeto do inventário: solto parado, jogado
                                                    ou clicado (a tela inteira, reduzida)
Roteiros: troca (passa por vários humores), efeitos, sono.
"""
from __future__ import annotations

import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if sys.platform != "win32":
    os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from PySide6.QtCore import QPointF, QRect, QRectF, Qt  # noqa: E402
from PySide6.QtGui import QColor, QFont, QImage, QLinearGradient, QPainter, QPainterPath, QPen  # noqa: E402
from PySide6.QtWidgets import QApplication, QWidget  # noqa: E402

from blip_desktop.animacao import Animador, Gesto  # noqa: E402
from blip_desktop.corpo import desenhar_blip  # noqa: E402
from blip_desktop.desenho_aderecos import desenhar_adereco  # noqa: E402
from blip_desktop.rosto import Efeito, Humor  # noqa: E402

FUNDO = QColor(34, 38, 46)


def caras(saida: str) -> None:
    humores = list(Humor)
    col, cel = 9, 150
    lin = (len(humores) + col - 1) // col
    img = QImage(col * cel, lin * cel, QImage.Format.Format_ARGB32)
    img.fill(FUNDO)
    p = QPainter(img)
    p.setRenderHint(QPainter.RenderHint.Antialiasing)
    for i, h in enumerate(humores):
        a = Animador(random.Random(2))
        a.definir_ja(h)
        for _ in range(40):
            q = a.passo(1 / 60)
        x, y = (i % col) * cel, (i // col) * cel
        p.save(); p.translate(x + 11, y + 22); desenhar_blip(p, q, 128); p.restore()
        p.save(); p.translate(x + 4, y + 4); desenhar_blip(p, q, 36); p.restore()
        p.setPen(QColor(200, 205, 215)); p.setFont(QFont("Segoe UI", 8))
        p.drawText(QRectF(x, y + cel - 16, cel, 14), Qt.AlignmentFlag.AlignCenter, h.name.lower())
    p.end()
    img.save(saida)


def _roteiro(nome: str):
    """Lista de (segundo, ação) aplicada num Animador."""
    if nome == "efeitos":
        return [(0.5, lambda a: a.efeito(Efeito.SUSTO)), (1.6, lambda a: a.efeito(Efeito.MENEIO)),
                (3.2, lambda a: a.efeito(Efeito.REVIRAR)), (5.0, lambda a: a.gesto(Gesto.ACENAR, 1.4)),
                (6.6, lambda a: a.pular())], 8.0
    if nome == "sono":
        return [(0.3, lambda a: a.definir(Humor.SONOLENTO)), (3.0, lambda a: a.definir(Humor.DORMINDO)),
                (8.0, lambda a: a.definir(Humor.NORMAL))], 10.0
    seq = [Humor.ATENTO, Humor.FELIZ, Humor.SURPRESO, Humor.BRAVO, Humor.CONFUSO,
           Humor.RECUSANDO, Humor.ORGULHOSO, Humor.CORACAO, Humor.NORMAL]
    return [(0.4 + i * 0.9, (lambda h: lambda a: a.definir(h))(h)) for i, h in enumerate(seq)], 9.0


def _quadros(nome: str, lado: int, fps: int):
    """Gera (t, QImage) do roteiro."""
    acoes, dur = _roteiro(nome)
    a = Animador(random.Random(5))
    n = int(dur * fps)
    passo = 1 / 60
    t = 0.0
    for i in range(n):
        for _ in range(60 // fps):
            t += passo
            for seg, f in [x for x in acoes if t - passo < x[0] <= t]:
                f(a)
            q = a.passo(passo)
        img = QImage(int(lado * 1.4), int(lado * 1.5), QImage.Format.Format_ARGB32)
        img.fill(FUNDO)
        p = QPainter(img)
        p.translate(lado * 0.2, lado * 0.4)
        desenhar_blip(p, q, lado)
        p.end()
        yield t, img


def _pil(img):
    from PIL import Image
    b = img.constBits().tobytes()
    return Image.frombuffer("RGBA", (img.width(), img.height()), b, "raw", "BGRA", 0, 1).convert("RGB")


def gif(saida: str, nome: str = "troca", lado: int = 128, fps: int = 30) -> None:
    quadros = [_pil(img) for _, img in _quadros(nome, lado, fps)]
    quadros[0].save(saida, save_all=True, append_images=quadros[1:], duration=int(1000 / fps), loop=0)


def tira(saida: str, nome: str, de: float, ate: float, lado: int = 96) -> None:
    """Quadros entre 'de' e 'ate' (s), lado a lado: para conferir a fluidez."""
    from PIL import Image
    imgs = [_pil(img) for t, img in _quadros(nome, lado, 60) if de <= t <= ate]
    col = 10
    w, h = imgs[0].size
    folha = Image.new("RGB", (w * col, h * ((len(imgs) + col - 1) // col)))
    for i, im in enumerate(imgs):
        folha.paste(im, ((i % col) * w, (i // col) * h))
    folha.save(saida)


def cena(saida: str, evento: str, semente: int = 1, lado: int = 64, fps: int = 30) -> None:
    """GIF de uma cena do diretor: o Blip num pedaço do chão, com os adereços
    (na mão e soltos) e a fala escrita em cima."""
    from blip_desktop.comportamento import Comportamento
    from blip_desktop.diretor import Evento
    from blip_desktop.falas import Banco, carregar_falas
    raiz = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    falas = carregar_falas(os.path.join(raiz, "falas_desktop.md"))
    area = (0, 0, 1920, 1040)
    comp = Comportamento(area, lado, Banco(falas, random.Random(semente)), random.Random(semente))
    comp.diretor.tick = lambda agora, ctx: None
    for _ in range(600):                       # abertura e o oi passam
        comp.tick(1 / 60, None)
    comp.locutor.calar()
    if evento.upper().startswith("OCASIAO:"):          # reação ao PC: pela chave da ocasião
        from blip_desktop.ocasioes import APPS, ROTINA, SINAIS
        todas = [*APPS.values(), *(x.ocasiao for x in SINAIS.values()), *(f.ocasiao for f in ROTINA)]
        comp.ocasiao = next(o for o in todas if o.chave == evento.split(":", 1)[1].lower())
        evento = "OCASIAO"
    if evento.upper() == "SKATE":                      # precisa de um skate largado no chão
        ident = comp.pegar_do_menu("skate", comp.mundo.x + 160, area[3] - 30)
        comp.soltar_solto(ident, comp.mundo.x + 160, area[3] - 30)
        for _ in range(180):
            comp.tick(1 / 60, None)
        comp.locutor.calar()
        comp.tick(1 / 60, None)
    if evento.upper().startswith("GUARDAR"):           # GUARDAR:nome — um item esquecido ao lado
        nome = evento.split(":", 1)[1] if ":" in evento else "bola"
        x = comp.mundo.x + 160
        ident = comp.pegar_do_menu(nome, x, area[3] - 30)
        comp.mover_solto(ident, x, area[3] - 30)
        comp.soltar_solto(ident, x, area[3] - 30)
        for _ in range(240):
            comp.tick(1 / 60, None)
        comp.locutor.calar()
        comp.tick(1 / 60, None)
        comp._guardar_alvo = ident
        comp._soltos[ident].parado_s = 41.0
        evento = "GUARDAR"
    if evento.upper() == "PIPA":                       # entregue na mão: a cena começa sozinha
        x, y = comp.mundo.x, comp.mundo.y - 20
        ident = comp.pegar_do_menu("pipa", x, y)
        comp.mover_solto(ident, x, y)
        comp.locutor.calar()
        comp.soltar_solto(ident, x, y)
        assert comp.diretora.ativa == Evento.PIPA, "não pegou a pipa"
    elif evento.upper() == "ATUALIZAR":               # finge o download: 4 s baixando, depois pronto
        comp.definir_atualizacao("baixando", "9.9.9")
        comp.tick(1 / 60, None)
        assert comp.diretora.ativa == Evento.ATUALIZAR, "a atualização não começou"
    else:
        assert comp.encenar(Evento[evento.upper()]), "o Blip não está livre"
    atualizar = evento.upper() == "ATUALIZAR"
    larg, alt = 1000, (460 if evento.upper() in ("PIPA", "PISTA") else 300)
    if atualizar:                                      # a tela toda em altura: ele sai pelo topo
        larg, alt = 600, area[3] + 140
    x0, y0 = comp.mundo.x - larg / 2, area[3] - alt + 20
    quadros, depois = [], None
    while depois is None or depois > 0:
        for _ in range(60 // fps):
            s = comp.tick(1 / 60, None)
        if atualizar and comp.agora >= 14.0 and comp.fase_atualizacao == "baixando":
            comp.definir_atualizacao("pronto", "9.9.9")
        if comp.diretora.ativa is None or (atualizar and comp.pedido_instalar):
            depois = (fps // 2) if depois is None else depois - 1
        img = QImage(larg, alt, QImage.Format.Format_ARGB32)
        img.fill(FUNDO)
        p = QPainter(img)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        p.fillRect(QRectF(0, area[3] - y0, larg, alt), QColor(24, 27, 33))     # barra de tarefas
        _linhas(p, s, x0, y0)
        for so in s.soltos:
            p.save(); p.translate(so.x - x0, so.y - y0)
            desenhar_adereco(p, so.nome, lado / 26, so.estado); p.restore()
        p.save(); p.translate(s.x - x0, s.y - y0)
        na_mao = None
        if s.mao is not None:
            nome, est, (mx, my) = s.mao
            def na_mao(pp, nome=nome, est=est, mx=mx, my=my):
                from blip_desktop.desenho_aderecos import desenhar_na_mao
                desenhar_na_mao(pp, nome, est, (mx, my))
        desenhar_blip(p, s.quadro, lado, na_mao)
        p.restore()
        p.setPen(QColor(220, 224, 232)); p.setFont(QFont("Segoe UI", 10))
        if s.balao is not None:
            p.drawText(QRectF(10, 6, larg - 20, 60), Qt.AlignmentFlag.AlignLeft,
                       "".join(t for t, _ in s.balao.trechos))
        p.setPen(QColor(255, 220, 120)); p.setFont(QFont("Segoe UI", 9))
        p.drawText(QRectF(larg - 160, 6, 150, 16), Qt.AlignmentFlag.AlignRight,
                   f"{evento.upper()}  {comp.agora:5.1f}s")
        p.end()
        quadros.append(_pil(img))
    quadros[0].save(saida, save_all=True, append_images=quadros[1:], duration=int(1000 / fps), loop=0)


def _linhas(p, s, x0: float, y0: float) -> None:
    """As linhas de pipa da saída (vivas e sumindo), deslocadas por (x0, y0)."""
    from blip_desktop.desenho_aderecos import COR_FIO
    from blip_desktop.desenho_estilo import fio
    from blip_desktop.linhas import curva
    for l in getattr(s, "linhas", []):
        cx, cy = curva(l)
        c = QPainterPath(QPointF(l.x0 - x0, l.y0 - y0))
        c.quadTo(QPointF(cx - x0, cy - y0), QPointF(l.x1 - x0, l.y1 - y0))
        fio(p, c, COR_FIO, 1.5, max(0.0, min(1.0, l.alfa)))          # como a janela_linha


def _caixa(p, cx) -> None:
    """A caixa da abertura (como a `janela_caixa` desenha), em coordenadas da tela."""
    from blip_desktop.janela_caixa import JanelaCaixa
    p.save()
    p.setOpacity(cx.alfa)
    JanelaCaixa._isopor(None, p, cx, atras=True)
    p.save()
    p.translate(cx.x, cx.y - cx.pulinho())
    p.rotate(math.degrees(cx.angulo()))
    JanelaCaixa._corpo(None, p, cx)
    p.restore()
    JanelaCaixa._isopor(None, p, cx, atras=False)
    p.restore()


def _quadro_tela(comp, s, lado: int, esc: float, rotulo: str, projecao=None) -> QImage:
    """A área inteira reduzida: chão, soltos, manchas, a caixa, o Blip (com o da mão) e a fala."""
    area = comp.area
    img = QImage(round(area[2] * esc), round(area[3] * esc) + 24, QImage.Format.Format_ARGB32)
    img.fill(FUNDO)
    p = QPainter(img)
    p.setRenderHint(QPainter.RenderHint.Antialiasing)
    p.fillRect(QRectF(0, area[3] * esc, img.width(), 24), QColor(24, 27, 33))   # barra de tarefas
    p.scale(esc, esc)
    for m in getattr(s, "manchas", []):
        from blip_desktop.desenho_aderecos import desenhar_mancha
        p.save(); p.translate(m.x, m.y); p.setOpacity(m.alfa)
        desenhar_mancha(p, 1.1 * lado, m.cor, m.semente); p.restore()
    _linhas(p, s, 0.0, 0.0)
    from blip_desktop.janela_adereco import POR_CIMA_DO_BLIP
    for so in s.soltos:
        if so.nome not in POR_CIMA_DO_BLIP:
            p.save(); p.translate(so.x, so.y)
            desenhar_adereco(p, so.nome, lado / 26, so.estado); p.restore()
    caixa = getattr(s, "caixa", None)
    na_frente = caixa is not None and getattr(caixa, "segura", False)   # a primeira vez: ele dentro
    if caixa is not None and not na_frente:
        _caixa(p, caixa)
    p.save(); p.translate(s.x, s.y)
    na_mao = None
    if s.mao is not None:
        nome, est, (mx, my) = s.mao
        def na_mao(pp, nome=nome, est=est, mx=mx, my=my):
            from blip_desktop.desenho_aderecos import desenhar_na_mao
            desenhar_na_mao(pp, nome, est, (mx, my))
    desenhar_blip(p, s.quadro, lado, na_mao)
    p.restore()
    for so in s.soltos:                        # o que vai na frente dele (o avião gigante)
        if so.nome in POR_CIMA_DO_BLIP:
            p.save(); p.translate(so.x, so.y)
            desenhar_adereco(p, so.nome, lado / 26, so.estado); p.restore()
    if na_frente:
        _caixa(p, caixa)
    if projecao is not None:
        projecao(p)
    p.resetTransform()
    p.fillRect(QRectF(0, area[3] * esc, img.width(), 24), QColor(24, 27, 33))   # a barra cobre
    p.setPen(QColor(220, 224, 232)); p.setFont(QFont("Segoe UI", 10))
    if s.balao is not None:
        p.drawText(QRectF(10, 6, img.width() - 200, 60), Qt.AlignmentFlag.AlignLeft,
                   "".join(t for t, _ in s.balao.trechos))
    p.setPen(QColor(255, 220, 120)); p.setFont(QFont("Segoe UI", 9))
    p.drawText(QRectF(img.width() - 220, 6, 210, 16), Qt.AlignmentFlag.AlignRight, rotulo)
    p.end()
    return img


def solto(saida: str, nome: str, roteiro: str = "jogar", segundos: float = 6.0, lado: int = 64,
          fps: int = 15, esc: float = 0.5) -> None:
    """GIF de um objeto do inventário: tirado do menu no meio da tela e solto parado (cair),
    arremessado para a direita (jogar), solto e clicado 1,5 s depois (clicar) ou levado
    pelo cursor num vaivém por 5 s antes de soltar (empinar: a pipa na linha)."""
    from blip_desktop.comportamento import Comportamento
    from blip_desktop.falas import Banco, carregar_falas
    raiz = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    falas = carregar_falas(os.path.join(raiz, "falas_desktop.md"))
    area = (0, 0, 1920, 1040)
    comp = Comportamento(area, lado, Banco(falas, random.Random(1)), random.Random(1))
    comp.diretor.tick = lambda agora, ctx: None
    for _ in range(600):
        comp.tick(1 / 60, None)
    comp.locutor.calar()
    x, y = 1100.0, 520.0
    quadros_antes = []
    ident = comp.pegar_do_menu(nome, x, y)
    assert ident is not None, nome
    if roteiro == "empinar":
        x0, y = x, 900.0
        for i in range(300):
            x = x0 + 450 * math.sin(i / 60 * 0.9)
            comp.mover_solto(ident, x, y)
            s = comp.tick(1 / 60, None)
            if i % (60 // fps) == 0:
                quadros_antes.append(_pil(_quadro_tela(comp, s, lado, esc, f"{nome} empinar  {i / 60:5.1f}s")))
    if roteiro == "jogar":
        for i in range(8):
            x += 40
            comp.mover_solto(ident, x, y - i * 6)
            comp.tick(1 / 60, None)
    comp.soltar_solto(ident, x, y)
    quadros, t, clicou = [], 0.0, roteiro != "clicar"
    while t < segundos:
        for _ in range(60 // fps):
            s = comp.tick(1 / 60, None)
            t += 1 / 60
        if not clicou and t >= 1.5:
            o = comp.solto(ident)
            if o is not None:
                comp.apertar_solto(ident, o.x, o.y)
                comp.soltar_solto(ident, o.x, o.y)
            clicou = True
        quadros.append(_pil(_quadro_tela(comp, s, lado, esc, f"{nome} {roteiro}  {t:5.1f}s")))
    quadros = quadros_antes + quadros
    quadros[0].save(saida, save_all=True, append_images=quadros[1:], duration=int(1000 / fps), loop=0)


def entrada(saida: str, ident: str, semente: int = 1, lado: int = 64, fps: int = 15,
            esc: float = 0.5, limite: float = 20.0) -> None:
    """GIF da abertura do app com a entrada `ident` ("caixa": a caixa da abertura), da criação
    do Blip até 1 s depois de a entrada acabar (sem diretor: só a entrada)."""
    from blip_desktop.comportamento import Comportamento
    from blip_desktop.falas import Banco, carregar_falas
    raiz = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    falas = carregar_falas(os.path.join(raiz, "falas_desktop.md"))
    area = (0, 0, 1920, 1040)
    comp = Comportamento(area, lado, Banco(falas, random.Random(semente)), random.Random(semente))
    comp.diretor.tick = lambda agora, ctx: None
    cursor = (1300.0, 600.0)
    if ident == "caixa" and hasattr(comp, "abrir_caixa"):
        comp.abrir_caixa()
    else:
        comp.abrir(ident)
    quadros, t, depois = [], 0.0, None

    def ocupado() -> bool:
        return (comp.caixa is not None or comp._chegada is not None
                or comp.diretora.ativa is not None or comp.locutor.ativo)
    while t < limite and (depois is None or depois > 0):
        for _ in range(60 // fps):
            s = comp.tick(1 / 60, cursor)
            t += 1 / 60
        if not ocupado():
            depois = fps if depois is None else depois - 1
        quadros.append(_pil(_quadro_tela(comp, s, lado, esc, f"{ident}  {t:5.1f}s")))
    quadros[0].save(saida, save_all=True, append_images=quadros[1:], duration=int(1000 / fps), loop=0)


def primeira(saida: str, clique_s: float | None = None, semente: int = 1, lado: int = 64,
             fps: int = 10, esc: float = 0.5, limite: float = 40.0) -> None:
    """GIF da primeira vez: a caixa cai, abre com ele desligado dentro e, com `clique_s`, o
    clique nele nesse segundo; depois "Avançar" a cada 1,5 s e "Pronto" nas opções. Sem
    `clique_s`, vai até `limite` (o LED piscando devagar)."""
    from blip_desktop.comportamento import Comportamento
    from blip_desktop.falas import Banco, carregar_falas
    raiz = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    falas = carregar_falas(os.path.join(raiz, "falas_desktop.md"))
    area = (0, 0, 1920, 1040)
    comp = Comportamento(area, lado, Banco(falas, random.Random(semente)), random.Random(semente))
    comp.diretor.tick = lambda agora, ctx: None
    comp.iniciar_primeira_vez()
    desenhar_proj = _projecao_folha()
    quadros, t, depois, clicou, prox = [], 0.0, None, False, None
    while t < limite and (depois is None or depois > 0):
        for _ in range(60 // fps):
            s = comp.tick(1 / 60, None)
            t += 1 / 60
        p = comp.primeira
        if clique_s is not None and not clicou and t >= clique_s:
            clicou = True
            comp.ligar_blip()
        if p is not None and p.estado in ("apresentacao", "opcoes"):
            prox = t + 4.0 if prox is None else prox         # dá tempo de o texto aparecer
            if t >= prox:
                prox = t + 4.0
                p.avancar() if p.estado == "apresentacao" else p.pronto()
        if clicou and p is None and comp.diretora.ativa is None and not comp.locutor.ativo:
            depois = fps if depois is None else depois - 1
        rot = f"primeira {p.estado if p else 'feito'}  {t:5.1f}s"
        proj = None if desenhar_proj is None else (lambda pp, p=p: desenhar_proj(pp, comp, p, 1 / fps))
        quadros.append(_pil(_quadro_tela(comp, s, lado, esc, rot, proj)))
    quadros[0].save(saida, save_all=True, append_images=quadros[1:], duration=int(1000 / fps), loop=0)


def _projecao_folha():
    """O painel da primeira vez (janela_projecao), se já existir: desenha em coordenadas da tela."""
    try:
        from blip_desktop.janela_projecao import desenhar_na_tela
    except ImportError:
        return None
    return desenhar_na_tela


def _blip_com_balao(p, x: float, y: float, tela: QRect, completo, pensa: bool, ate: float,
                    sair_em: float | None = None, lado: int = 64, letras_desde_0: bool = False) -> None:
    """O Blip real com o canto do quadro em (x, y) e o balão de verdade (JanelaBalao sem
    aparecer na tela) depois de 'ate' segundos de fala; 'sair_em': começa a sair nesse segundo."""
    from blip_desktop.balao import JanelaBalao
    from blip_desktop.comportamento import Balao
    from blip_desktop.rosto import BASE_U, CAB_L, CAB_Y, CENTRO_X
    a = Animador(random.Random(2))
    a.definir_ja(Humor.NORMAL)
    for _ in range(40):
        q = a.passo(1 / 60)
    p.save(); p.translate(x, y); desenhar_blip(p, q, lado); p.restore()
    u = lado / 26
    cab = QRect(round(x + (CENTRO_X - CAB_L / 2) * u), round(y + CAB_Y * u),
                round(CAB_L * u), round((BASE_U - CAB_Y) * u))
    total = sum(len(t) for t, _ in completo)

    def balao(t: float) -> Balao:              # letra a letra (como o locutor) ou já inteira
        n = min(total, 1 + int(t / 0.036)) if letras_desde_0 else total
        vis, resto = [], n
        for texto, pz in completo:
            if resto > 0:
                vis.append((texto[:resto], pz))
            resto -= len(texto)
        return Balao(vis, pensa, 1, completo)

    j = JanelaBalao()
    j.setAttribute(Qt.WidgetAttribute.WA_DontShowOnScreen)
    t, passo = 0.0, 1 / 60
    j.mostrar(balao(0.0), cab, tela, 0.0)
    fim = ate if sair_em is None else sair_em
    while t < fim - 1e-9:
        d = min(passo, fim - t)
        t += d
        j.mostrar(balao(t), cab, tela, d)
    while sair_em is not None and t < ate - 1e-9:
        d = min(passo, ate - t)
        t += d
        j.esconder(d, ja=False)
    if j.isVisible():
        j.render(p, j.pos(), renderFlags=QWidget.RenderFlag.DrawChildren)


NOMES_FOLHA = {"nome": "Ana", "nomes": "Ana, Bia, Caio", "quantos": "3", "eu": "Duda"}


def _trechos_da_fala(fid: str) -> tuple[list[tuple[str, bool]], bool]:
    """A fala do falas_desktop.md como o balão mostra no fim: marcas tiradas, `|` vira pausa,
    `{nome}` e companhia com nomes de exemplo e `{a-b}` com o número do meio."""
    import re

    from blip_desktop.comportamento import PENSAMENTOS, _trechos
    from blip_desktop.fala import preparar
    from blip_desktop.falas import carregar_falas
    raiz = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    falas = {f.id: f for f in carregar_falas(os.path.join(raiz, "falas_desktop.md"))}
    if fid not in falas:
        raise SystemExit(f"fala não encontrada: {fid}")
    f = falas[fid]
    texto = re.sub(r"\{(\d+)-(\d+)\}", lambda m: str((int(m.group(1)) + int(m.group(2))) // 2), f.texto)
    texto = re.sub(r"\{(nome|nomes|quantos|eu)\}", lambda m: NOMES_FOLHA[m.group(1)], texto)
    prep = preparar(texto)
    return _trechos(prep.letras, prep.pensa), f.gatilho in PENSAMENTOS


def balao_falas(saida: str, ids: list[str]) -> None:
    """Uma coluna por fala: o balão inteiro acima do Blip de 64 px, no papel de parede escuro
    e numa janela clara (regra 6: conferir fala nova no tamanho de verdade)."""
    col, lin, topo = 300, 240, 30
    img = QImage(col * len(ids), topo + 2 * lin, QImage.Format.Format_ARGB32)
    img.fill(QColor(255, 255, 255))
    p = QPainter(img)
    p.setRenderHint(QPainter.RenderHint.Antialiasing)
    for i, fid in enumerate(ids):
        completo, pensa = _trechos_da_fala(fid)
        p.setPen(QColor(30, 34, 44)); p.setFont(QFont("Segoe UI", 9))
        p.drawText(QRectF(i * col, 4, col, 22), Qt.AlignmentFlag.AlignCenter, fid)
        for linha, escuro in enumerate((True, False)):
            r = QRectF(i * col, topo + linha * lin, col, lin)
            if escuro:
                g = QLinearGradient(r.topLeft(), r.bottomRight())
                g.setColorAt(0, QColor(36, 58, 98)); g.setColorAt(1, QColor(22, 30, 52))
                p.fillRect(r, g)
            else:
                p.fillRect(r, QColor(243, 244, 247))
            _blip_com_balao(p, r.x() + col / 2 - 32, r.y() + lin - 66, r.toRect(), completo, pensa, 3.0)
    p.end()
    img.save(saida)
    print(saida)


def balao(saida: str) -> None:
    """Folha do balão: em cima papel de parede escuro, embaixo janela clara, com o balão
    em todas as posições; depois as tiras de entrada e de saída."""
    fala = [("Quarenta abas abertas.\nVocê não vai ler nenhuma.", False)]
    mista = [("Não tenho emoções.\n", False), ("...foi bom, foi muito bom, foi bom demais.", True)]
    nuvem = [("será que pixel sonha?", False)]
    alta = [("Vista boa daqui.\nSua janela é minha agora.", False)]
    longa = [("Eu faço tudo que você pede.\nReclamando.\nMas faço.\nDevagar.", False)]
    col, lin, topo = 340, 230, 30
    cenas = [  # título, texto, pensamento, canto do quadro do Blip (relativo ao painel)
        ("fala em cima", fala, False, (col / 2 - 32, lin - 66)),
        ("fala com pensamento", mista, False, (col / 2 - 70, lin - 66)),
        ("nuvem de pensamento", nuvem, True, (col / 2 - 10, lin - 66)),
        ("embaixo (Blip no topo)", alta, False, (col / 2 + 40, 4)),
        ("ao lado (Blip no canto)", longa, False, (0, 74)),
    ]
    tira_w, tira_h = 280, 170
    tempos_entrada = (0.0, 0.03, 0.06, 0.1, 0.2, 0.4)
    tempos_saida = (0.0, 0.03, 0.06, 0.09, 0.12, 0.15)
    larg = max(col * len(cenas), tira_w * 6)
    alt = topo + 2 * lin + 2 * (24 + tira_h)
    img = QImage(larg, alt, QImage.Format.Format_ARGB32)
    img.fill(QColor(255, 255, 255))
    p = QPainter(img)
    p.setRenderHint(QPainter.RenderHint.Antialiasing)

    def fundo(r: QRectF, escuro: bool) -> None:
        if escuro:
            g = QLinearGradient(r.topLeft(), r.bottomRight())
            g.setColorAt(0, QColor(36, 58, 98)); g.setColorAt(1, QColor(22, 30, 52))
            p.fillRect(r, g)
            return
        p.fillRect(r, QColor(243, 244, 247))
        p.fillRect(QRectF(r.x() + 20, r.y() + 20, r.width() - 40, 10), QColor(220, 223, 230))
        for k in range(6):
            p.fillRect(QRectF(r.x() + 20, r.y() + 44 + k * 16, r.width() - 60 - (k * 37) % 90, 7),
                       QColor(226, 229, 235))

    def rotulo(x: float, y: float, w: float, texto: str) -> None:
        p.setPen(QColor(30, 34, 44)); p.setFont(QFont("Segoe UI", 9))
        p.drawText(QRectF(x, y, w, 22), Qt.AlignmentFlag.AlignCenter, texto)

    for i, (titulo, completo, pensa, (bx, by)) in enumerate(cenas):
        rotulo(i * col, 4, col, titulo)
        for linha, escuro in enumerate((True, False)):
            r = QRectF(i * col, topo + linha * lin, col, lin)
            fundo(r, escuro)
            _blip_com_balao(p, r.x() + bx, r.y() + by, r.toRect(),
                            completo, pensa, 1.0)
    for k, (titulo, tempos, sair) in enumerate((("entrada", tempos_entrada, False),
                                                ("saída", tempos_saida, True))):
        y0 = topo + 2 * lin + k * (24 + tira_h)
        for m, t in enumerate(tempos):
            rotulo(m * tira_w, y0 + 2, tira_w, f"{titulo} {t:.2f} s")
            r = QRectF(m * tira_w, y0 + 24, tira_w, tira_h)
            fundo(r, True)
            bx, by = r.x() + tira_w / 2 - 32, r.bottom() - 66
            if sair:
                _blip_com_balao(p, bx, by, r.toRect(), fala, False, 1.5 + t, sair_em=1.5)
            else:
                _blip_com_balao(p, bx, by, r.toRect(), fala, False, t, letras_desde_0=True)
    p.setPen(QColor(255, 255, 255))
    for i in range(1, len(cenas)):
        p.drawLine(i * col, topo, i * col, topo + 2 * lin)
    p.end()
    img.save(saida)


FUNDOS = (  # nome, cor (o "poluído" ganha retângulos coloridos por cima)
    ("branco", (255, 255, 255)),
    ("claro Win11", (220, 228, 240)),
    ("poluído", (128, 130, 134)),
    ("escuro", (32, 32, 32)),
    ("azul Win11", (0, 84, 166)),
)
FUNDOS_ITENS = (  # rótulo, humor, chapéu
    ("normal", Humor.NORMAL, ""), ("feliz", Humor.FELIZ, ""), ("triste", Humor.TRISTE, ""),
    ("bravo", Humor.BRAVO, ""), ("entediado", Humor.ENTEDIADO, ""),
    ("sonolento", Humor.SONOLENTO, ""), ("dormindo", Humor.DORMINDO, ""),
    ("gorro", Humor.NORMAL, "gorro_natal"), ("coroa", Humor.NORMAL, "coroa"),
    ("boné", Humor.NORMAL, "bone_cutuque"), ("festa", Humor.NORMAL, "cone_ano_novo"),
)


def _quadro_parado(h: Humor, chapeu: str = "", semente: int = 2, passos: int = 40):
    """O quadro de um humor depois de `passos` de 1/60 s (como a folha de caras)."""
    from dataclasses import replace
    a = Animador(random.Random(semente))
    a.definir_ja(h)
    for _ in range(passos):
        q = a.passo(1 / 60)
    return replace(q, chapeu=chapeu, antenas=0.0) if chapeu else q


def fundos(saida: str, escala: int = 1, lado: int = 64) -> None:
    """O Blip em 64 px reais sobre 5 papéis de parede; ESCALA 2 amplia sem suavizar."""
    cw, ch = 84, 96                     # célula em px reais: sobra em cima para chapéu e Z
    rot_w, rot_h = 90, 18               # coluna e linha dos rótulos (fora dos fundos)
    pinturas = QImage(len(FUNDOS_ITENS) * cw, len(FUNDOS) * ch, QImage.Format.Format_ARGB32)
    p = QPainter(pinturas)
    sorteio = random.Random(7)
    for lin, (_, cor) in enumerate(FUNDOS):
        r = QRectF(0, lin * ch, pinturas.width(), ch)
        p.fillRect(r, QColor(*cor))
        if lin == 2:                    # poluído: janelas e ícones de todas as cores
            p.save(); p.setClipRect(r)
            for _ in range(70):
                w, h = sorteio.uniform(8, 90), sorteio.uniform(6, 60)
                x, y = sorteio.uniform(-20, r.width()), r.y() + sorteio.uniform(-20, ch)
                p.fillRect(QRectF(x, y, w, h), QColor(*(sorteio.randrange(256) for _ in range(3))))
            p.restore()
        for col, (_, h, chapeu) in enumerate(FUNDOS_ITENS):
            p.save()
            p.translate(col * cw + (cw - lado) / 2, lin * ch + ch - lado - 4)
            desenhar_blip(p, _quadro_parado(h, chapeu), lado)
            p.restore()
    p.end()
    if escala != 1:
        pinturas = pinturas.scaled(pinturas.width() * escala, pinturas.height() * escala,
                                   Qt.AspectRatioMode.IgnoreAspectRatio,
                                   Qt.TransformationMode.FastTransformation)
    img = QImage(rot_w + pinturas.width(), rot_h + pinturas.height(), QImage.Format.Format_ARGB32)
    img.fill(QColor(60, 64, 72))
    p = QPainter(img)
    p.drawImage(rot_w, rot_h, pinturas)
    p.setPen(QColor(230, 232, 238)); p.setFont(QFont("Segoe UI", 8))
    for col, (nome, _, _) in enumerate(FUNDOS_ITENS):
        p.drawText(QRectF(rot_w + col * cw * escala, 0, cw * escala, rot_h),
                   Qt.AlignmentFlag.AlignCenter, nome)
    for lin, (nome, _) in enumerate(FUNDOS):
        p.drawText(QRectF(4, rot_h + lin * ch * escala, rot_w - 8, ch * escala),
                   Qt.AlignmentFlag.AlignVCenter | Qt.AlignmentFlag.AlignLeft, nome)
    p.end()
    img.save(saida)


def idle(saida: str, segundos: float = 8.0, lado: int = 64, semente: int = 5) -> None:
    """Blip parado em NORMAL: um quadro a cada 0,25 s numa tira e, embaixo, o `bob` e o
    `led` no tempo (a 60 q/s), para ver se o repouso tem ritmo de máquina."""
    a = Animador(random.Random(semente))
    a.definir_ja(Humor.NORMAL)
    passo, cada = 1 / 60, 15
    n = round(segundos / passo)
    amostras, quadros = [], []
    for i in range(1, n + 1):
        q = a.passo(passo)
        amostras.append((i * passo, q.bob, q.led, q.balanco[0]))
        if i % cada == 0:
            quadros.append((i * passo, q))
    col, cw, ch = 16, lado + 10, lado + 34
    lin = (len(quadros) + col - 1) // col
    gw, gh, margem = col * cw, 150, 40
    img = QImage(gw, lin * ch + 3 * (gh + 24), QImage.Format.Format_ARGB32)
    img.fill(FUNDO)
    p = QPainter(img)
    p.setRenderHint(QPainter.RenderHint.Antialiasing)
    p.setFont(QFont("Segoe UI", 8))
    for k, (t, q) in enumerate(quadros):
        x, y = (k % col) * cw, (k // col) * ch
        p.save(); p.translate(x + 5, y + 18); desenhar_blip(p, q, lado); p.restore()
        p.setPen(QColor(200, 205, 215))
        p.drawText(QRectF(x, y + ch - 14, cw, 12), Qt.AlignmentFlag.AlignCenter, f"{t:.2f}s")

    def grafico(y0: float, titulo: str, i: int, lo: float, hi: float, cor) -> None:
        r = QRectF(margem, y0 + 20, gw - margem - 10, gh)
        p.fillRect(r, QColor(24, 27, 33))
        p.setPen(QColor(200, 205, 215))
        p.drawText(QRectF(4, y0 + 2, gw, 16), Qt.AlignmentFlag.AlignLeft,
                   f"{titulo}  (min {min(s[i] for s in amostras):+.2f}  max {max(s[i] for s in amostras):+.2f})")
        p.drawText(QRectF(0, r.top() - 6, margem - 4, 12), Qt.AlignmentFlag.AlignRight, f"{hi:+.1f}")
        p.drawText(QRectF(0, r.bottom() - 6, margem - 4, 12), Qt.AlignmentFlag.AlignRight, f"{lo:+.1f}")
        p.setPen(QPen(QColor(60, 66, 78), 1))
        for s in range(1, int(segundos)):                      # grade de 1 s
            x = r.left() + r.width() * s / segundos
            p.drawLine(QPointF(x, r.top()), QPointF(x, r.bottom()))
        for t, _ in quadros:                                   # onde caem os quadros da tira
            x = r.left() + r.width() * t / segundos
            p.drawLine(QPointF(x, r.bottom() - 4), QPointF(x, r.bottom()))
        c = QPainterPath()
        for k, s in enumerate(amostras):
            pt = QPointF(r.left() + r.width() * s[0] / segundos,
                         r.bottom() - r.height() * (s[i] - lo) / (hi - lo))
            c.moveTo(pt) if k == 0 else c.lineTo(pt)
        p.setPen(QPen(QColor(*cor), 1.5)); p.setBrush(Qt.BrushStyle.NoBrush)
        p.drawPath(c)

    y0 = lin * ch
    grafico(y0, "bob (u)", 1, -1.5, 1.5, (120, 220, 255))
    grafico(y0 + gh + 24, "led (0–1)", 2, 0.0, 1.0, (255, 220, 120))
    grafico(y0 + 2 * (gh + 24), "balanço da antena esquerda (graus)", 3, -20.0, 20.0, (180, 240, 160))
    p.end()
    img.save(saida)


PECAS_FUNDOS = ((255, 255, 255), (32, 32, 32))


def _estado_solto(nome: str, lado: int) -> dict:
    """O estado de desenho do objeto solto e parado, como o app o mostra (quando há fábrica)."""
    from blip_desktop.aderecos import FABRICAS
    if nome == "livro":
        return {"aberto": False, "solto": True}
    if nome not in FABRICAS:
        return {"lado": 1}
    try:
        o = FABRICAS[nome][1](0.0, 0.0, lado / 26, 1, (0, 0, 1920, 1040))
        return dict(o.estado_desenho())
    except Exception:                    # a fábrica pede mais do que a folha sabe dar
        return {"lado": 1}


def _recorte(pintar, meio: int = 260) -> QImage:
    """Pinta numa imagem transparente com a origem no meio e devolve só a parte pintada."""
    from PIL import Image
    img = QImage(2 * meio, 2 * meio, QImage.Format.Format_ARGB32)
    img.fill(Qt.GlobalColor.transparent)
    p = QPainter(img)
    p.setRenderHint(QPainter.RenderHint.Antialiasing)
    p.translate(meio, meio)
    pintar(p)
    p.end()
    alfa = Image.frombuffer("RGBA", (img.width(), img.height()), img.constBits().tobytes(),
                            "raw", "BGRA", 0, 1).getchannel("A").point(lambda a: 255 if a > 8 else 0)
    caixa = alfa.getbbox()
    if caixa is None:
        return QImage(1, 1, QImage.Format.Format_ARGB32)
    x0, y0, x1, y1 = caixa
    return img.copy(QRect(x0, y0, x1 - x0, y1 - y0))


def _pecas_lista(lado: int):
    """(rótulo, imagem recortada, chapéu na cabeça) de cada chapéu e de cada adereço."""
    from blip_desktop.desenho_aderecos import TAMANHO
    from blip_desktop.desenho_chapeus import CAIXA
    u = lado / 26
    itens = []
    for ident in CAIXA:
        img = _recorte(lambda p, i=ident: desenhar_adereco(p, "chapeu", u, {"modelo": i}))
        itens.append((ident, img, ident))
    for nome in TAMANHO:
        img = _recorte(lambda p, n=nome: desenhar_adereco(p, n, u, _estado_solto(n, lado)))
        itens.append((nome, img, ""))
    return itens


def _icones_lista():
    """Os ícones como o inventário e a arara desenham (U_ICONE), mais o cabide."""
    from blip_desktop.desenho_aderecos import TAMANHO
    from blip_desktop.desenho_arara import desenhar_cabide
    from blip_desktop.desenho_chapeus import CAIXA
    from blip_desktop.inventario import U_ICONE
    itens = []
    for ident in CAIXA:
        itens.append((ident, _recorte(lambda p, i=ident: (p.scale(U_ICONE, U_ICONE),
                                                          desenhar_adereco(p, "chapeu", 1.0, {"modelo": i})))))
    for nome in TAMANHO:
        e = {"aberto": False, "solto": True} if nome == "livro" else {"lado": 1, "icone": True}
        itens.append((nome, _recorte(lambda p, n=nome, e=e: desenhar_adereco(p, n, U_ICONE, e))))
    itens.append(("cabide", _recorte(lambda p: desenhar_cabide(p, U_ICONE))))
    return itens


def pecas(saida: str, escala: int = 1, lado: int = 64, largura: int = 1180) -> None:
    """Todos os chapéus e adereços, cada um ao lado do Blip de 64 px reais, sobre branco e
    sobre (32,32,32); embaixo, os ícones do inventário e da arara. ESCALA 2 amplia sem suavizar."""
    from dataclasses import replace
    pecas_ = _pecas_lista(lado)
    icones = _icones_lista()
    rot_h, folga, alt_cel = 14, 10, 96
    # quebra em linhas: cada célula = Blip + peça
    cels, x, lin = [], 0, 0
    for rot, img, chapeu in pecas_:
        w = lado + 6 + img.width() + folga
        if x + w > largura:
            x, lin = 0, lin + 1
        cels.append((x, lin, rot, img, chapeu))
        x += w
    linhas = lin + 1
    banda = linhas * (alt_cel + rot_h)
    ic_cels, x, lin = [], 0, 0
    for rot, img in icones:
        w = max(img.width(), 56) + folga
        if x + w > largura:
            x, lin = 0, lin + 1
        ic_cels.append((x, lin, rot, img))
        x += w
    ic_alt = 70
    ic_banda = (lin + 1) * (ic_alt + rot_h)
    pint = QImage(largura, 2 * banda + 2 * ic_banda, QImage.Format.Format_ARGB32)
    p = QPainter(pint)
    p.setRenderHint(QPainter.RenderHint.Antialiasing)
    p.setFont(QFont("Segoe UI", 7))
    base_q = _quadro_parado(Humor.NORMAL)
    for k, cor in enumerate(PECAS_FUNDOS):
        y0 = k * banda
        p.fillRect(QRectF(0, y0, largura, banda), QColor(*cor))
        for x, lin, rot, img, chapeu in cels:
            chao = y0 + lin * (alt_cel + rot_h) + alt_cel - 2
            q = replace(base_q, chapeu=chapeu, antenas=0.0) if chapeu else base_q
            p.save(); p.translate(x, chao - lado); desenhar_blip(p, q, lado); p.restore()
            p.drawImage(QPointF(x + lado + 6, chao - img.height()), img)
            p.setPen(QColor(120, 124, 134))
            p.drawText(QRectF(x, chao + 1, lado + 6 + img.width(), rot_h - 2),
                       Qt.AlignmentFlag.AlignCenter, rot)
    for k, cor in enumerate(PECAS_FUNDOS):
        y0 = 2 * banda + k * ic_banda
        p.fillRect(QRectF(0, y0, largura, ic_banda), QColor(*cor))
        for x, lin, rot, img in ic_cels:
            meio = y0 + lin * (ic_alt + rot_h) + ic_alt / 2
            w = max(img.width(), 56)
            p.drawImage(QPointF(x + (w - img.width()) / 2, meio - img.height() / 2), img)
            p.setPen(QColor(120, 124, 134))
            p.drawText(QRectF(x, meio + ic_alt / 2, w, rot_h - 2), Qt.AlignmentFlag.AlignCenter, rot)
    p.end()
    if escala != 1:
        pint = pint.scaled(pint.width() * escala, pint.height() * escala,
                           Qt.AspectRatioMode.IgnoreAspectRatio, Qt.TransformationMode.FastTransformation)
    pint.save(saida)


def pulo(saida: str, lado: int = 64, fps: int = 30, semente: int = 5) -> None:
    """O pulinho (`pular()`) e depois 1 s de caminhada: um quadro a cada 1/fps s numa tira
    (com a linha do chão) e, embaixo, `sx`, `sy` e `bob` no tempo (a 60 q/s)."""
    a = Animador(random.Random(semente))
    a.definir_ja(Humor.NORMAL)
    for _ in range(60):                                 # assenta
        a.passo(1 / 60)
    passo = 1 / 60
    t_pulo, t_anda = 1.0, 1.0
    amostras, quadros = [], []
    a.pular()
    n = round((t_pulo + t_anda) / passo)
    for i in range(1, n + 1):
        t = i * passo
        andando = 1.0 if t > t_pulo else 0.0
        q = a.passo(passo, andando)
        amostras.append((t, q.rosto.sx, q.rosto.sy, q.bob))
        if i % (60 // fps) == 0:
            quadros.append((t, q))
    col, cw, ch = 30, lado + 6, lado + 40
    lin = (len(quadros) + col - 1) // col
    gw, gh, margem = col * cw, 130, 40
    img = QImage(gw, lin * ch + 3 * (gh + 24), QImage.Format.Format_ARGB32)
    img.fill(FUNDO)
    p = QPainter(img)
    p.setRenderHint(QPainter.RenderHint.Antialiasing)
    p.setFont(QFont("Segoe UI", 7))
    for k, (t, q) in enumerate(quadros):
        x, y = (k % col) * cw, (k // col) * ch
        chao = y + ch - 16
        p.fillRect(QRectF(x, y, cw, ch), QColor(44, 48, 58) if t > t_pulo else FUNDO)
        p.setPen(QPen(QColor(120, 220, 255, 140), 1))
        p.drawLine(QPointF(x, chao), QPointF(x + cw, chao))
        p.save(); p.translate(x + 3, chao - lado); desenhar_blip(p, q, lado); p.restore()
        p.setPen(QColor(200, 205, 215))
        p.drawText(QRectF(x, chao + 2, cw, 12), Qt.AlignmentFlag.AlignCenter, f"{t:.2f}")
    total = t_pulo + t_anda

    def grafico(y0: float, titulo: str, i: int, lo: float, hi: float, cor) -> None:
        r = QRectF(margem, y0 + 20, gw - margem - 10, gh)
        p.fillRect(r, QColor(24, 27, 33))
        p.setPen(QColor(200, 205, 215))
        p.drawText(QRectF(4, y0 + 2, gw, 16), Qt.AlignmentFlag.AlignLeft,
                   f"{titulo}  (min {min(s[i] for s in amostras):+.3f}  max {max(s[i] for s in amostras):+.3f})"
                   f"   pulo 0–{t_pulo:.0f} s, caminhada depois")
        p.drawText(QRectF(0, r.top() - 6, margem - 4, 12), Qt.AlignmentFlag.AlignRight, f"{hi:+.2f}")
        p.drawText(QRectF(0, r.bottom() - 6, margem - 4, 12), Qt.AlignmentFlag.AlignRight, f"{lo:+.2f}")
        p.setPen(QPen(QColor(60, 66, 78), 1))
        for s in range(1, int(total * 10)):                   # grade de 0,1 s
            x = r.left() + r.width() * s / (total * 10)
            p.drawLine(QPointF(x, r.top()), QPointF(x, r.bottom()))
        if lo < 1 < hi:                                        # a linha do 1 (escala neutra)
            yy = r.bottom() - r.height() * (1 - lo) / (hi - lo)
            p.setPen(QPen(QColor(110, 116, 130), 1))
            p.drawLine(QPointF(r.left(), yy), QPointF(r.right(), yy))
        c = QPainterPath()
        for k, s in enumerate(amostras):
            pt = QPointF(r.left() + r.width() * s[0] / total,
                         r.bottom() - r.height() * (s[i] - lo) / (hi - lo))
            c.moveTo(pt) if k == 0 else c.lineTo(pt)
        p.setPen(QPen(QColor(*cor), 1.5)); p.setBrush(Qt.BrushStyle.NoBrush)
        p.drawPath(c)

    y0 = lin * ch
    grafico(y0, "sx", 1, 0.84, 1.16, (255, 160, 120))
    grafico(y0 + gh + 24, "sy", 2, 0.84, 1.16, (180, 240, 160))
    grafico(y0 + 2 * (gh + 24), "bob (u; no gráfico, para cima = sobe)", 3, 1.5, -5.0, (120, 220, 255))
    p.end()
    img.save(saida)


def comparar(antes: str, depois: str, saida: str) -> None:
    """Duas folhas numa só: "antes" em cima, "depois" embaixo, com o rótulo de cada uma."""
    a, d = QImage(antes), QImage(depois)
    faixa = 22
    img = QImage(max(a.width(), d.width()), a.height() + d.height() + 2 * faixa,
                 QImage.Format.Format_ARGB32)
    img.fill(QColor(255, 255, 255))
    p = QPainter(img)
    p.setFont(QFont("Segoe UI", 10, QFont.Weight.Bold))
    for k, (rotulo, im) in enumerate((("ANTES", a), ("DEPOIS", d))):
        y = k * (a.height() + faixa)
        p.fillRect(QRectF(0, y, img.width(), faixa), QColor(30, 34, 44))
        p.setPen(QColor(255, 220, 120))
        p.drawText(QRectF(8, y, 300, faixa), Qt.AlignmentFlag.AlignVCenter, rotulo)
        p.drawImage(0, y + faixa, im)
    p.end()
    img.save(saida)


if __name__ == "__main__":
    _app = QApplication(sys.argv)
    if sys.argv[1] == "caras":
        caras(sys.argv[2])
    elif sys.argv[1] == "fundos":
        fundos(sys.argv[2], int(sys.argv[3]) if len(sys.argv) > 3 else 1,
               int(sys.argv[4]) if len(sys.argv) > 4 else 64)
    elif sys.argv[1] == "comparar":
        comparar(sys.argv[2], sys.argv[3], sys.argv[4])
    elif sys.argv[1] == "idle":
        idle(sys.argv[2])
    elif sys.argv[1] == "pecas":
        pecas(sys.argv[2], int(sys.argv[3]) if len(sys.argv) > 3 else 1)
    elif sys.argv[1] == "pulo":
        pulo(sys.argv[2])
    elif sys.argv[1] == "balao":
        resto = sys.argv[3:]
        if resto and resto[0] in ("escuro", "claro"):
            from blip_desktop.balao import definir_tema
            definir_tema(resto.pop(0))
        if resto:
            balao_falas(sys.argv[2], resto)
        else:
            balao(sys.argv[2])
    elif sys.argv[1] == "solto":
        solto(sys.argv[2], sys.argv[3], sys.argv[4] if len(sys.argv) > 4 else "jogar",
              float(sys.argv[5]) if len(sys.argv) > 5 else 6.0,
              esc=float(sys.argv[6]) if len(sys.argv) > 6 else 0.5)
    elif sys.argv[1] == "entrada":
        entrada(sys.argv[2], sys.argv[3], int(sys.argv[4]) if len(sys.argv) > 4 else 1)
    elif sys.argv[1] == "primeira":
        primeira(sys.argv[2], float(sys.argv[3]) if len(sys.argv) > 3 and sys.argv[3] != "-" else None,
                 int(sys.argv[4]) if len(sys.argv) > 4 else 1)
    elif sys.argv[1] == "cena":
        cena(sys.argv[2], sys.argv[3], int(sys.argv[4]) if len(sys.argv) > 4 else 1)
    elif sys.argv[1] == "tira":
        tira(sys.argv[2], sys.argv[3], float(sys.argv[4]), float(sys.argv[5]))
    else:
        gif(sys.argv[2], sys.argv[3] if len(sys.argv) > 3 else "troca")
