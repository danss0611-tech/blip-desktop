# Visual: acabamento (estilo único, chapéus, adereços, mãos, pulo e passo) — plano de ajuste

> Para quem vai aplicar: siga as tarefas em ordem. Mudança visual se confere **olhando**
> (CLAUDE.md §6). Em cada tarefa, gerar as folhas de antes e depois e comparar lado a lado,
> além do teste. Suíte verde e commit pequeno em português a cada tarefa. Passos com
> caixinha (`- [ ]`).

**Origem:** `docs/analise-experiencia.md`, itens V5, V6, V7 e V10.

**Pré-requisito:** `2026-12-11-visual-primeira-impressao.md` aplicado e commitado. Este plano
parte do contorno do corpo (`COR_CONTORNO`, `CONTORNO_U`), das cores novas de membros e LED,
das caras refeitas e dos modos `fundos` e `idle` da `folha.py`.

**O problema de hoje:**
- **Há dois estilos de arte.** O Blip é flat e sem contorno (depois do plano anterior, com
  contorno escuro de ~1 px). Os chapéus são "adesivos": degradê, brilho curvo, sombra e
  contorno de 0,5 u em (52,58,74) (`desenho_chapeus.py:8-10, 36`). Os adereços têm cerca de 80
  chamadas de contorno com larguras soltas, de 0,2 a 0,35 u, que o antialias borra a 64 px.
  Lado a lado, a coroa e a caneca parecem de outro pacote.
- **As mãos não leem como mãos.** São bolinhas cinza de ~7 px (`MAO_R = 1.5`). Em repouso
  parecem rodinhas. No aceno viram um ponto solto que atravessa o visor (`animacao.py:411`,
  `dX = 23.6`, na borda da cabeça). Não seguram nada: a caneca fica *ao lado* da mão.
- **O pulo e o passo não seguem princípios de animação.** O pulo é `sin(h·π)`
  (`animacao.py:359`): não agacha antes, não estica no ar, não achata ao pousar. O passo é
  `abs(sin(t·11))`, um quique uniforme. As molas de escala (`_sx_m`, `_sy_m`, `impulso`) já
  existem, mas o corpo não as usa no movimento.
- **Adereços com leitura ruim:**
  - a bola vermelha com faixa branca parece placa de "proibido";
  - a lupa some no escuro;
  - o fio do balão (`COR_FIO` 220,224,232) e o vapor (`COR_VAPOR`) somem no branco.

**O que não muda:** a forma de cada chapéu e de cada adereço (eles leem bem como peças), a
física (`aderecos.py`, `mundo.py`) e os tempos das cenas.

**Fora deste plano:** itens novos, retrabalho do roteiro das cenas e sons.

---

## Task 0: folhas de "antes"

**Files:** `ferramentas/folha.py`.

- [ ] Rodar `python -m pytest tests -q` e anotar.
- [ ] Modo novo `pecas`: `python ferramentas/folha.py pecas SAIDA.png [ESCALA]`. Mostra todos
  os chapéus e todos os adereços (de `TAMANHO` em `desenho_aderecos.py`), cada um **ao lado do
  Blip** no tamanho real de 64 px, sobre branco e sobre (32,32,32). Escala 2 para ampliar sem
  suavizar. É a folha que mostra se tudo é do mesmo jogo.
- [ ] Modo novo `pulo`: tira com o pulinho (`Animador.pular()`) e 1 s de caminhada, um quadro a
  cada 1/30 s, com a silhueta e um gráfico de `sx`/`sy`/`bob`.
- [ ] Gerar em `ferramentas/saida/antes/` (fora do git):
  - `pecas` (escalas 1 e 2);
  - `pulo`;
  - `fundos`;
  - `cena` de ACENAR, CAFE, LIVRO, BOLA, VASSOURA, LUPA, AVIAO e um balão.

  O nome exato dos eventos fica em `diretor.Evento`, e o gesto de acenar pode vir de uma
  ocasião ou do `roteiro`.
- [ ] Commit: `feat: folha.py com peças lado a lado e tira do pulo`.

## Task 1: guia de estilo (uma página + constantes num lugar só)

**Files:** criar `docs/estilo-visual.md` e `blip_desktop/estilo.py` (constantes, Python puro,
sem Qt); criar `tests/test_estilo.py`.

O guia é **uma página**, com quatro regras e uma paleta:

1. **Contorno único.** A cor é `COR_CONTORNO` (a mesma do corpo, do plano anterior). Há duas
   larguras:
   - `LINHA = CONTORNO_U` (~1 px a 64 px) para a silhueta de fora de toda peça;
   - `LINHA_DETALHE = 0.3` u só para detalhes internos que **precisam** de linha (costura,
     dobra).

   Nenhuma outra largura.
