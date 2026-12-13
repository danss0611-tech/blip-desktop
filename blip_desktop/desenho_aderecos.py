"""Desenho dos adereços em Qt.

`desenhar_adereco(p, nome, u, estado)` desenha com a origem no ponto de pega
(a mão) ou, nos soltos, no centro. Medidas em u (u = lado / 26); passe u = 1
quando o pintor já estiver em u (dentro de `desenhar_blip`).

Chaves de `estado` (todas opcionais): t (tempo, s), escala (0..1, aparece e
some), alfa (0..1), lado (+1/-1, espelha), angulo (rad), pagina (0..1, folha
virando), aberto (livro), solto (livro: origem no centro), inclina (rad), varre (rad, inclinação da vassoura), po (0..1),
vapor (0..1), na_mao (posto pelo `desenhar_adereco` quando vai na mão dele: o livro aberto mostra a capa).
"""
from __future__ import annotations

import math
import random

from PySide6.QtCore import QPointF, QRectF, Qt
from PySide6.QtGui import QBrush, QColor, QPainter, QPainterPath, QPen, QPolygonF

from . import rabisco as _grade
from .aderecos import BALAO_R, BOLA_R
from .desenho_chapeus import CAIXA as _CAIXA_CHAPEU, desenhar_chapeu
from .desenho_estilo import (caneta, curva, detalhe, elipse, fio as _fio, lua, lw, peca, poligono, ret,
                             sombrear, unir)
from .estilo import BRILHO, PALETA, sombra
from .estilo import COR_CONTORNO as CONTORNO

COR_BOLA = PALETA["coral"]
COR_CANECA, COR_CAFE = PALETA["amarelo"], CONTORNO          # café: mais escuro que a paleta
ALCA_L = 0.7                 # a alça da caneca: o traço é a forma (contorno por baixo)
COR_VAPOR = sombra(PALETA["cinza_azulado"])   # médio: aparece no branco e no escuro
VAPOR_L = 0.5                # o fiapo de vapor: o traço é a forma
COR_CAPA, COR_PAPEL = sombra(PALETA["azul"]), PALETA["papel"]
COR_LINHA = sombra(COR_PAPEL)
COR_CABO, COR_PALHA, COR_PO = sombra(PALETA["papelao"]), PALETA["madeira"], PALETA["cinza_azulado"]
COR_AMARRA = PALETA["coral"]
CABO_L = 0.8                 # cabo da vassoura: o traço é a forma (contorno por baixo)
COR_ARO, COR_VIDRO = PALETA["cinza_azulado"], PALETA["ciano"]   # aro claro: lê no escuro
ARO_L, LUPA_CABO_L = 0.9, 1.0  # aro e cabo da lupa: largura da forma (o contorno vem por fora)
LUPA_BRILHO_L = 0.45          # o risco de brilho do vidro (o único da lupa)
COR_PAPEL_AVIAO, COR_DOBRA = PALETA["papel"], sombra(PALETA["papel"])
COR_PAO, COR_GERGELIM, COR_ALFACE = PALETA["papelao"], PALETA["papel"], PALETA["verde"]
COR_QUEIJO, COR_TOMATE = PALETA["amarelo"], PALETA["coral"]
COR_BALAO, COR_BALAO_MURCHO, COR_FIO = PALETA["rosa"], (178, 96, 122), PALETA["cinza_azulado"]
FIO_L = 0.3                  # barbante do balão e cauda da pipa: o traço é a forma (borda em `fio`)
COR_TABUA, COR_RODA, COR_EIXO = PALETA["turquesa"], PALETA["papel"], sombra(PALETA["cinza_azulado"])
COR_PIPA_A, COR_PIPA_B, COR_LACO = PALETA["amarelo"], PALETA["azul"], PALETA["rosa"]
COR_VARETA = sombra(PALETA["papelao"])
COR_PAPELAO = PALETA["papelao"]
COR_PAPELAO_DENTRO = sombra(sombra(COR_PAPELAO))       # o fundo da caixa aberta, mais escuro
COR_FITA = PALETA["madeira"]
COR_MADEIRA, COR_COPING = PALETA["madeira"], PALETA["cinza_azulado"]
SETA_CAIXA_L = 0.4           # as setas "este lado para cima" carimbadas: o traço é a forma
COR_CELULAR = sombra(sombra(PALETA["cinza_azulado"]))   # médio: lê no visor escuro e no branco
COR_TELA, COR_MENSAGEM = PALETA["ciano"], PALETA["papel"]
COR_TAMPA = PALETA["papel"]
COR_FOLHA, COR_PAUTA = PALETA["papel"], PALETA["cinza_azulado"]
COR_ENVELOPE, COR_ENVELOPE_ESC = PALETA["papel"], sombra(PALETA["papel"])
COR_ENVELOPE_DENTRO = sombra(PALETA["papelao"])
COR_SELO = PALETA["coral"]
PALETA_TINTA = tuple(PALETA[n] for n in ("rosa", "azul", "amarelo", "verde", "roxo"))
COR_QUADRICULA = PALETA["cinza_azulado"]
COR_COBERTOR, COR_LISTRA = PALETA["roxo"], PALETA["papel"]
COR_AVIAO_GIGANTE, COR_AVIAO_QUILHA = PALETA["papel"], sombra(PALETA["papel"])
COR_RELOGIO, COR_MOSTRADOR, COR_CARTAO_FAIXA = PALETA["azul"], PALETA["papel"], PALETA["coral"]
MAO_COBERTOR = (21.6, 21.0)        # a mão de fora (a direita), com a caneca
MAO_SKATE_CAFE = (22.4, 18.6)      # entrada de skate: a mão com o café (em u do Blip)
PES_SKATE = (13.0, 25.55)          # onde o skate vai nos pés (CENTRO_X, BASE_U + SKATE_DECK)
PIPA_GRANDE = 2.2                  # a pipa da entrada (ele desce pendurado: maior que o item)
QUADRICULA_U = 2.0           # o quadriculado do bloquinho (a 1 u, com linha de 1 px, virava cinza)
# papel de presente: (fundo, detalhe, fita e laço) — listras, bolinhas, estrelas, xadrez
ESTAMPAS = ((PALETA["coral"], PALETA["papel"], PALETA["amarelo"]),
            (PALETA["azul"], PALETA["papel"], PALETA["rosa"]),
            (sombra(PALETA["roxo"]), PALETA["amarelo"], PALETA["papel"]),
            (PALETA["verde"], sombra(PALETA["verde"]), PALETA["coral"]))
LISTRA_L = 0.7               # as listras do papel de presente: o traço é a forma
CONFETE = tuple(PALETA[n] for n in ("amarelo", "verde", "azul", "rosa", "roxo"))
ANEL_L = 0.4                 # o anel do "pá" do balão: o traço é a forma (borda em `fio`)


def _cor(rgb, alfa: float = 1.0) -> QColor:
    c = QColor(*rgb)
    c.setAlphaF(max(0.0, min(1.0, alfa)))
    return c


def _cheio(p: QPainter, rgb, alfa: float = 1.0) -> None:
    p.setPen(Qt.PenStyle.NoPen)
    p.setBrush(QBrush(_cor(rgb, alfa)))


def _contorno(p: QPainter, rgb, largura: float, alfa: float = 1.0) -> None:
    """Traço que é a própria forma (vapor, listra, seta carimbada), sem preenchimento."""
    p.setPen(QPen(_cor(rgb, alfa), largura, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap,
                  Qt.PenJoinStyle.RoundJoin))
    p.setBrush(Qt.BrushStyle.NoBrush)


_FIXAS: dict = {}


def _fixa(chave, montar):
    """Forma que não muda entre quadros (só a escala do pintor), montada uma vez: unir e
    subtrair caminhos é o que pesa. A `chave` tem que dizer tudo de que a forma depende."""
    forma = _FIXAS.get(chave)
    if forma is None:
        forma = _FIXAS[chave] = montar()
    return forma


# tamanho de cada um em relação ao desenho base (a bola tem o raio da física)
TAMANHO = {"bola": 1.0, "cafe": 1.45, "livro": 1.1, "vassoura": 1.15, "lupa": 1.1, "aviao": 1.4,
            "lanche": 1.35, "balao": 1.0, "skate": 1.0, "pipa": 1.0, "tinta": 1.0, "pista": 1.0,
            "celular": 1.0, "papel": 1.0, "carta": 1.0, "caixa": 1.0, "rabisco": 1.0, "embrulho": 1.0,
            "ponto": 1.2, "cartao": 1.0}


