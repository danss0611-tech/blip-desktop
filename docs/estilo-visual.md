# Estilo visual do Blip

Uma página. Vale para tudo o que se desenha: o Blip, os chapéus, os adereços, os ícones do
inventário e da arara. As constantes ficam em `blip_desktop/estilo.py` (Python puro) e o
`tests/test_estilo.py` segura as regras 1 e 2 no código. Medidas em u (u = lado / 26; a
64 px, 1 u ≈ 2,5 px).

**A pergunta de toda peça:** posta ao lado do Blip, ela parece do mesmo jogo?

## As 4 regras

1. **Contorno único.** Cor `COR_CONTORNO` (16, 20, 30), a mesma do corpo. Há duas larguras:
   - `LINHA` (= `CONTORNO_U`, 0,45 u, ~1 px a 64 px) na silhueta de fora de toda peça;
   - `LINHA_DETALHE` (0,3 u) só no detalhe de dentro que **precisa** de linha (costura, dobra).

   Nenhuma outra largura de contorno. No tamanho Pequeno, `estilo.linha(LINHA, u)` garante
   1 px de verdade. O traço que é a própria forma (fio, cabo fino, vapor) não é contorno: ele
   tem uma constante nomeada e, se precisar ler sobre o branco, um traço `LINHA` escuro por
   baixo, como as antenas.
2. **Luz chapada, com um tom de sombra.** Luz de cima, vinda um pouco da esquerda.
   - Cada área tem a cor base e, no máximo, um tom `estilo.sombra(cor)`, embaixo ou à direita.
   - Nada de degradê contínuo, brilho curvo ou sombra borrada.
   - No máximo **um** ponto de brilho pequeno por peça, só onde ajuda a ler o material (vidro
     da lupa, coroa).
3. **Detalhe mínimo.** Nada menor que `DETALHE_MIN` (1,2 u, ~3 px a 64 px). O que for menor
   sai ou vira uma forma maior.
4. **Sem texto no desenho.** Letra, sigla e número viram ícone (regra 4 do CLAUDE.md).

## Paleta-mãe (`estilo.PALETA`)

Saiu das cores que já existiam, com as quase iguais juntadas. Duas cores da paleta ficam a
pelo menos 45 de distância em RGB (teste). A sombra de cada uma é um tom só, ~22% na direção
de um azul bem escuro (24, 22, 48): ela esfria em vez de escurecer para o marrom.

| nome | cor | sombra | onde |
|---|---|---|---|
| ciano | (120, 220, 255) | (99, 176, 209) | olhos do Blip, tela do celular, vidro |
| cinza_azulado | (200, 206, 220) | (161, 166, 182) | aro da cabeça, mãos, aro da lupa |
| coral | (226, 84, 70) | (182, 70, 65) | gorro, tomate, selo |
| amarelo | (250, 208, 76) | (200, 167, 70) | coroa, queijo, pipa |
| azul | (84, 160, 236) | (71, 130, 195) | boné, pipa, joia |
| verde | (126, 190, 96) | (104, 153, 85) | alface, confete |
| turquesa | (92, 196, 170) | (77, 158, 143) | skate |
| roxo | (190, 120, 230) | (153, 98, 190) | cone, touca |
| rosa | (240, 82, 120) | (192, 69, 104) | balão de festa, laço |
| papelao | (200, 152, 98) | (161, 123, 87) | caixa, pista |
| madeira | (232, 196, 136) | (186, 158, 117) | cabo, rampa |
| papel | (246, 240, 224) | (197, 192, 185) | folha, carta, aviãozinho |

Tons mais escuros que a paleta (café, cabo de madeira escuro, corpo do celular) usam a
`sombra` de uma cor da paleta ou o contorno. Cor nova só entra se não houver uma a menos de
45 de distância.

## Imagens de referência

Geradas na Task 0 do plano `2026-12-11-visual-acabamento.md` pela `ferramentas/folha.py` e
guardadas fora do git, em `ferramentas/saida/acabamento/antes/`:

- `pecas.png` (`folha.py pecas`): cada chapéu e adereço ao lado do Blip de 64 px reais, sobre
  branco e sobre (32, 32, 32), e os ícones do inventário e da arara embaixo. Mostra o problema
  que este guia resolve: os chapéus (degradê, brilho curvo, contorno cinza de 0,5 u) e o Blip
  (chapado, contorno escuro fino) parecem de jogos diferentes, a lupa some no escuro, o fio do
  balão some no branco e a bola lê como placa de "proibido".
- `fundos.png` (`folha.py fundos`): o Blip a 64 px sobre cinco papéis de parede, do branco ao
  azul do Windows, com os chapéus na cabeça. É a referência do contorno que toda peça copia:
  1 px escuro que separa a peça de qualquer fundo sem pesar.

A mesma folha gerada de novo (`depois/`) é a régua de "mesmo jogo" de cada mudança.