2. **Luz chapada com um tom de sombra.**
   - Cada área tem uma cor base e, no máximo, um tom mais escuro embaixo ou à direita (luz de
     cima, um pouco da esquerda, como já diz o docstring dos chapéus).
   - Sem degradê contínuo, sem brilho curvo e sem sombra borrada.
   - No máximo **um** ponto de brilho pequeno por peça, e só onde ajuda a ler o material
     (vidro da lupa, coroa).
3. **Detalhe mínimo.** Nada menor que 1,2 u (~3 px a 64 px). O que for menor sai ou vira
   forma maior.
4. **Sem texto no desenho.** Letra, sigla e número viram ícone (a regra 4 do CLAUDE.md).

**Paleta-mãe** (`estilo.PALETA`): partir das cores que já existem e juntar as quase iguais.
- O ciano e o cinza-azulado do Blip.
- Os acentos:
  - coral (226,84,70);
  - amarelo (250,208,76);
  - azul (84,160,236);
  - verde (126,190,96);
  - roxo (190,120,230);
  - rosa (240,82,120);
  - papelão (200,152,98);
  - madeira (232,196,136);
  - papel (246,240,224).
- Cada cor tem uma função `sombra(cor)` (um tom só, ~22% mais escuro na direção do azul
  escuro, como o `_tom` dos chapéus).

- [ ] Testes primeiro (`test_estilo.py`):
  - `sombra(c)` é mais escura que `c` e fica dentro de 0..255;
  - a paleta não tem duas cores a menos de ΔE ~10 uma da outra (distância simples em RGB, com
    limite calibrado);
  - **varredura do código-fonte**: em `desenho_chapeus.py`, `desenho_aderecos.py` e
    `desenho_arara.py`, nenhum `QLinearGradient`/`QRadialGradient` fora das exceções
    nomeadas no teste (o vidro da lupa, se precisar). Nenhuma largura literal de caneta: só
    `LINHA`/`LINHA_DETALHE`. A varredura roda por regex no texto do arquivo, simples, e é
    escrita para dar falha clara.
- [ ] Escrever o `docs/estilo-visual.md` com as 4 regras, a paleta (com amostras em texto) e
  duas imagens de referência geradas na Task 0, citadas pelo caminho. As imagens não entram no
  git: descrever o que mostram.
- [ ] Neste passo os testes de varredura **falham de propósito**. Marcar com `xfail` e o motivo
  ("chapéus: Task 2; adereços: Task 3"). Cada tarefa tira o seu `xfail`.
- [ ] Commit: `feat: guia de estilo (contorno único, luz chapada, paleta-mãe)`.

## Task 2: chapéus no estilo

**Files:** `blip_desktop/desenho_chapeus.py`, `blip_desktop/desenho_arara.py` (os ícones dos
acessórios), `tests/test_desenho_chapeus.py`, `tests/test_estilo.py` (tirar o `xfail` dos
chapéus).

- [ ] Trocar o `CONTORNO_L = 0.5` e o `COR_CONTORNO` local pelos do `estilo`.
- [ ] Trocar `_vertical` (degradê), o brilho curvo e a sombra suave por base + um tom de
  sombra. A coroa e o cone podem ter um ponto de brilho.
- [ ] Manter a forma, a `CAIXA` de cada chapéu e o encaixe na cabeça (`chapeu_cabeca.py`). O
  contorno não pode criar linha dupla na aba sobre o contorno da cabeça. Conferir os 5
  chapéus na cabeça em `fundos` e `pecas`.
- [ ] Ícones da arara: mesmo estilo.
- [ ] Teste: as `CAIXA`s não mudaram (o encaixe depende delas).
- [ ] Commit: `refactor: chapéus no estilo único (sem degradê, contorno do corpo)`.

## Task 3: adereços no estilo + leitura (V10)

**Files:** `blip_desktop/desenho_aderecos.py`, `tests/test_estilo.py` (tirar o `xfail` dos
adereços) e os testes de desenho que já existirem.

São ~80 chamadas de contorno. Fazer **por grupo de adereço**, um commit por grupo, cada um
com a folha `pecas` antes e depois:
1. bola, balão, pipa, skate e pista;
2. café, livro, lupa, vassoura e lanche;
3. avião, papel, carta, rabisco, caixa e embrulho;
4. tinta, celular e confete.

Em cada grupo:
- [ ] Contorno de fora com `LINHA`, detalhe com `LINHA_DETALHE`, cores da `PALETA`, luz
  chapada.