# Ponto de pega: onde a mão encosta, em coordenadas do desenho base (antes do TAMANHO). Na mão,
# esse ponto vai para o centro da mão (o giro e o pop são em volta dele). Quase todos foram
# desenhados com a origem na pega (a alça da caneca, a ponta do lanche e do cabo da lupa, o cabo
# da vassoura, o meio do avião, a base do celular); o livro tem uma pega para cada mão (as
# laterais, perto de baixo) e a bola vai na palma (pega por baixo: a mão não a esconde).
PEGA: dict[str, tuple[tuple[float, float], ...]] = {
    "cafe": ((0.0, 0.0),), "lanche": ((0.0, 0.0),), "lupa": ((0.0, 0.0),), "vassoura": ((0.0, 0.0),),
    "aviao": ((0.0, 0.0),), "celular": ((0.0, 0.0),), "tinta": ((0.0, 0.0),), "cartao": ((0.0, 0.0),),
    "livro": ((-5.8, -2.36), (5.8, -2.36)),
    "bola": ((0.0, 0.75 * BOLA_R),),
    "cobertor": (MAO_COBERTOR,),   # desenhado no corpo (em u do Blip): a pega é a mão de fora
}


def pega(nome: str) -> tuple[float, float]:
    """O ponto que vai no centro da mão (com duas pegas, o meio delas, que vai no meio das mãos)."""
    pts = PEGA.get(nome, ((0.0, 0.0),))
    return sum(x for x, _ in pts) / len(pts), sum(y for _, y in pts) / len(pts)


def caixa(nome: str) -> float:
    """Meia largura (em u) do quadrado que cabe o adereço solto, com folga."""
    return {"bola": BOLA_R + 1.0, "aviao": 5.0 * TAMANHO["aviao"], "livro": 9.0,
            "balao": 10.5, "skate": 9.5, "pipa": 13.5, "tinta": 5.0, "pista": 33.0,
            "chapeu": 10.0, "papel": 6.5, "carta": 7.5, "caixa": 9.5, "rabisco": 6.5, "embrulho": 6.5,
            "ponto": 9.5, "aviao_gigante": 46.0}.get(nome, 6.0)


def desenhar_na_mao(p: QPainter, nome: str, estado: dict | None, ponto) -> None:
    """O adereço segurado, com o pintor em u (dentro do `desenhar_blip`): `ponto` é o centro
    da mão (ou o meio das duas)."""
    p.translate(QPointF(*ponto))
    desenhar_adereco(p, nome, 1.0, estado, na_mao=True)


def desenhar_adereco(p: QPainter, nome: str, u: float, estado: dict | None = None,
                     na_mao: bool = False) -> None:
    e = estado or {}
    esc = max(0.0, min(1.2, e.get("escala", 1.0)))
    alfa = max(0.0, min(1.0, e.get("alfa", 1.0)))
    if esc <= 0.01 or alfa <= 0.01:
        return
    f = _DESENHOS.get(nome)
    if f is None:
        return
    p.save()
    p.setRenderHint(QPainter.RenderHint.Antialiasing, True)
    p.setOpacity(p.opacity() * alfa)
    t = esc * TAMANHO.get(nome, 1.0)
    p.scale(u * t * (-1 if e.get("lado", 1) < 0 else 1), u * t)
    p.rotate(math.degrees(e.get("inclina", 0.0)))
    if na_mao:
        gx, gy = pega(nome)
        p.translate(-gx, -gy)
        e = {**e, "na_mao": True}            # o desenho sabe que está na mão dele (o livro lido)
    f(p, e)
    p.restore()


# ------------------------------------------------------------------ cada um
def _bola(p: QPainter, e: dict) -> None:
    # bola de borracha: duas costuras curvas que giram com ela (a faixa reta lia como "proibido");
    # a luz e a sombra não giram
    r = BOLA_R
    bola = elipse(0, 0, r)
    peca(p, bola, COR_BOLA, _fixa("bola", lambda: lua(bola, 0.22 * r, 0.22 * r)))
    p.save()
    p.rotate(math.degrees(e.get("angulo", 0.0)))
    costuras = QPainterPath()                    # claras e perto da borda (escuras no meio = basquete)
    for lado in (-1, 1):
        costuras.moveTo(lado * 0.8 * r, -r)
        costuras.quadTo(lado * 0.4 * r, 0, lado * 0.8 * r, r)
    detalhe(p, costuras, bola, PALETA["papel"])
    p.restore()
    _cheio(p, BRILHO)
    p.drawEllipse(QPointF(-r * 0.42, -r * 0.45), 0.6, 0.5)


def _cafe(p: QPainter, e: dict) -> None:
    # pega na alça: o corpo da caneca fica à esquerda do ponto de pega
    w, h = 4.4, 4.8
    x0, y0 = -w - 1.2, -h / 2
    alca = QPainterPath()                                        # alça: anel com contorno
    alca.addEllipse(QRectF(-2.0 + ALCA_L / 2, -1.6 + ALCA_L / 2, 2.4 - ALCA_L, 3.2 - ALCA_L))
    p.setBrush(Qt.BrushStyle.NoBrush)
    p.setPen(caneta(CONTORNO, ALCA_L + 2 * lw(p)))
    p.drawPath(alca)
    p.setPen(caneta(COR_CANECA, ALCA_L))
    p.drawPath(alca)
    caneca = ret(x0, y0, w, h, 0.9)
    peca(p, caneca, COR_CANECA, _fixa("caneca", lambda: lua(caneca, 1.1, 0.0)))
    peca(p, ret(x0 + 0.45, y0 + 0.4, w - 0.9, 0.9, 0.4), COR_CAFE, contorno=False)
    vapor = e.get("vapor", 1.0)
    if vapor <= 0.01:
        return
    t = e.get("t", 0.0)
    for i in range(3):
        f = math.fmod(t / 1.6 + i / 3.0, 1.0)
        a = (f / 0.2 if f < 0.2 else 1 - (f - 0.2) / 0.8) * 0.75 * vapor
        cx = x0 + w / 2 + (i - 1) * 1.2
        ytopo = y0 - 0.6 - 4.0 * f
        _contorno(p, COR_VAPOR, VAPOR_L, min(1.0, a * 1.2))
        c = QPainterPath(QPointF(cx, ytopo + 1.6))
        c.cubicTo(QPointF(cx + 0.7 * math.sin(t * 3 + i), ytopo + 1.0),
                  QPointF(cx - 0.7 * math.sin(t * 3 + i), ytopo + 0.5), QPointF(cx, ytopo))
        p.drawPath(c)


def _lanche(p: QPainter, e: dict) -> None:
    # sanduíche visto de lado, pego pela ponta direita (como a caneca): pão, queijo, tomate,
    # alface e a cúpula com gergelim
    w, h = 5.4, 4.4
    x0, y0 = -w - 0.5, -h / 2
    baixo = ret(x0 + 0.1, y0 + h - 1.1, w - 0.2, 1.1, 0.5)                          # pão de baixo
    queijo = ret(x0 - 0.2, y0 + h - 1.7, w + 0.4, 0.65)
    tomate = ret(x0 + 0.2, y0 + h - 2.45, w - 0.4, 0.8, 0.35)
    alface = QPainterPath(QPointF(x0 - 0.3, y0 + h - 2.4))
    n = 6
    for i in range(n):
        xa = x0 - 0.3 + (w + 0.6) * (i + 0.5) / n
        xb = x0 - 0.3 + (w + 0.6) * (i + 1) / n
        alface.quadTo(QPointF(xa, y0 + h - 3.3 + (0.35 if i % 2 else -0.05)), QPointF(xb, y0 + h - 2.4))
    alface.closeSubpath()
    topo = QPainterPath()
    topo.moveTo(x0, y0 + 1.7)
    topo.cubicTo(QPointF(x0, y0 - 0.5), QPointF(x0 + w, y0 - 0.5), QPointF(x0 + w, y0 + 1.7))
    topo.closeSubpath()
    # um contorno só, na silhueta do lanche: com linha em cada camada ele virava só contorno
    silhueta, sombra_baixo, sombra_topo = _fixa("lanche", lambda: (
        unir(baixo, queijo, tomate, alface, topo), lua(baixo, 0.0, 0.4), lua(topo, 1.0, 0.5)))
    peca(p, silhueta, COR_PAO)
    peca(p, baixo, COR_PAO, sombra_baixo, contorno=False)
    peca(p, queijo, COR_QUEIJO, contorno=False)
    peca(p, tomate, COR_TOMATE, contorno=False)
    peca(p, alface, COR_ALFACE, contorno=False)
    peca(p, topo, COR_PAO, sombra_topo, contorno=False)
    _cheio(p, COR_GERGELIM)                     # gergelim: três, compridos como o mínimo do guia
    for gx, gy in ((0.3, 0.75), (0.52, 0.45), (0.7, 0.85)):
        p.drawEllipse(QPointF(x0 + w * gx, y0 + gy), 0.6, 0.28)


