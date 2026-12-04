# Prompt: itens novos e menu com setas (Blip Desktop)

Cole o texto abaixo numa conversa nova, aberta em `C:\dev\blip-desktop`.

---

Estou no projeto **Blip Desktop** (`C:\dev\blip-desktop`): um bichinho que vive na tela do
Windows, feito em Python + PySide6. Leia primeiro `LEIA-ME.md` (o que ele faz hoje) e
`docs/superpowers/ideias.md` (caderno de ideias). Responda em português.

Use a skill **superpowers:brainstorming** antes de construir: confirme comigo o que importa,
proponha abordagens e só depois escreva um design curto em `docs/superpowers/specs/` e o plano.
Depois siga TDD (a suíte hoje tem ~396 testes; rode `python -m pytest tests -q`).

## O que quero (só esta parte; conquistas e chapéus ficam para outra conversa)

1. **Menu do inventário com setas.** O inventário (botão direito na cabeça do Blip) hoje mostra uma
   lista fixa de 3 itens: bola, livro e avião de papel. Quero que continue mostrando **sempre 3
   itens na tela**, com uma **seta para alternar** entre páginas de itens (anterior/próxima).
2. **Quatro itens novos** no inventário: **skate, pipa, balão e bomba de tinta**.

Cada item deve ser tão "vivo" quanto os atuais: dá para **arrastar do menu até o desktop**
(nasce na mão do mouse), **soltar** (cai com física; solto em movimento, é arremessado), **clicar**
nele para interagir, e **guardar de volta** (botão direito nele ou soltando em cima do inventário
aberto). O Blip comenta o que você faz (falas novas na voz dele: seco e curto, afeto sempre
negado, faz tudo reclamando, nunca cruel; ele mora no PC).

### Comportamento que imagino (confirme e refine comigo; são propostas minhas)
- **Skate**: tábua que rola com pouco atrito; arremessado, desliza longe e gira ao bater na parede.
  Opcional: uma cena em que ele sobe nele, anda rápido e dá um pulo.
- **Pipa**: leve; solta, plana com balanço e cai devagar (como o avião, mas mais flutuante), com
  cauda que ondula. Arrastada, voa atrás do cursor com atraso.
- **Balão de festa**: gravidade invertida (sobe), balança e quica no teto da área de trabalho;
  clicar estoura (confete) e some. É um item **temporário**: depois de estourar, volta ao
  inventário.
- **Bomba de tinta**: arremessada, estoura ao bater e deixa uma **mancha colorida na tela** que
  some sozinha em alguns segundos (a mancha não pode atrapalhar o clique: tem que ser transparente
  para o mouse; limite de manchas ao mesmo tempo). Decida comigo onde a mancha é desenhada.

## Como o código é organizado hoje (confira lendo)
- `blip_desktop/aderecos.py`: física em Python puro dos objetos soltos (`Bola`, `Aviao`, `Livro`
  sobre a base `_Pegavel`: `pegar/arrastar/soltar/passo(dt, area)/em_repouso`, `nome`, `k` escala).
  `Solto` é o que a janela precisa para desenhar.
- `blip_desktop/desenho_aderecos.py`: desenho Qt de cada adereço (`_DESENHOS`, `TAMANHO`, `caixa()`).
- `blip_desktop/janela_adereco.py`: uma janelinha por objeto solto (arrastar, clicar).
- `blip_desktop/inventario.py`: a caixinha do botão direito; `ITENS = (("bola","Bola"), ...)`.
- `blip_desktop/comportamento.py`: `NOMES_MENU`, `pegar_do_menu`, `clicar_solto`, `soltar_solto`,
  `guardar_solto`, `nomes_fora`, `GATILHOS_SOLTOS` e `_falar_solto` (cérebro, Python puro).
- `blip_desktop/cenas.py`: cenas do Blip com adereços (bola, café, livro, avião, lupa...), que usam
  `ator.segurar(...)`, `soltar(...)` e `maos_cena(...)`.
- `falas_desktop.md`: todas as falas por gatilho (há tabela de gatilhos no topo; o teste
  `test_todo_gatilho_do_codigo_tem_fala` exige fala para todo gatilho usado no código).
- `ferramentas/folha.py`: gera GIF/PNG de conferência (ex.: `python ferramentas/folha.py cena
  SAIDA.gif BOLA`); use para **ver** o desenho e a animação de cada item.

## Regras do projeto
- Lógica em Python puro (testável sem Qt); Qt só no desenho e nas janelas.
- Medidas escalam com `k = lado / 64` (o Blip tem 48, 64 ou 88 px).
- Peso importa: ele usa ~5% de um núcleo parado. Evite janelas e timers a mais; só quadros
  quando algo se mexe (há um modo de repouso, `em_repouso`).
- Privacidade e "nunca no caminho": nada que bloqueie cliques no resto do desktop.
- Cenas devem terminar limpas (teste `test_cada_cena_termina`) e o clique cancela a cena.
- Atualize `LEIA-ME.md` (tabela "Com o mouse" e a lista do inventário) e marque o que ficou feito em
  `docs/superpowers/ideias.md`.

## Estado do repositório
Há mudanças **ainda não commitadas** (passeio voando: `mundo.py`, `cenas.py`, `diretor.py`,
falas e testes). Não as desfaça; pode commitá-las à parte antes de começar, se eu pedir.

## Entrega
Primeiro as perguntas e as abordagens (uma de cada vez), depois o design curto aprovado, o plano
e a implementação por etapas pequenas: (1) menu com setas, (2) um item por vez, na ordem
balão, skate, pipa, bomba de tinta (a mais arriscada por último). Rode a suíte inteira a cada
etapa e me mostre os GIFs de conferência.