- [ ] **Correções de leitura:**
  - **bola:** tirar a faixa branca reta, que lê como "proibido". Usar duas costuras curvas
    (linhas de `LINHA_DETALHE`, como bola de tênis ou de borracha), mais o ponto de brilho.
    Não usar o desenho de bola de futebol.
  - **lupa:** aro **claro** (cinza-azulado do Blip) com contorno escuro por fora, vidro com um
    brilho só. Tem que ler sobre o escuro.
  - **fio do balão e da pipa:** um traço escuro fino por baixo do fio claro (como o das antenas
    no plano anterior). Tem que ler sobre o branco.
  - **vapor do café:** a mesma ideia (contorno escuro sutil, alfa ~0,25) ou vapor em tom
    cinza-azulado médio. Tem que aparecer no branco sem virar fumaça preta.
  - **tamanho:** a bola tem ~8 px ao lado de um Blip de 64. Avaliar desenhar a bola **maior que
    o raio da física** (`TAMANHO["bola"]`) só se a colisão não ficar visivelmente errada.
    Mudar `BOLA_R` é mudança de física: fora deste plano.
- [ ] Commits: `refactor: adereços no estilo único (grupo N)` e, para as correções de leitura,
  `fix: bola, lupa, fio e vapor legíveis em fundo claro e escuro`.

## Task 4: mãos que leem como mãos e seguram (V6)

**Files:** `blip_desktop/rosto.py` (`MAO_R`), `blip_desktop/corpo.py`,
`blip_desktop/animacao.py` (`_alvo_maos`, gestos), `blip_desktop/cenas.py` (os `segurar` com
`desloc`), `blip_desktop/desenho_aderecos.py` (ponto de pega), `tests/test_animacao.py`,
`tests/test_corpo.py` e um teste novo, `tests/test_maos_seguram.py`.

- [ ] **Forma:**
  - `MAO_R` 1,5 → ~2,1 u;
  - cor clara: um tom entre o aro da cabeça e o membro, ex. (186,194,212), com o contorno do
    estilo;
  - em repouso, metade escondida atrás da base da cabeça (como hoje), para ler como "patinhas"
    e não "rodinhas";
  - conferir em `fundos`.
- [ ] **O aceno não atravessa o visor:**
  - a mão do aceno fica **fora** da cabeça (x ≥ 25,5 u, em arco largo acima da altura dos
    olhos), com amplitude ~1,8 u (hoje 0,8);
  - **antecipação**: nos primeiros ~120 ms, a mão desce um pouco antes de subir;
  - o `Gesto.ACENAR` pede cara FELIZ, se a cena não escolheu outra. Conferir quem chama o
    aceno: a regra 4.1 vale, e uma fala brava com aceno feliz não pode.
  - Revisar os outros gestos com mão sobre o visor (`COMEMORAR`, `DANCAR`, `SEGREDO`, `ROSTO`)
    pela mesma regra: só passa na frente do visor se for de propósito (`ROSTO`, tapar o rosto).
- [ ] **Segurar de verdade:**
  - Cada adereço que vai na mão ganha um `PEGA[nome] = (x, y)` em `desenho_aderecos.py`: o
    ponto, em coordenadas do adereço, onde a mão encosta (a alça da caneca, o cabo da lupa e da
    vassoura, a lombada do livro).
  - O `_na_mao` da janela e o `desenhar_blip` passam a alinhar `PEGA` com o centro da mão.
  - A mão é desenhada **por cima** da alça (a ordem já é essa).
  - Os `desloc` dos `segurar(...)` em `cenas.py` são revistos: o livro com as duas mãos
    (`desloc=(0, 2.6)`) continua com um ponto de pega para cada mão.
- [ ] Teste `test_maos_seguram.py`: para cada adereço de mão (café, livro, lupa, vassoura,
  avião, bola na mão, celular, lanche):
  - renderizar o Blip segurando, no quadro do meio da cena, a 64 px, offscreen;
  - fazer a máscara do adereço sozinho e a da mão sozinha;
  - conferir que as duas **se sobrepõem** em pelo menos ~30% da área da mão.

  É a régua de "segura de verdade".
- [ ] Gerar `cena CAFE`, `LIVRO`, `LUPA`, `VASSOURA` e o aceno, e comparar com o "antes".
- [ ] Commits:
  - `feat: mãos maiores e claras, com contorno`;
  - `fix: aceno fora do visor, com antecipação`;
  - `fix: adereço na mão encaixa no ponto de pega`.

## Task 5: pulo e passo com princípios de animação (V7)

**Files:** `blip_desktop/animacao.py`, `blip_desktop/comportamento.py` (só passar o pouso ao
animador, se ainda não passa), `tests/test_animacao.py`.