def _livro(p: QPainter, e: dict) -> None:
    # pega no meio da borda de baixo; aberto, visto um pouco de cima
    w, h = 13.0, 5.6
    if e.get("solto"):                      # solto: a origem é o centro da caixa, não a borda de baixo
        p.translate(0, 2.8 if not e.get("aberto", True) else 2.7)
    if not e.get("aberto", True):
        capa = ret(-4.0, -h, 8.0, h, 0.6)
        peca(p, capa, COR_CAPA, _fixa("livro", lambda: lua(capa, 0.0, 0.9)))
        peca(p, ret(3.2, -h + 0.5, 0.5, h - 1.0), COR_PAPEL, contorno=False)   # as folhas de lado
        return
    if e.get("na_mao"):                     # ele lendo: as páginas são para ele, a capa para a tela
        _livro_verso(p, w, h, e.get("pagina", 0.0))
        return
    peca(p, ret(-w / 2 - 0.4, -h - 0.2, w + 0.8, h + 0.6, 0.6), COR_CAPA)
    for s in (-1, 1):
        x = -w / 2 if s < 0 else 0.0
        caminho = QPainterPath(QPointF(x, -h + 0.4))
        caminho.quadTo(QPointF(x + w / 4, -h - 0.4), QPointF(x + w / 2, -h + 0.4))
        caminho.lineTo(QPointF(x + w / 2, 0))
        caminho.quadTo(QPointF(x + w / 4, -0.6), QPointF(x, 0))
        caminho.closeSubpath()
        peca(p, caminho, COR_PAPEL)
        linhas = QPainterPath()
        for i in range(4):
            yl = -h + 1.5 + i * 1.0
            linhas.moveTo(x + 0.9, yl)
            linhas.lineTo(x + w / 2 - 0.9 - (1.2 if i == 3 else 0), yl)
        detalhe(p, linhas, caminho, COR_LINHA)
    pag = e.get("pagina", 0.0)
    if 0.0 < pag < 1.0:
        larg = math.cos(math.pi * pag) * w / 2        # folha virando: direita -> esquerda
        sobe = math.sin(math.pi * pag) * 1.2
        peca(p, poligono((0, -h + 0.4), (larg, -h + 0.4 - sobe), (larg, -sobe * 0.6), (0, 0)), COR_PAPEL)


def _livro_verso(p: QPainter, w: float, h: float, pag: float) -> None:
    """O livro aberto visto por fora (na mão dele, que lê): as duas metades da capa, a da
    direita no tom de sombra (luz da esquerda), a lombada no meio e, por cima da capa, a borda
    das folhas num V raso. A página virando (da direita dele, à esquerda da tela, para a
    esquerda dele) aparece por cima da capa, em pé no meio da virada."""
    for s in (-1, 1):                       # a borda das folhas, atrás da capa
        fora = s * (w / 2 - 0.3)
        peca(p, poligono((s * 0.4, -h + 0.6), (s * 0.4, -h - 0.6), (fora, -h - 1.3), (fora, -h + 0.6)),
             COR_PAPEL)
    if 0.0 < pag < 1.0:
        larg = -math.cos(math.pi * pag) * (w / 2 - 0.8)
        topo = -h - 1.0 - 1.8 * math.sin(math.pi * pag)
        peca(p, poligono((-0.6, -h + 0.4), (0.6, -h + 0.4), (larg + 0.6, topo), (larg - 0.6, topo)),
             COR_PAPEL)
    capa = ret(-w / 2 - 0.4, -h - 0.2, w + 0.8, h + 0.6, 0.6)
    peca(p, capa, COR_CAPA, ret(0.0, -h - 1.0, w, h + 2.0))
    peca(p, ret(-0.8, -h - 0.2, 1.6, h + 0.6, 0.6), COR_CAPA)     # a lombada


def _vassoura(p: QPainter, e: dict) -> None:
    p.save()
    p.rotate(math.degrees(e.get("varre", 0.0)))
    topo, base = QPointF(2.2, -7.5), QPointF(-2.6, 5.2)
    for rgb, largura in ((CONTORNO, CABO_L + 2 * lw(p)), (COR_CABO, CABO_L)):   # contorno por baixo
        p.setPen(caneta(rgb, largura))
        p.drawLine(topo, base)
    p.translate(base)
    p.rotate(-20)
    palha = poligono((-1.0, -0.3), (1.0, -0.3), (2.4, 3.2), (-2.4, 3.2))
    peca(p, palha, COR_PALHA, poligono((0.4, -0.3), (1.0, -0.3), (2.4, 3.2), (1.0, 3.2)))
    fios = QPainterPath()
    for i in range(-2, 3):
        fios.moveTo(i * 0.35, 0.3)
        fios.lineTo(i * 0.9, 3.0)
    detalhe(p, fios, palha, sombra(COR_PALHA))
    peca(p, ret(-1.1, -0.6, 2.2, 0.6), COR_AMARRA)
    p.restore()
    po = e.get("po", 0.0)
    if po > 0.01:
        t = e.get("t", 0.0)
        for i in range(6):
            f = math.fmod(t * 1.4 + i / 6.0, 1.0)
            x = -3.5 + (i - 2.5) * 1.1 - 2.5 * f
            y = 8.2 - 3.0 * f + 0.4 * math.sin(i * 2.1 + t * 5)
            _cheio(p, COR_PO, po * (1 - f) * 0.8)
            p.drawEllipse(QPointF(x, y), 0.6 + 0.4 * f, 0.6 + 0.4 * f)     # DETALHE_MIN de diâmetro


def _lupa(p: QPainter, e: dict) -> None:
    dx, dy = e.get("lente", (-5.6 / 1.1, -5.8 / 1.1))
    r = 5.2
    d = math.hypot(dx, dy) or 1.0
    borda = QPointF(dx - dx / d * r, dy - dy / d * r)
    for rgb, largura in ((CONTORNO, LUPA_CABO_L + 2 * lw(p)), (COR_CABO, LUPA_CABO_L)):   # cabo
        p.setPen(caneta(rgb, largura))
        p.drawLine(QPointF(0.6, 0.6), borda)
    _cheio(p, COR_VIDRO, 0.2)
    p.drawEllipse(QPointF(dx, dy), r, r)
    aro = QPainterPath()                         # anel: contorno escuro por fora e por dentro
    aro.addEllipse(QPointF(dx, dy), r + ARO_L / 2, r + ARO_L / 2)
    aro.addEllipse(QPointF(dx, dy), r - ARO_L / 2, r - ARO_L / 2)
    peca(p, aro, COR_ARO)
    p.setBrush(Qt.BrushStyle.NoBrush)
    p.setPen(caneta(BRILHO, LUPA_BRILHO_L, 0.85))
    p.drawArc(QRectF(dx - r + 1.2, dy - r + 1.2, 2 * r - 2.4, 2 * r - 2.4), 105 * 16, 55 * 16)


def _aviao(p: QPainter, e: dict) -> None:
    p.save()
    p.rotate(math.degrees(e.get("angulo", 0.0)))
    nariz, cauda_alta, cauda_baixa = QPointF(3.8, 0.3), QPointF(-3.6, -1.9), QPointF(-3.2, 0.5)
    peca(p, poligono(nariz, (-2.8, 0.5), (-2.4, 1.7)), COR_DOBRA)                   # quilha: na sombra
    asa = poligono(nariz, cauda_alta, cauda_baixa)
    peca(p, asa, COR_PAPEL_AVIAO)                                                  # asa
    dobra = QPainterPath(nariz)
    dobra.lineTo(-3.4, -0.7)
    detalhe(p, dobra, asa, COR_DOBRA)
    p.restore()


def _mistura(a, b, f: float):
    return tuple(round(x + (y - x) * f) for x, y in zip(a, b))


