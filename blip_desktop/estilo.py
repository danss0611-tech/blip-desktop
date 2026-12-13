"""Guia de estilo em constantes (Python puro, sem Qt): o que `docs/estilo-visual.md` diz.

Tudo o que se desenha (o Blip, os chapéus, os adereços, a arara) segue as mesmas regras:
1. contorno único: cor `COR_CONTORNO`, largura `LINHA` na silhueta de fora e
   `LINHA_DETALHE` só no detalhe de dentro que precisa de linha;
2. luz chapada: cada área tem a cor base e, no máximo, um tom de `sombra(cor)` embaixo ou
   à direita (luz de cima, um pouco da esquerda); no máximo um ponto de brilho por peça;
3. nada menor que `DETALHE_MIN`;
4. sem texto no desenho.
Medidas em u (u = lado / 26).
"""
from __future__ import annotations

COR_CONTORNO = (16, 20, 30)
CONTORNO_U = 0.45            # ~1 px a 64 px; nunca menos de 1 px de verdade (ver `linha`)
LINHA = CONTORNO_U           # silhueta de fora de toda peça
LINHA_DETALHE = 0.3          # costura, dobra: só o detalhe de dentro que precisa de linha
DETALHE_MIN = 1.2            # ~3 px a 64 px: o que for menor sai ou vira forma maior
BRILHO = (255, 255, 255)     # o ponto de brilho (um por peça, onde ajuda a ler o material)

# a paleta-mãe: as cores que já existiam, com as quase iguais juntadas
PALETA: dict[str, tuple[int, int, int]] = {
    "ciano": (120, 220, 255),          # os olhos do Blip
    "cinza_azulado": (200, 206, 220),  # o aro da cabeça
    "coral": (226, 84, 70),
    "amarelo": (250, 208, 76),
    "azul": (84, 160, 236),
    "verde": (126, 190, 96),
    "turquesa": (92, 196, 170),        # o skate (entrou no grupo 1 dos adereços)
    "roxo": (190, 120, 230),
    "rosa": (240, 82, 120),
    "papelao": (200, 152, 98),
    "madeira": (232, 196, 136),
    "papel": (246, 240, 224),
}

SOMBRA_F = 0.22              # quanto a sombra anda da cor até o azul escuro
SOMBRA_ALVO = (24, 22, 48)   # a sombra puxa para um azul bem escuro, não para o preto


def sombra(cor: tuple[int, int, int]) -> tuple[int, int, int]:
    """O único tom de sombra de uma cor (~22% na direção do azul escuro)."""
    return tuple(max(0, min(255, round(c + (a - c) * SOMBRA_F))) for c, a in zip(cor, SOMBRA_ALVO))


def linha(largura: float, u: float) -> float:
    """A largura em u, nunca abaixo de 1 px de verdade no `u` de agora (tamanho Pequeno)."""
    return max(largura, 1.0 / u) if u > 0 else largura