As molas de escala e o `impulso(dsx, dsy)` já existem. Usar.

- [ ] **Pulinho** (`pular()`), com `PULO_S` total igual ou no máximo +0,08 s:
  1. **antecipação** de ~80 ms: agacha (`sy` → 0,9, `sx` → 1,06), com `bob` ≥ 0 (não sobe
     ainda);
  2. **subida** esticada (`sy` ~1,06, `sx` ~0,96);
  3. **topo** com ~60 ms de quase pausa (ease no pico, não `sin` puro);
  4. **pouso** com achatamento por `impulso` (`sy` ~0,88, `sx` ~1,1) e volta pela mola.

  As antenas já reagem à aceleração: conferir que elas "chicoteiam" no pouso sem passar do
  limite (`_lim` atual).
- [ ] **Pouso do mundo:** quando o `Comportamento` recebe `"pousou"` do `mundo.passo`
  (`comportamento.py` ~2280), chamar um `animador.pousou(forca)` que dá o mesmo achatamento,
  proporcional à velocidade da queda e com teto. Uma queda alta achata mais que um pulinho.
- [ ] **Passo:**
  - trocar `abs(sin(t·11))·1,2` por um ciclo de passo com **contato** (desce ~0,5 u, `sx`
    1,03) e **impulso** (sobe, `sy` 1,02), com ease;
  - frequência proporcional à velocidade de `andando`;
  - amplitude **igual ou menor** que hoje: é escritório, não desenho animado de sábado;
  - parado (`|andando| < 0,05`): nenhum squash.
- [ ] Testes primeiro:
  - **pulinho:** nos primeiros 80 ms `bob ≥ 0` e `sy < 0,95`; no meio da subida `sy > 1`; logo
    depois do pouso `sy < 0,95`; 0,4 s depois do pouso, `|sy − 1| < 0,02`.
  - **pouso do mundo:** um pouso forte dá mais achatamento que um fraco, e os dois têm teto.
  - **passo:** andando, `sy` oscila; parado, `|sy − 1| < 0,01` (sem squash residual).
  - **dança e comemorar** continuam com o quique deles: não regredir.
- [ ] Gerar `pulo` e `cena BOLA` (pulos e corrida) e comparar.
- [ ] Commit: `feat: pulo com antecipação, esticar e achatar; passo com contato`.

## Task 6: conferência final

- [ ] Gerar tudo em `ferramentas/saida/depois/` e montar antes × depois de:
  - `pecas`;
  - `fundos`;
  - `pulo`;
  - as cenas da Task 0.
- [ ] Pergunta única para cada folha: **parece tudo do mesmo jogo?** Se uma peça destoa, ela
  volta para a Task 2 ou 3.
- [ ] `python ferramentas/admin.py`, 15 min de uso real, conferindo:
  - inventário aberto (ícones e arara);
  - cada adereço na mão em cena;
  - chapéus trocando;
  - pulos e quedas (arrastar e soltar de alto);
  - fundo claro e escuro.
- [ ] CPU parado e em cena: igual ou menor que antes (regra 5). Contorno a mais é traço a mais:
  se subir, medir antes de juntar.
- [ ] `docs/ARQUITETURA.md`: citar o `estilo.py` e o `docs/estilo-visual.md`. Regra 3 do
  CLAUDE.md, "Item novo do inventário": acrescentar "desenho segue `docs/estilo-visual.md`" e
  "tem `PEGA` se vai na mão".
- [ ] `python -m pytest tests -q` verde.

---

## Pontos de atenção

1. **A forma não muda, o acabamento muda.** Se para caber no estilo uma peça precisar mudar
   de forma, parar e mostrar antes.
2. **Tamanhos pequenos:** conferir no tamanho Pequeno das Opções. `LINHA` em u pode ficar
   abaixo de 1 px; se ficar, usar um mínimo de 1 px de verdade, calculado pelo `u` no
   momento de desenhar.
3. **Inventário e arara** usam os mesmos desenhos em outro tamanho: conferir lá também.
4. **Mão e regra 4.1:** gesto com cara forçada (FELIZ no aceno) só quando a cena não pôs
   outra. Reler as falas ditas durante o aceno.
5. **Antialias:** contorno de ~1 px em coordenada fracionária borra. Se borrar demais, testar
   alinhar a largura a 1 px inteiro no `u` atual, sem arredondar as posições (o "nada anda de
   pixel em pixel" do `corpo.py` continua valendo para o movimento).
6. **Testes de pixel são réguas, não juízes.** Se o teste passa e a imagem está ruim, a imagem
   manda.