def _balao(p: QPainter, e: dict) -> None:
    # origem no centro do corpo; o barbante desce do nó (no ícone, curto e o corpo mais alto)
    t = e.get("t", 0.0)
    icone = e.get("icone", False)
    if icone:
        p.translate(0, -1.2)
        p.scale(0.8, 0.8)
    est = e.get("estouro")
    if est is not None:
        _confete(p, est)
        return
    m = e.get("murcho", 0.0)
    r = BALAO_R * (1.0 - 0.25 * m)
    rx, ry = r * (1.0 - 0.08 * m), r * (1.15 - 0.2 * m)
    # barbante
    fio = e.get("fio", 0.0)
    comp = 2.4 if icone else 5.0
    no_chao = e.get("no_chao", False)
    ini = QPointF(0, ry + 0.7)
    if no_chao:                       # murcho no chão: o barbante deita de lado
        fim = QPointF(comp * 0.9, ry + 0.9)
        meio = QPointF(comp * 0.45, ry + 0.4)
    else:
        onda = 0.5 * math.sin(t * 3.1)
        fim = QPointF(fio * comp * 0.8 + onda * 0.4, ry + 0.7 + comp)
        meio = QPointF(fio * comp * 0.2 - onda, ry + 0.7 + comp * 0.5)
    c = QPainterPath(ini)
    c.quadTo(meio, fim)
    _fio(p, c, COR_FIO, FIO_L)
    # nó
    cor = _mistura(COR_BALAO, COR_BALAO_MURCHO, m)
    peca(p, poligono((-0.6, ry + 0.8), (0.6, ry + 0.8), (0, ry - 0.2)), cor)
    # corpo
    corpo = QPainterPath()
    corpo.moveTo(0, ry)
    corpo.cubicTo(QPointF(-rx * 1.25, ry * 0.55), QPointF(-rx * 1.1, -ry), QPointF(0, -ry))
    corpo.cubicTo(QPointF(rx * 1.1, -ry), QPointF(rx * 1.25, ry * 0.55), QPointF(0, ry))
    sombra_corpo = (_fixa("balao", lambda: lua(corpo, 0.3 * rx, 0.25 * ry)) if m == 0
                    else lua(corpo, 0.3 * rx, 0.25 * ry))         # murchando: muda a cada quadro
    peca(p, corpo, cor, sombra_corpo)
    _cheio(p, BRILHO, 1.0 - 0.6 * m)                     # o ponto de brilho (látex)
    p.drawEllipse(QPointF(-rx * 0.42, -ry * 0.48), rx * 0.18, ry * 0.24)


def _skate(p: QPainter, e: dict) -> None:
    # origem no meio da tábua; as rodinhas tocam o chão 1,6 u abaixo
    giro, flip = e.get("giro"), e.get("flip")
    if giro is not None:                       # bateu na parede: uma volta em torno do eixo de pé
        p.scale(max(0.08, abs(math.cos(math.pi * 2 * giro))) * (1 if math.cos(math.pi * 2 * giro) >= 0 else -1), 1)
    if flip is not None:                       # kickflip: gira no eixo comprido
        c = math.cos(math.pi * 2 * flip)
        p.scale(1, c if abs(c) > 0.08 else math.copysign(0.08, c))
    from .aderecos import SKATE_MEIO
    f = SKATE_MEIO / 5.5                       # comprimento: o desenho original tinha meio 5,5 u
    rodas = e.get("rodas", 0.0)
    for wx in (-3.6 * f, 3.6 * f):
        peca(p, ret(wx - 0.9, 0.1, 1.8, 0.45), COR_EIXO)                # eixo
        roda = elipse(wx, 0.9, 0.7)
        peca(p, roda, COR_RODA)
        raio = QPainterPath(QPointF(wx, 0.9))                           # o raio mostra a roda girando
        raio.lineTo(wx + 0.55 * math.cos(rodas), 0.9 + 0.55 * math.sin(rodas))
        detalhe(p, raio)
    m = 4.6 * f                                # fim da parte reta; os bicos têm o tamanho de antes
    tabua = QPainterPath(QPointF(-m, -0.55))
    tabua.lineTo(QPointF(m, -0.55))
    tabua.quadTo(QPointF(m + 0.8, -0.55), QPointF(m + 1.0, -1.3))       # bico levantado
    tabua.lineTo(QPointF(m + 1.3, -1.15))
    tabua.quadTo(QPointF(m + 1.0, 0.15), QPointF(m, 0.15))
    tabua.lineTo(QPointF(-m, 0.15))
    tabua.quadTo(QPointF(-m - 1.0, 0.15), QPointF(-m - 1.3, -1.15))     # rabeta
    tabua.lineTo(QPointF(-m - 1.0, -1.3))
    tabua.quadTo(QPointF(-m - 0.8, -0.55), QPointF(-m, -0.55))
    peca(p, tabua, COR_TABUA, _fixa("skate", lambda: lua(tabua, 0.0, 0.3)))
    lixa = QPainterPath(QPointF(-m + 0.2, -0.45))                       # a lixa em cima
    lixa.lineTo(m - 0.2, -0.45)
    detalhe(p, lixa)


def _pipa(p: QPainter, e: dict) -> None:
    # origem no meio do losango; a cauda vem em u relativos ao centro, sem a inclinação
    from .aderecos import CAUDA_SEG, PIPA_ALTO, PIPA_LARGO
    inclina = e.get("inclina", 0.0)
    cauda = e.get("cauda")
    if cauda is None or e.get("icone"):
        t = e.get("t", 0.0)
        cauda = tuple((0.5 * math.sin(t * 3 + i), PIPA_ALTO + CAUDA_SEG * (i + 1) * 0.6)
                      for i in range(3 if e.get("icone") else 6))
    p.save()
    p.rotate(-math.degrees(inclina))
    c, s_ = math.cos(inclina), math.sin(inclina)
    ini = QPointF(-s_ * PIPA_ALTO, c * PIPA_ALTO)
    linha = QPainterPath(ini)
    for dx, dy in cauda:
        linha.lineTo(QPointF(dx, dy))
    _fio(p, linha, COR_FIO, FIO_L)
    for i, (dx, dy) in enumerate(cauda):
        if i % 2 == 0:                         # lacinhos: só a cor (com contorno pesavam na cauda)
            laco = _fixa("laco", lambda: unir(poligono((0, 0), (-0.8, -0.45), (-0.8, 0.45)),
                                              poligono((0, 0), (0.8, -0.45), (0.8, 0.45))))
            laco = laco.translated(dx, dy)
            peca(p, laco, COR_LACO, contorno=False)
    p.restore()
    topo, dir_, base, esq = (QPointF(0, -PIPA_ALTO), QPointF(PIPA_LARGO, -0.6), QPointF(0, PIPA_ALTO),
                             QPointF(-PIPA_LARGO, -0.6))
    pipa = poligono(topo, dir_, base, esq)
    peca(p, pipa, COR_PIPA_A)                                   # contorno por fora do losango todo
    p.setPen(Qt.PenStyle.NoPen)
    p.setBrush(_cor(COR_PIPA_B))
    p.drawPath(poligono(topo, base, esq))
    varetas = QPainterPath(topo)
    varetas.lineTo(base)
    varetas.moveTo(esq)
    varetas.lineTo(dir_)
    detalhe(p, varetas, rgb=COR_VARETA)


def _tinta(p: QPainter, e: dict) -> None:
    # bolota de tinta com tampinha; origem no centro
    if e.get("estourou"):
        return
    from .aderecos import TINTA_R
    r = TINTA_R * 0.9
    cor = PALETA_TINTA[int(e.get("cor", 0)) % len(PALETA_TINTA)]

    def montar():
        gota = QPainterPath(QPointF(r * 0.45, r * 0.55))
        gota.quadTo(QPointF(r * 0.6, r * 1.15), QPointF(r * 0.5, r * 1.25))
        gota.quadTo(QPointF(r * 0.3, r * 1.1), QPointF(r * 0.45, r * 0.55))
        bolota = unir(elipse(0, 0.2, r), gota)              # a gota escorrendo: um contorno só
        return bolota, lua(bolota, 0.3 * r, 0.3 * r)
    bolota, sombra_bolota = _fixa(("tinta", r), montar)
    peca(p, bolota, cor, sombra_bolota)
    peca(p, ret(-0.9, -r - 0.6, 1.8, 1.1, 0.3), COR_TAMPA)          # tampinha
    _cheio(p, BRILHO)
    p.drawEllipse(QPointF(-r * 0.4, -r * 0.3), 0.55, 0.4)


def desenhar_mancha(p: QPainter, raio_px: float, cor: int, semente: int) -> None:
    """Mancha de tinta com a origem no centro, em pixels: um borrão irregular e gotas em volta.
    A mesma semente dá sempre a mesma forma."""
    rng = random.Random(semente)
    rgb = PALETA_TINTA[int(cor) % len(PALETA_TINTA)]
    r = float(raio_px)
    p.save()
    p.setRenderHint(QPainter.RenderHint.Antialiasing, True)
    n = 14
    pts = []
    for i in range(n):
        a = 2 * math.pi * i / n + rng.uniform(-0.12, 0.12)
        d = r * rng.uniform(0.5, 0.72)
        pts.append(QPointF(math.cos(a) * d, math.sin(a) * d * 0.85))
    meio = [QPointF((pts[i].x() + pts[(i + 1) % n].x()) / 2, (pts[i].y() + pts[(i + 1) % n].y()) / 2)
            for i in range(n)]
    corpo = QPainterPath(meio[-1])
    for i in range(n):
        corpo.quadTo(pts[i], meio[i])
    _cheio(p, rgb, 0.92)
    p.drawPath(corpo)
    for _ in range(rng.randint(5, 8)):                     # gotas
        a = rng.uniform(0, 2 * math.pi)
        d = r * rng.uniform(0.72, 0.98)
        g = r * rng.uniform(0.04, 0.11)
        p.drawEllipse(QPointF(math.cos(a) * d, math.sin(a) * d * 0.85), g, g)
    for _ in range(2):                                     # respingos compridos
        a = rng.uniform(0, 2 * math.pi)
        p.save()
        p.rotate(math.degrees(a))
        p.drawEllipse(QPointF(r * 0.7, 0), r * 0.16, r * 0.05)
        p.restore()
    _cheio(p, (255, 255, 255), 0.22)
    p.drawEllipse(QPointF(-r * 0.2, -r * 0.18), r * 0.16, r * 0.1)
    p.restore()


def _confete(p: QPainter, f: float) -> None:
    a = max(0.0, 1.0 - f)
    for i in range(14):
        ang = i * 2.399 + 0.3
        d = 1.5 + 7.0 * (1 - (1 - f) ** 2) * (0.6 + 0.4 * ((i * 37) % 10) / 10)
        x, y = math.cos(ang) * d, math.sin(ang) * d + 3.0 * f * f
        p.save()
        p.translate(x, y)
        p.rotate(math.degrees(ang + f * 6.0 * (1 if i % 2 else -1)))
        _cheio(p, CONFETE[i % len(CONFETE)], a)
        p.drawRect(QRectF(-0.45, -0.22, 0.9, 0.44))
        p.restore()
    if f < 0.35:                      # o "pá": um anel que abre
        rr = 2.0 + 10.0 * f
        _fio(p, elipse(0, 0, rr), PALETA["papel"], ANEL_L, (0.35 - f) / 0.35 * 0.8)


def _celular(p: QPainter, e: dict) -> None:
    # origem na mão; o aparelho de pé, um pouco acima, a tela virada para ele
    p.save()
    p.rotate(-12)
    corpo = ret(-1.6, -5.4, 3.2, 5.8, 0.6)
    peca(p, corpo, COR_CELULAR, _fixa("celular", lambda: lua(corpo, 0.6, 0.0)))
    brilho = 0.75 + 0.25 * math.sin(e.get("t", 0.0) * 9.0)
    peca(p, ret(-1.2, -4.9, 2.4, 4.6, 0.3), COR_TELA, contorno=False, alfa=brilho)
    _cheio(p, COR_MENSAGEM, 0.7)
    for i in range(3):                                   # as mensagens subindo na tela
        y = -4.4 + ((i * 1.4 + e.get("t", 0.0) * 1.2) % 4.0)
        p.drawRoundedRect(QRectF(-0.9 + 0.4 * (i % 2), y, 1.4, 0.45), 0.2, 0.2)
    p.restore()


def _pista(p: QPainter, e: dict) -> None:
    # origem no chão, no meio; a caixa e a pista crescem para cima
    from .aderecos import PISTA_ALTO, PISTA_CAIXA, PISTA_MEIO, PISTA_TOPO
    f = e.get("abre", 0.0) if e.get("aberta") else 0.0
    b = e.get("balanco", 0.0)
    alfa_caixa = max(0.0, 1.0 - f * 1.6)
    if f > 0:                                            # a pista sai da caixa com um pop
        c = 1.70158
        x = min(1.0, f * 1.15) - 1.0
        cresce = max(0.0, 1 + (c + 1) * x ** 3 + c * x ** 2)
        p.save()
        p.scale(0.35 + 0.65 * min(1.0, cresce), cresce)
        M, T, A = PISTA_MEIO, PISTA_TOPO, PISTA_ALTO
        corpo = poligono((-M, 0), (-T, -A), (T, -A), (M, 0))
        peca(p, corpo, COR_MADEIRA)
        tabuas = QPainterPath()
        for i in range(1, 6):                            # as tábuas da lateral
            x = -T + (2 * T) * i / 6
            tabuas.moveTo(x, -A + 0.5)
            tabuas.lineTo(x, -0.3)
        tabuas.moveTo(-M + 3.0, -0.3)
        tabuas.lineTo(M - 3.0, -0.3)
        detalhe(p, tabuas, corpo, sombra(COR_MADEIRA))
        for sx in (-1, 1):                               # as rampas: o tom de sombra
            sombrear(p, corpo, poligono((sx * (M - 0.6), -0.2), (sx * T, -A + 0.4), (sx * T, -0.2)), COR_MADEIRA)
        peca(p, ret(-T - 0.6, -A - 0.35, 2 * T + 1.2, 0.7, 0.35), COR_COPING)   # o cano de metal no topo
        p.save()                                         # adesivo: a carinha do Blip (sem texto)
        p.translate(0, -A / 2)
        p.rotate(-6)
        peca(p, ret(-3.2, -1.3, 6.4, 2.6, 0.6), COR_LACO)
        peca(p, ret(-1.9, -0.95, 3.8, 1.9, 0.7), CONTORNO, contorno=False)
        for x in (-0.8, 0.8):
            peca(p, ret(x - 0.35, -0.6, 0.7, 1.2, 0.35), PALETA["ciano"], contorno=False)
        p.restore()
        p.restore()
    if alfa_caixa <= 0.01:
        return
    w, h = PISTA_CAIXA
    p.save()
    p.setOpacity(p.opacity() * alfa_caixa)
    p.scale(1 + 0.12 * b, 1 - 0.18 * b)                  # amassa ao bater no chão
    for lado in (-1, 1):                                 # abas
        p.save()
        p.translate(lado * w, -h)
        p.rotate(lado * 125 * min(1.0, f * 2.5))
        peca(p, poligono((0, 0), (-lado * w, 0), (-lado * w, -1.0), (0, -1.0)),
             sombra(COR_PAPELAO) if f > 0 else COR_PAPELAO)
        p.restore()
    caixa_ = ret(-w, -h, 2 * w, h, 0.6)
    peca(p, caixa_, COR_PAPELAO, _fixa("pista_caixa", lambda: lua(caixa_, 1.4, 0.0)))
    dobra = QPainterPath(QPointF(-w + 1.0, -1.6))
    dobra.lineTo(w - 1.0, -1.6)
    detalhe(p, dobra, caixa_, sombra(COR_PAPELAO))
    if f == 0:
        peca(p, ret(-1.5, -h - 1.0, 3.0, 5.5), PALETA["madeira"], contorno=False)   # a fita
    p.save()                                             # o que tem dentro: um skate carimbado, de lado
    p.translate(0, -h * 0.5)
    p.rotate(-7)
    _cheio(p, CONTORNO)
    shape = QPainterPath()                               # shape reto com as pontas levantadas
    shape.moveTo(-6.4, -1.0)
    shape.quadTo(-5.6, 0.0, -4.6, 0.0)
    shape.lineTo(4.6, 0.0)
    shape.quadTo(5.6, 0.0, 6.4, -1.0)
    shape.lineTo(6.7, -0.5)
    shape.quadTo(5.8, 0.75, 4.6, 0.75)
    shape.lineTo(-4.6, 0.75)
    shape.quadTo(-5.8, 0.75, -6.7, -0.5)
    shape.closeSubpath()
    p.drawPath(shape)
    for x in (-3.4, 3.4):                                # eixo e rodinha, colados no shape
        p.drawRect(QRectF(x - 0.7, 0.7, 1.4, 0.6))
        p.drawEllipse(QPointF(x, 2.0), 1.0, 1.0)
    p.restore()
    _contorno(p, CONTORNO, SETA_CAIXA_L)                 # "este lado para cima"
    for x in (-w + 3.0, w - 3.0):
        p.drawLine(QPointF(x, -3.2), QPointF(x, -6.4))
        p.drawLine(QPointF(x - 1.0, -5.3), QPointF(x, -6.4))
        p.drawLine(QPointF(x + 1.0, -5.3), QPointF(x, -6.4))
    p.restore()


def _folha(p: QPainter, escrito: bool, w: float, h: float) -> None:
    dobra = 1.6
    folha = poligono((-w / 2, -h / 2), (w / 2 - dobra, -h / 2), (w / 2, -h / 2 + dobra),
                     (w / 2, h / 2), (-w / 2, h / 2))
    peca(p, folha, COR_FOLHA)
    peca(p, poligono((w / 2 - dobra, -h / 2), (w / 2 - dobra, -h / 2 + dobra), (w / 2, -h / 2 + dobra)),
         sombra(COR_FOLHA))                                         # orelha dobrada
    pauta, escrita = QPainterPath(), QPainterPath()
    n = int((h - 2.4) / 1.3)
    for i in range(n):
        y = -h / 2 + 2.2 + i * 1.3
        pauta.moveTo(-w / 2 + 0.7, y)
        pauta.lineTo(w / 2 - 0.7, y)
        if escrito and i < n - 1:                                  # rabisco de letra
            fim = w / 2 - 0.9 - (1.8 if i % 3 == 2 else 0.4 * (i % 2))
            x = -w / 2 + 0.9
            escrita.moveTo(x, y - 0.35)
            while x < fim:
                escrita.quadTo(QPointF(x + 0.3, y - 0.9), QPointF(min(x + 0.6, fim), y - 0.35))
                x += 0.6
    detalhe(p, pauta, folha, COR_PAUTA)
    if escrito:
        detalhe(p, escrita, folha)


def _carimbo(p: QPainter, x: float, y: float) -> None:
    """Veio pelo correio: o carimbo redondo no canto."""
    detalhe(p, elipse(x, y, 1.0), rgb=COR_SELO)


def _selo(p: QPainter, x: float, y: float, lado: float) -> None:
    """Veio de longe: o selo (papel com a borda vermelha)."""
    peca(p, ret(x, y, lado, lado), PALETA["papel"])
    detalhe(p, ret(x + 0.3, y + 0.3, lado - 0.6, lado - 0.6), rgb=COR_SELO)


def _papel(p: QPainter, e: dict) -> None:
    from .aderecos import PAPEL_H, PAPEL_W
    _folha(p, e.get("escrito", False), PAPEL_W, PAPEL_H)
    if e.get("de"):
        _carimbo(p, -PAPEL_W / 2 + 1.6, PAPEL_H / 2 - 1.6)


def _carta(p: QPainter, e: dict) -> None:
    from .aderecos import CARTA_H, CARTA_W
    w, h = CARTA_W, CARTA_H
    alfa = 1.0 - max(0.0, min(1.0, e.get("some", 0.0)))
    if alfa <= 0.01:
        return
    p.setOpacity(p.opacity() * alfa)
    corpo = QRectF(-w / 2, -h / 2, w, h)
    aberta = e.get("aberta", False)
    if aberta:                                                    # aba de trás, para cima
        peca(p, poligono((-w / 2, -h / 2), (0, -h / 2 - h * 0.55), (w / 2, -h / 2)), COR_ENVELOPE_ESC)
        peca(p, ret(-w / 2 + 0.3, -h / 2 + 0.3, w - 0.6, h * 0.6 - 0.6), COR_ENVELOPE_DENTRO, contorno=False)
        for i in range(min(2, e.get("papeis", 0))):               # o que tem dentro aparece
            p.save()
            p.translate(-1.2 + i * 2.2, -h / 2 - 0.6)
            p.rotate(-8 + 14 * i)
            folha = ret(-2.4, -2.0, 4.8, 5.0)
            peca(p, folha, COR_FOLHA)
            pauta = QPainterPath()
            for j in range(3):
                pauta.moveTo(-1.8, -1.0 + j * 1.1)
                pauta.lineTo(1.8, -1.0 + j * 1.1)
            detalhe(p, pauta, folha, COR_PAUTA)
            p.restore()
        for i, cor in enumerate(e.get("tintas", [])[:3]):
            peca(p, elipse(2.6 - i * 1.6, -h / 2 + 0.2, 1.3), PALETA_TINTA[cor % len(PALETA_TINTA)])
    if aberta:                                                    # frente: bolso em V
        peca(p, poligono((-w / 2, -h / 2 + 0.3), (0, h * 0.08), (w / 2, -h / 2 + 0.3),
                         (w / 2, h / 2), (-w / 2, h / 2)), COR_ENVELOPE)
    else:
        env = ret(corpo.x(), corpo.y(), w, h, 0.5)
        peca(p, env, COR_ENVELOPE)
        dobras = QPainterPath(QPointF(-w / 2 + 0.3, h / 2 - 0.3))
        dobras.lineTo(-0.6, 0.6)
        dobras.moveTo(w / 2 - 0.3, h / 2 - 0.3)
        dobras.lineTo(0.6, 0.6)
        detalhe(p, dobras, env, COR_ENVELOPE_ESC)
        peca(p, poligono((-w / 2, -h / 2), (0, h * 0.12), (w / 2, -h / 2)), COR_ENVELOPE_ESC)   # aba fechada
        if e.get("papeis") or e.get("tintas") or e.get("outros") or e.get("de"):
            peca(p, elipse(0, h * 0.08, 1.1), COR_SELO)           # lacre: tem coisa dentro
    if e.get("de"):
        _selo(p, w / 2 - 2.6, h / 2 - 2.6, 1.9)


def _caixa(p: QPainter, e: dict) -> None:
    from .aderecos import CAIXINHA_H, CAIXINHA_W
    w, h = CAIXINHA_W, CAIXINHA_H
    f = e.get("abre", 0.0)
    b = e.get("balanco", 0.0)
    p.setOpacity(p.opacity() * max(0.0, min(1.0, e.get("sumindo", 1.0))))
    p.translate(0, h / 2)                                          # base no chão
    p.scale(1 + 0.12 * b, 1 - 0.18 * b)
    if e.get("embrulho") is not None:
        _presente(p, e, w, h)
        return
    if f > 0:                                                      # o fundo escuro, por dentro
        peca(p, ret(-w / 2 + 0.4, -h - 0.2, w - 0.8, 1.6), COR_PAPELAO_DENTRO, contorno=False)
        for i, nome in enumerate(e.get("dentro", [])[:3]):         # o que tem dentro aparece
            d = _DESENHOS.get(nome)
            if d is None:
                continue
            p.save()
            p.translate((i - 1) * 2.6, -h + 0.6 - 1.6 * f)
            p.rotate(-12 + 12 * i)
            p.scale(0.42, 0.42)
            d(p, {"icone": True})
            p.restore()
    for lado in (-1, 1):                                           # abas
        p.save()
        p.translate(lado * w / 2, -h)
        p.rotate(lado * 125 * f)
        peca(p, poligono((0, 0), (-lado * w / 2, 0), (-lado * w / 2, -0.8), (0, -0.8)),
             sombra(COR_PAPELAO) if f > 0 else COR_PAPELAO)
        p.restore()
    caixa_ = ret(-w / 2, -h, w, h, 0.5)
    peca(p, caixa_, COR_PAPELAO, _fixa(("caixinha", w, h), lambda: lua(caixa_, 1.2, 0.0)))
    dobra = QPainterPath(QPointF(-w / 2 + 0.6, -h + 1.4))           # dobra do papelão
    dobra.lineTo(w / 2 - 0.6, -h + 1.4)
    detalhe(p, dobra, caixa_, sombra(COR_PAPELAO))
    if f == 0 and (e.get("cheia") or e.get("de")):                 # fechada com coisa: fita
        peca(p, ret(-0.9, -h - 0.8, 1.8, 3.6), COR_FITA, contorno=False)
    _contorno(p, CONTORNO, SETA_CAIXA_L)                           # setinha "este lado para cima"
    p.drawLine(QPointF(-2.4, -h * 0.25), QPointF(-2.4, -h * 0.55))
    p.drawPolyline(QPolygonF([QPointF(-3.0, -h * 0.45), QPointF(-2.4, -h * 0.58), QPointF(-1.8, -h * 0.45)]))
    if e.get("de"):
        _selo(p, w / 2 - 2.8, -h * 0.5, 1.9)
    rasgo, rasgado = e.get("rasgo", 1.0), e.get("rasgado")
    if rasgado is not None and 0.0 <= rasgo < 1.0:
        _papel_rasgando(p, int(rasgado), rasgo, w, h)


def _cores_estampa(i) -> tuple:
    return ESTAMPAS[int(i) % len(ESTAMPAS)] if isinstance(i, int) else ESTAMPAS[0]


def _estampa(p: QPainter, r: QRectF, i: int, raio: float = 0.5) -> None:
    """Retângulo de papel de presente: fundo com contorno e o desenho da estampa (cortado)."""
    fundo, cor_detalhe, _ = _cores_estampa(i)
    forma = ret(r.x(), r.y(), r.width(), r.height(), raio)
    peca(p, forma, fundo)
    p.save()
    p.setClipPath(forma, Qt.ClipOperation.IntersectClip)
    tipo = int(i) % len(ESTAMPAS)
    if tipo == 0:                                                  # listras diagonais
        _contorno(p, cor_detalhe, LISTRA_L)
        x = r.left() - r.height()
        while x < r.right():
            p.drawLine(QPointF(x, r.bottom()), QPointF(x + r.height(), r.top()))
            x += 1.8
    elif tipo == 1:                                                # bolinhas (DETALHE_MIN de diâmetro)
        _cheio(p, cor_detalhe)
        y, linha = r.top() + 0.8, 0
        while y < r.bottom() + 0.5:
            x = r.left() + (0.8 if linha % 2 == 0 else 1.9)
            while x < r.right() + 0.5:
                p.drawEllipse(QPointF(x, y), 0.6, 0.6)
                x += 2.2
            y, linha = y + 1.6, linha + 1
    elif tipo == 2:                                                # estrelinhas
        _cheio(p, cor_detalhe)
        y, linha = r.top() + 1.0, 0
        while y < r.bottom() + 0.6:
            x = r.left() + (1.0 if linha % 2 == 0 else 2.3)
            while x < r.right() + 0.6:
                p.drawPolygon(QPolygonF([QPointF(x + (0.65 if k % 2 == 0 else 0.27) * math.sin(k * math.pi / 5),
                                                 y - (0.65 if k % 2 == 0 else 0.27) * math.cos(k * math.pi / 5))
                                         for k in range(10)]))
                x += 2.6
            y, linha = y + 2.0, linha + 1
    else:                                                          # xadrez
        _cheio(p, cor_detalhe)
        lado = 1.2
        y, linha = r.top(), 0
        while y < r.bottom():
            x = r.left() + (lado if linha % 2 else 0.0)
            while x < r.right():
                p.drawRect(QRectF(x, y, lado, lado))
                x += 2 * lado
            y, linha = y + lado, linha + 1
    p.restore()


def _laco(p: QPainter, x: float, y: float, cor, esc: float = 1.0) -> None:
    for lado in (-1, 1):
        p.save()
        p.translate(x + lado * 0.9 * esc, y - 0.6 * esc)
        p.rotate(lado * 25)
        peca(p, elipse(0, 0, 1.1 * esc, 0.65 * esc), cor)
        p.restore()
    peca(p, elipse(x, y - 0.4 * esc, 0.6 * esc), cor)                # o nó (DETALHE_MIN)


def _presente(p: QPainter, e: dict, w: float, h: float) -> None:
    """A caixa embrulhada (já com a base no chão): estampa, fita em cruz e laço."""
    i = e["embrulho"]
    _, _, fita = _cores_estampa(i)
    _estampa(p, QRectF(-w / 2 - 0.2, -h - 0.2, w + 0.4, h + 0.2), i)
    peca(p, ret(-0.6, -h - 0.2, 1.2, h + 0.2), fita, contorno=False)
    peca(p, ret(-w / 2 - 0.2, -h * 0.55, w + 0.4, 1.1), fita, contorno=False)
    _laco(p, 0.0, -h - 0.2, fita, 1.2)
    if e.get("de"):
        _selo(p, w / 2 - 2.6, -h * 0.35, 1.7)


def _papel_rasgando(p: QPainter, i: int, f: float, w: float, h: float) -> None:
    """Os pedaços do papel de presente voando e caindo (f: 0..1), e o laço subindo. Posições
    fixas por pedaço: o desenho é o mesmo a cada quadro com o mesmo f."""
    fundo, cor_detalhe, fita = _cores_estampa(i)
    alfa = max(0.0, 1.0 - f)
    p.save()
    p.setOpacity(p.opacity() * alfa)
    n = 7
    for k in range(n):
        ang = -math.pi / 2 + (k - (n - 1) / 2) * 0.5
        dist = f * (5.0 + 2.0 * (k % 3))
        x = math.cos(ang) * dist * 1.4
        y = -h / 2 + math.sin(ang) * dist + 16.0 * f * f
        p.save()
        p.translate(x, y)
        p.rotate(k * 47 + f * 300 * (1 if k % 2 else -1))
        pedaco = poligono((-1.3, -0.9), (1.1, -1.2), (1.4, 0.8), (0.2, 1.1), (-1.1, 0.7))
        peca(p, pedaco, fundo)
        risco = QPainterPath(QPointF(-0.8, -0.3))
        risco.lineTo(0.8, 0.3)
        detalhe(p, risco, pedaco, cor_detalhe)
        p.restore()
    _laco(p, 0.0, -h - 0.4 - 7.0 * f, fita, 1.2)
    p.restore()


_MINIATURAS: dict[tuple[str, float], list[tuple[str, QPainterPath]]] = {}
MINIATURAS_MAX = 16


def _miniatura(pontos: str, w: float) -> list[tuple[str, QPainterPath]]:
    """O desenho do rabisco em miniatura: um caminho por cor, com os trechos da mesma cor de
    cada linha juntos. Montado uma vez por conteúdo (pintar 48×32 retângulo a retângulo a cada
    quadro custava ~0,5–1,7 ms); o pintor só preenche os caminhos."""
    chave = (pontos, w)
    feita = _MINIATURAS.get(chave)
    if feita is not None:
        return feita
    lw = w - 1.0
    cel = lw / _grade.W
    x0, y0 = -lw / 2, -(_grade.H * cel) / 2 + 0.3
    caminhos: dict[str, QPainterPath] = {}
    for yy in range(_grade.H):
        linha = pontos[yy * _grade.W:(yy + 1) * _grade.W]
        xx = 0
        while xx < _grade.W:                                       # trechos da mesma cor juntos
            c = linha[xx]
            fim = xx + 1
            while fim < _grade.W and linha[fim] == c:
                fim += 1
            if c != "0":
                cam = caminhos.get(c)
                if cam is None:
                    cam = caminhos[c] = QPainterPath()
                    cam.setFillRule(Qt.FillRule.WindingFill)       # emendas sobrepostas não furam
                cam.addRect(QRectF(x0 + xx * cel, y0 + yy * cel, (fim - xx) * cel + 0.02, cel + 0.02))
            xx = fim
    if len(_MINIATURAS) >= MINIATURAS_MAX:
        _MINIATURAS.pop(next(iter(_MINIATURAS)))
    feita = _MINIATURAS[chave] = sorted(caminhos.items())
    return feita


def _rabisco(p: QPainter, e: dict) -> None:
    from .aderecos import PAPEL_H, PAPEL_W
    w, h = PAPEL_W, PAPEL_H
    folha = ret(-w / 2, -h / 2, w, h)
    peca(p, folha, COR_FOLHA)
    grade = QPainterPath()
    y = -h / 2 + 1.2
    while y < h / 2:
        grade.moveTo(-w / 2 + 0.2, y)
        grade.lineTo(w / 2 - 0.2, y)
        y += QUADRICULA_U
    x = -w / 2 + 1.0
    while x < w / 2:
        grade.moveTo(x, -h / 2 + 0.6)
        grade.lineTo(x, h / 2 - 0.2)
        x += QUADRICULA_U
    detalhe(p, grade, folha, COR_QUADRICULA)
    _cheio(p, CONTORNO)                                            # espiral do bloquinho: furos
    for k in range(5):                                             # separados (juntos viravam faixa)
        p.drawEllipse(QPointF(-w / 2 + 1.0 + k * (w - 2.0) / 4, -h / 2 + 0.3), 0.4, 0.4)
    pontos = _grade.conferir(e.get("pontos"))
    if not _grade.vazio(pontos):                                   # o desenho, em miniatura
        p.setPen(Qt.PenStyle.NoPen)
        for c, caminho in _miniatura(pontos, w):
            p.fillPath(caminho, QBrush(_cor(PALETA_TINTA[int(c) - 1])))
    if e.get("de"):
        _carimbo(p, -w / 2 + 1.6, h / 2 - 1.6)


def _embrulho(p: QPainter, e: dict) -> None:
    """Papel de presente dobrado, com um pedaço de fita."""
    i = e.get("estampa", 0)
    _, _, fita = _cores_estampa(i)
    p.save()
    p.rotate(-6)
    _estampa(p, QRectF(-3.8, -2.8, 7.6, 5.6), i, 0.3)
    dobra = QPainterPath(QPointF(-3.8, 1.2))                       # a dobra
    dobra.lineTo(3.8, 1.2)
    detalhe(p, dobra)
    peca(p, ret(1.6, -2.8, 0.9, 5.6), fita, contorno=False)
    p.restore()


def _chapeu(p: QPainter, e: dict) -> None:
    """A origem do chapéu na cabeça é a aba; aqui a origem é o centro do objeto."""
    x, y, w, h = _CAIXA_CHAPEU.get(e.get("modelo", ""), (0.0, 0.0, 0.0, 0.0))
    p.translate(-(x + w / 2), -(y + h / 2))
    desenhar_chapeu(p, e.get("modelo", ""))


def _cobertor(p: QPainter, e: dict) -> None:
    # enrolado: as abas sobem pelos lados da cabeça e a frente fecha abaixo do visor; a cabeça e
    # as antenas ficam de fora. A caneca vai na mão de fora (a mão fica por cima, como sempre).
    forma = _fixa("cobertor", lambda: curva(
        (2.8, 10.2), (0.4, 12.5), (-0.6, 20.0), (0.4, 25.8),
        (8.0, 26.4), (18.0, 26.4), (25.6, 25.8),
        (26.6, 20.0), (25.6, 12.5), (23.2, 10.2),
        (22.6, 13.0), (22.4, 17.0), (22.2, 19.6),
        (16.0, 20.6), (10.0, 20.6), (3.8, 19.6),
        (3.6, 17.0), (3.4, 13.0), (2.8, 10.2)))
    peca(p, forma, COR_COBERTOR, _fixa("cobertor_sombra", lambda: lua(forma, 1.0, 1.0)))
    detalhe(p, _fixa("cobertor_dobra", lambda: curva((9.0, 20.3), (11.0, 22.0), (12.5, 24.0), (13.6, 26.2))),
            forma)
    listras = _fixa("cobertor_listras", lambda: unir(ret(-1.0, 23.0, 28.0, 0.7), ret(-1.0, 24.4, 28.0, 0.7)))
    sombrear(p, forma, listras, COR_LISTRA)
    if e.get("cafe", True):
        p.save()
        p.translate(*MAO_COBERTOR)
        desenhar_adereco(p, "cafe", 1.0, {"vapor": e.get("vapor", 1.0), "t": e.get("t", 0.0)}, na_mao=True)
        p.restore()


def _segmentos(*linhas) -> QPainterPath:
    """Linhas retas abertas (cada uma, uma sequência de pontos), num caminho só."""
    c = QPainterPath()
    for pts in linhas:
        c.moveTo(QPointF(*pts[0]))
        for pt in pts[1:]:
            c.lineTo(QPointF(*pt))
    return c


def _ponto(p: QPainter, e: dict) -> None:
    # relógio de ponto de chão: corpo azul, mostrador de papel com ponteiros, a fenda escura do
    # cartão e os pés. O tec é um tranco para cima e um aperto de lado (origem no centro).
    tr = max(0.0, min(1.0, e.get("tranco", 0.0)))
    p.translate(0.0, 6.6)
    p.scale(1.0 - 0.06 * tr, 1.0 + 0.08 * tr)
    p.translate(0.0, -6.6 - 0.5 * tr)
    pes = _fixa("ponto_pes", lambda: unir(ret(-3.6, 5.2, 2.0, 1.4), ret(1.6, 5.2, 2.0, 1.4)))
    peca(p, pes, sombra(COR_RELOGIO))
    corpo = _fixa("ponto_corpo", lambda: ret(-4.2, -6.2, 8.4, 11.8, 1.4))
    peca(p, corpo, COR_RELOGIO, _fixa("ponto_sombra", lambda: lua(corpo, 1.0, 1.0)))
    mostrador = _fixa("ponto_mostrador", lambda: elipse(0.0, -2.4, 2.6, 2.6))
    peca(p, mostrador, COR_MOSTRADOR)
    detalhe(p, _fixa("ponto_ponteiros", lambda: _segmentos(((0.0, -4.1), (0.0, -2.4), (1.3, -1.8)))))
    peca(p, _fixa("ponto_fenda", lambda: ret(-3.4, 1.6, 2.8, 0.9, 0.4)), CONTORNO, contorno=False)


def _cartao(p: QPainter, e: dict) -> None:
    # o cartão de ponto: papel com a faixa coral em cima; a pega é o meio de baixo
    forma = _fixa("cartao", lambda: ret(-1.5, -4.4, 3.0, 4.4))
    peca(p, forma, COR_PAPEL, _fixa("cartao_sombra", lambda: lua(forma, 0.5, 0.5)))
    sombrear(p, forma, _fixa("cartao_faixa", lambda: ret(-1.5, -4.4, 3.0, 1.1)), COR_CARTAO_FAIXA)
    detalhe(p, _fixa("cartao_linhas", lambda: _segmentos(((-0.9, -2.4), (0.9, -2.4)), ((-0.9, -1.4), (0.9, -1.4)))),
            forma, COR_LINHA)


def _pipa_grande(p: QPainter, e: dict) -> None:
    # a pipa da entrada `pipa`: o item 2,2× maior, segurada pela ponta de baixo (a pega), com a
    # cauda curta para o lado (não cai na cara dele). O balanço é o `inclina` (gira na pega).
    from .aderecos import PIPA_ALTO
    t = e.get("t", 0.0)
    p.scale(PIPA_GRANDE, PIPA_GRANDE)
    p.translate(0.0, -PIPA_ALTO)
    cauda = tuple((0.9 * (i + 1) + 0.3 * math.sin(t * 3 + i), PIPA_ALTO + 0.5 * (i + 1)) for i in range(4))
    _pipa(p, {"cauda": cauda})


def _balao_fio(p: QPainter, e: dict) -> None:
    # o balão de festa segurado pela ponta do barbante (a pega): o corpo fica acima da mão
    from .aderecos import BALAO_R
    p.translate(0.0, -(BALAO_R * 1.15 + 0.7 + 5.0))
    _balao(p, {"t": e.get("t", 0.0), "fio": 0.0})


def _skate_cafe(p: QPainter, e: dict) -> None:
    # a entrada de skate: o skate nos pés e o café na mão (um adereço só: a mão tem um lugar)
    _skate(p, e)
    if e.get("cafe", True):
        p.save()
        p.translate(MAO_SKATE_CAFE[0] - PES_SKATE[0], MAO_SKATE_CAFE[1] - PES_SKATE[1])
        desenhar_adereco(p, "cafe", 1.0, {"inclina": e.get("cafe_inclina", 0.0), "t": e.get("t", 0.0)},
                         na_mao=True)
        p.restore()


def _aviao_gigante(p: QPainter, e: dict) -> None:
    # avião de papel de lado, bico para a direita (o `lado` espelha). Origem no assento (os pés
    # dele): a asa passa na frente da parte de baixo do corpo, a quilha desce embaixo.
    asa = _fixa("aviao_g_asa", lambda: poligono((-40.0, -12.0), (42.0, -2.0), (-36.0, 0.0)))
    quilha = _fixa("aviao_g_quilha", lambda: poligono((-36.0, 0.0), (42.0, -2.0), (-22.0, 12.0)))
    peca(p, quilha, COR_AVIAO_QUILHA, _fixa("aviao_g_q_sombra", lambda: lua(quilha, 0.0, 1.6)))
    peca(p, asa, COR_AVIAO_GIGANTE, _fixa("aviao_g_a_sombra", lambda: lua(asa, 0.0, 1.2)))
    detalhe(p, _fixa("aviao_g_dobras", lambda: _segmentos(((-36.0, 0.0), (42.0, -2.0)),
                                                         ((-30.0, -6.0), (30.0, -3.2)))), None, COR_DOBRA)


_DESENHOS = {"bola": _bola, "cafe": _cafe, "lanche": _lanche, "livro": _livro, "vassoura": _vassoura,
             "lupa": _lupa, "aviao": _aviao, "balao": _balao, "skate": _skate, "pipa": _pipa, "tinta": _tinta,
             "pista": _pista, "celular": _celular, "papel": _papel, "carta": _carta,
             "caixa": _caixa, "rabisco": _rabisco, "embrulho": _embrulho, "chapeu": _chapeu,
             "cobertor": _cobertor, "ponto": _ponto, "cartao": _cartao, "pipa_grande": _pipa_grande,
             "balao_fio": _balao_fio, "skate_cafe": _skate_cafe, "aviao_gigante": _aviao_gigante}
