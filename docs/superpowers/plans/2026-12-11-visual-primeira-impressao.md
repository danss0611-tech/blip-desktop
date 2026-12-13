# Visual: primeira impressão (silhueta, idle, balão, caras) — plano de ajuste

> Para quem vai aplicar: siga as tarefas em ordem. Mudança visual se confere **olhando**
> (CLAUDE.md §6): em cada tarefa, gerar as folhas de antes e depois e comparar lado a lado,
> além do teste. Suíte verde e commit pequeno em português a cada tarefa. Passos com
> caixinha (`- [ ]`).

**Origem:** `docs/analise-experiencia.md`, itens V1, V2, V3, V4, V8, V9 e V11.

**Objetivo:** o Blip se lê como personagem em qualquer papel de parede, fica parado sem
parecer máquina e sem pulsar no canto do olho, fala num balão legível em tela clara, e cada
cara que ele faz se distingue a 48–64 px. Nada vermelho piscando nem arco-íris.

**O que não muda** (é o melhor do visual, segundo a análise):
- O conceito visor escuro + olhos-pílula ciano, **sem boca**.
- A troca de humor escondida na piscada, com molas.
- O piscar com intervalo sorteado e a piscada dupla rara.
- As antenas com inércia.
- O **movimento** do balão: pop de mola, letras com fade, atraso elástico e escolha do lado.
- O sono discreto.
- A paleta curta: cinza-azulado e ciano.

**Fora deste plano** (vai para o próximo, "acabamento"): um guia de estilo único para
chapéus e adereços (V5), mãos que leem como mãos e seguram o objeto (V6), antecipação, squash
e stretch no pulo e no passo (V7), e o redesenho de bola, lupa, fio e vapor (V10).

**Tech stack:** Python 3.12, PySide6 (`corpo.py`, `balao.py`, `desenho_*`), lógica pura em
`rosto.py` e `animacao.py`, pytest. Os testes de imagem rodam com `QT_QPA_PLATFORM=offscreen`,
como a `folha.py`.

---

## Decisões que este plano inverte

Registrar cada uma em `docs/superpowers/decisoes-repaginacao.md`: o quê, por quê, e o que
custa se estiver errado.

1. **Balão de "vidro líquido"** (`balao.py:33-46`). Era translúcido de propósito, e o
   inventário usa o mesmo `pintar_vidro`. A decisão "Estética do balão de fala = estética do
   inventário" (`decisoes-repaginacao.md:93`) **continua valendo**: os dois mudam juntos. O
   que muda é o material, e o dono escolheu um **meio-termo** (2026-12-11): com o tema
   **escuro** do Windows o balão continua de vidro, mais leve (alfa ~0,88, aro de luz fino,
   sem lente e sem reflexo); com o tema **claro**, que é o caso que mais pesa no escritório
   (documentos brancos), ele fica opaco e liso. Custo se errado: no tema escuro, sobre um
   papel de parede muito claro, o vidro ainda pode sujar. Se acontecer, subir o alfa do
   escuro, sem tirar o vidro.
2. **LED pulsando sempre e respiração em seno.** O LED passa a ficar fixo em repouso.
3. **Rosto ERRO** (X vermelho + LED vermelho a 4 Hz) e **dança com LED arco-íris**: saem.

---

## Task 0: ferramentas de conferência e imagens de "antes"

**Files:** `ferramentas/folha.py`.

- [ ] Rodar `python -m pytest tests -q` e anotar quantos testes passam.
- [ ] Novo modo na `folha.py`: `python ferramentas/folha.py fundos SAIDA.png [ESCALA]`. Ele
  desenha o Blip em 64 px reais (escala 1, ou 2 para ampliar sem suavizar) sobre 5 fundos:
  - branco (255,255,255);
  - claro do Win11 (220,228,240);
  - cinza poluído com retângulos coloridos sorteados com semente;
  - escuro (32,32,32);
  - azul do Win11 (0,84,166).

  Em cada fundo entram: normal, feliz, triste, bravo, entediado, sonolento, dormindo, mais
  quatro chapéus (gorro, coroa, boné, festa).
- [ ] Novo modo `idle`: `python ferramentas/folha.py idle SAIDA.png`. São 8 s de Blip parado
  em NORMAL, um quadro a cada 0,25 s, numa tira. Abaixo dela vão um gráfico simples do `bob`
  e do `led` no tempo, para ver se tem ritmo mecânico.
- [ ] Gerar e guardar em `ferramentas/saida/antes/` (fora do git, §7):
  - `caras`;
  - `balao`;
  - `fundos` (escalas 1 e 2);
  - `idle`;
  - `cena BOLA`;
  - `cena CAFE`.
- [ ] Commit: `feat: folha.py com fundos (64 px em 5 papéis de parede) e idle`.

## Task 1: silhueta e contraste (V1)

**Files:** `blip_desktop/corpo.py`, `tests/test_corpo.py`.

Hoje o aro claro (200,206,220, `corpo.py:19`) não tem contorno. No branco sobra "um retângulo
preto com olhos". No escuro somem as antenas, as mãos e os pés (`COR_MEMBROS` 120,128,148 e
`COR_LED_APAGADO` 48,54,70).

- [ ] Teste primeiro, em `test_corpo.py`. Renderizar NORMAL a 64 px sobre branco e sobre
  (32,32,32) num `QImage` offscreen:
  - **No branco:** na borda externa da cabeça (o anel de 1 px logo dentro do retângulo da
    cabeça, tirado de `_geo_cabeca`), a luminância média tem contraste ≥ 3:1 contra o branco.
  - **No escuro:** a ponta das antenas e as mãos em repouso têm contraste ≥ 3:1 contra o
    fundo, inclusive com o LED no valor mais baixo de repouso.
  - Calcular o contraste pela fórmula WCAG (luminância relativa) num helper do próprio teste.
- [ ] Mudanças:
  - Nova `COR_CONTORNO = (16, 20, 30)`. Desenhar, **antes** da cabeça, o mesmo retângulo
    arredondado aumentado em `CONTORNO_U = 0.45` u (cerca de 1 px a 64 px) nessa cor. Fazer o
    mesmo nas mãos (círculo com raio `MAO_R + CONTORNO_U`) e nas antenas: um traço escuro de
    `0.8 + 2·CONTORNO_U` por baixo do traço normal, e o LED com aro escuro.
  - **Aro em dois tons:** pintar a cabeça com `QLinearGradient` vertical de
    `COR_CABECA` em cima a `COR_CABECA_BAIXO = (168, 176, 194)` embaixo. Sutil: é volume, não
    brilho.
  - `COR_MEMBROS` → (150, 158, 178).
  - `COR_LED_APAGADO` → (78, 86, 106).
  - Conferir se `desenho_chapeus.py` e `chapeu_cabeca.py` não dependem do tamanho exato da
    cabeça. O contorno fica **fora** da geometria e não muda `CAB_*`.
- [ ] Gerar `fundos` e `caras` de novo e comparar com o "antes". Ele tem que ler como
  personagem no branco **e** no escuro.
- [ ] Commit: `feat: contorno e aro em dois tons (o Blip não some no fundo claro)`.

## Task 2: idle orgânico e LED quieto (V3)

**Files:** `blip_desktop/animacao.py`, `tests/test_animacao.py`.

Hoje, para sempre: respiração em seno puro de 1,9 s com `RESPIRA_U = 0.8`
(`animacao.py:353`), antenas em seno ±5° (`:375`, `bal_base`) e LED em
`0.6 + 0.35·sin(2,2 t)` (`_led`, `:461`). A visão periférica pega a luz pulsando, e o período
exato denuncia que é programa.

- [ ] Testes primeiro:
  - **LED quieto:** em NORMAL, parado, sem falar, por 20 s: `max(led) - min(led) ≤ 0.05`.
  - **LED acende ao falar:** com `silaba()` o LED sobe e depois volta (como já é).
  - **Respiração não periódica:** em 60 s de NORMAL, os intervalos entre picos do `bob` variam
    (desvio-padrão ≥ 0,3 s), e há trechos de "segura" em que `bob` fica parado
    (|Δbob| < 0,01 u) por ≥ 0,4 s. Usar semente.
  - **Amplitude menor:** pico a pico do `bob` em repouso ≤ 1,2 u (hoje 1,6).
  - **Antenas só por inércia:** parado e sem gesto, |balanço| ≤ 1,5° depois de 3 s.
- [ ] Mudanças:
  - **Respiração assimétrica:** um ciclo próprio com inspira (35%, ease-out), expira (45%,
    ease-in-out) e segura (20%, parado). A duração de cada ciclo é sorteada em 2,6–4,2 s com
    o `rng` do Animador. `RESPIRA_U = 0.55`. O sono mantém o ciclo dele (`ZZZ_CICLO_S`),
    também com o "segura".
  - **`_led`:** o padrão vira `0.6` fixo. Mais estes casos:
    - ANIMADO, 0.85 fixo;
    - PENSANDO, 0.3 com uma piscada lenta a cada ~2 s (não 3 Hz);
    - DORMINDO, mantém o pulso lento e fraco (é o "standby" e não incomoda);
    - ERRO, ver Task 5.
  - **`bal_base`:** tirar o `sin(t·1,7)·5`. Para não ficar duro, um desvio pequeno de no
    máximo ±1° que muda devagar: um valor sorteado a cada 3–6 s e seguido pela mola que já
    existe. A dança mantém o balanço dela.
- [ ] Gerar `idle` de novo e comparar os gráficos de `bob` e `led` com o "antes".
- [ ] Medir CPU parado (Gerenciador de Tarefas, `python ferramentas/admin.py`): não pode
  subir. Se o "segura" permitir, anotar em `ideias.md` a chance de baixar quadros em repouso
  (regra 5).
- [ ] Commit: `feat: respiração orgânica, LED fixo em repouso, antenas só por inércia`.

## Task 3: balão legível — vidro leve no escuro, opaco no claro (V4)

**Files:** `blip_desktop/balao.py`, `blip_desktop/inventario.py` (só se precisar: ele usa o
`pintar_vidro`), `blip_desktop/sinais_win.py` (ou onde o app já lê o Windows),
`blip_desktop/config.py`, `blip_desktop/opcoes.py`, `blip_desktop/textos/pt-BR.json`,
`tests/test_balao*.py`, `tests/test_opcoes.py`, `tests/test_config.py`.

Hoje o `VIDRO_ALFA` é 0.72, com lente, reflexo, aro em degradê e sombra de 3 px borrada. Em
tela clara vira um cinza lamacento, com o texto da janela de trás aparecendo. O pensamento sai
em itálico (168,178,200) sobre esse vidro, com pouco contraste.

- [ ] Testes primeiro:
  - **Contraste:** para cada tema, `contraste(COR_TEXTO, fundo) ≥ 7` e
    `contraste(COR_TEXTO_PENSA, fundo) ≥ 4.5`. O fundo é a cor do balão composta sobre o pior
    caso: branco no tema escuro, preto no claro. É esse teste que segura o vidro do escuro:
    com o alfa 0,88 sobre branco, o texto ainda tem que passar.
  - **Material por tema:** no escuro, `0.85 ≤ alfa ≤ 0.92` (vidro leve); no claro,
    `alfa ≥ 0.96` (opaco).
  - **Escolha do tema** (função pura, ex.: `tema_balao(opcao, windows_claro)`):
    - "auto" com o Windows claro dá "claro";
    - "auto" com o Windows escuro, ou sem leitura (`None`), dá "escuro";
    - "claro" e "escuro" forçam.
  - **Config:** a opção nova tem padrão "auto" e um valor inválido cai em "auto".
- [ ] Mudanças:
  - Em `balao.py`, as cores viram duas paletas num dicionário (`PALETAS = {"escuro": ...,
    "claro": ...}`):
    - **escuro (vidro leve):** fundo (24,28,40), alfa 0.88, texto (238,241,248), pensamento
      (205,212,228), aro de luz fino em cima (o `ARO_*` de hoje, mais discreto);
    - **claro:** fundo (248,249,252), alfa 0.97, texto (24,28,40), pensamento (70,78,96),
      contorno (0,0,0,0.18).
  - `pintar_vidro`, nos dois temas:
    - tirar a lente e o reflexo (`LENTE_*`, `REFLEXO_ALFA`), que são o que mais "brilha" e
      muda com o que passa atrás;
    - **escuro:** fica o aro de luz fino em cima (o charme do vidro) e o contorno escuro fino
      por fora;
    - **claro:** só um contorno único de 1 px, sem aro de luz;
    - sombra curta e nítida: `SOMBRA_DY = 1.5`, alfa 0.22, sem os traços em leque;
    - manter o raio, o bico, a nuvem e toda a geometria.
  - O pensamento sai em itálico na cor nova. A nuvem com a mesma sombra curta.
  - **Folga entre o bico e as antenas:** 3–4 px entre a ponta do bico e o LED mais alto (hoje
    encosta). Achar onde o app calcula a posição (`posicao_balao` e quem a chama) e somar a
    folga do lado "cima". Conferir no modo `balao` da folha.
  - **Tema do Windows:** ler `HKCU\Software\Microsoft\Windows\CurrentVersion\Themes\Personalize`,
    valor `AppsUseLightTheme` (1 = claro). Só leitura, só esse valor. Ler ao abrir e depois no
    ritmo lento dos sinais (≤ 1×/min, nunca por quadro, regra 5). Fora do Windows ou se falhar:
    `None`.
  - **Opção** `tema_balao` em Opções, com "Automático / Escuro / Claro". Rótulos em
    `pt-BR.json` (`opcoes.tema_balao`, `opcoes.tema_auto`, `opcoes.tema_escuro`,
    `opcoes.tema_claro`). Segue o padrão das opções que já existem em `opcoes.py`.
  - O inventário segue o mesmo tema (mesma função de pintar).
- [ ] Gerar `balao` de novo nos dois temas, sobre fundo claro e escuro, e comparar.
- [ ] Registrar a decisão 1 em `decisoes-repaginacao.md`.
- [ ] Commit: `feat: balão com vidro leve no tema escuro e opaco no claro (automático)`.

## Task 4: caras que se distinguem (V2)

**Files:** `blip_desktop/rosto.py`, `blip_desktop/corpo.py` (se uma forma nova precisar de
desenho), `blip_desktop/animacao.py` (só a cor do olho do INDISPOSTO),
`tests/test_rosto.py` e um teste novo, `tests/test_caras_distintas.py`.

São 26 humores, e a 64 px vários grupos ficam iguais:
- ENTEDIADO / SONOLENTO / INDISPOSTO;
- SURPRESO / PEGO / ANIMADO / BRILHO / ENCANTADO;
- ORGULHOSO / RECUSANDO;
- ATENTO ≈ NORMAL;
- TRISTE lê como BRAVO invertido.

**Não apagar valores do `Humor`.** Eles são usados pelas marcas `[nome]` das falas, pela tabela
de `reacoes.py` e pelo código. Mudar o **desenho** e, onde o sentido é o mesmo, fundir no
desenho.

- [ ] Teste primeiro (`test_caras_distintas.py`):
  - Renderizar cada humor a 48 px, offscreen, depois de 40 passos do Animador (como a
    `folha.py caras`).
  - Medir a diferença de pixels **só no visor** e nas antenas. Fração de pixels com
    |Δluminância| > 0,15.
  - A régua é o par NORMAL × FELIZ. Cada par desta lista tem que diferir pelo menos **60%**
    da régua:

    ```
    (ENTEDIADO, SONOLENTO), (ENTEDIADO, INDISPOSTO), (SONOLENTO, INDISPOSTO),
    (SURPRESO, PEGO), (SURPRESO, ANIMADO), (PEGO, ANIMADO), (ANIMADO, ENCANTADO),
    (SURPRESO, ENCANTADO), (ORGULHOSO, RECUSANDO), (NORMAL, ATENTO), (TRISTE, BRAVO)
    ```

  - Deixar a lista de **fundidos de propósito** explícita no teste. Esses pares não precisam
    diferir: `(BRILHO, ENCANTADO)`.
- [ ] Direção do desenho. Diferenciar por **forma** (olho, pálpebra, antenas, compressão da
  cabeça), não por décimos. Os números a seguir são ponto de partida; iterar olhando a folha.
  - **ENTEDIADO:** pálpebra reta e baixa, olhando de lado (`virar` ~0,55, olhar para fora),
    antenas meio caídas para o mesmo lado.
  - **SONOLENTO:** pálpebras pesadas e baixas, cabeça afundada (`sy` 0,93), antenas caídas para
    os dois lados (`queda` 1). Na animação, piscada lenta (já existe o intervalo, só alongar).
  - **INDISPOSTO:** olhos menores, cor do olho dessaturada para (150,185,195) pelo `cor_olhos`
    do quadro, antenas murchas e assimétricas.
  - **SURPRESO:** olhos **redondos** e menores ("o o", `w == h` ~3,2), cabeça esticada (`sy`
    1,08), antenas retas para cima.
  - **PEGO:** olhos grandes e altos, cabeça encolhida para baixo (`sy` 0,94, `sx` 1,04), antenas
    para trás. Já congela o `bob`: manter.
  - **ANIMADO:** olhos em arco (^ ^) maiores que os do FELIZ, mais o quique que já existe.
  - **ENCANTADO:** olhos grandes com dois pontos de brilho e corar. O BRILHO passa a desenhar
    igual ao ENCANTADO (fundido).
  - **ORGULHOSO:** olhos fechados em arco para baixo (∩, contente consigo), queixo erguido
    (`sy` 1,05, olhar para cima), antenas para trás.
  - **RECUSANDO:** olhos fechados retos e a cara virada (`virar` 0,7), antenas para o lado
    oposto.
  - **ATENTO:** olhos um pouco maiores e mais altos que o NORMAL, antenas eretas (já tem o LED
    0,9).
  - **TRISTE:** olhos menores e mais baixos, com o canto de dentro levantado (o oposto do
    BRAVO, que tem a pálpebra de dentro baixa), antenas caídas e cabeça um pouco afundada.
- [ ] **Rubor (V11):** as barras rosadas na base do visor parecem boca. Passar a elipses mais
  altas e para fora, logo abaixo dos olhos (`corpo.py:122-126`).
- [ ] Gerar `caras` de novo, a 36, 48 e 64 px, e comparar com o "antes". Conferir as cenas
  que mais usam essas caras: `cena LIVRO` (sonolento), `OCASIAO:app_editor` e tonto.
- [ ] Reler as marcas `[nome]` das falas que usam as caras mudadas (regra 4.1, ponto 2). Uma
  fala de orgulho com `[orgulhoso]` agora sai de olho fechado: conferir se ainda combina.
- [ ] Commit: `feat: caras que se distinguem a 48 px (11 pares separados, brilho = encantado)`.

## Task 5: nada de alarme nem arco-íris (V8)

**Files:** `blip_desktop/rosto.py`, `blip_desktop/corpo.py`, `blip_desktop/animacao.py`,
`blip_desktop/desenho_chapeus.py`, `tests/test_sem_eventos_assustadores.py`.

- [ ] Testes primeiro, em `test_sem_eventos_assustadores.py` (o motivo já está no docstring de
  lá):
  - Nenhum humor desenha em `COR_ERRO`: renderizar todos e conferir que nenhum pixel do visor
    ou do LED fica "vermelho alarme" (R > 200, G < 110, B < 110).
  - O LED não pisca rápido em humor nenhum: em 5 s, nenhuma alternância de mais de 0,5 em
    menos de 0,3 s.
  - A dança não muda o matiz do LED: a cor fica a dos olhos.
  - O boné (`bone_cutuque`) não tem o X vermelho.
- [ ] Mudanças:
  - **ERRO:** olhos em espiral, ou um olho maior que o outro em ângulo, na cor normal dos olhos,
    antenas tortas, LED fixo baixo. Lê como "tonto", não como "falha". Achar com grep onde o
    ERRO é pedido (`reacoes.py`, cenas, marcas `[erro]` nas falas) e confirmar que a leitura
    "tonto" serve em todos.
  - `COR_ERRO` sai de `corpo.py` e `animacao.py`. Se outra coisa usar (a bomba de tinta?),
    conferir com grep antes de apagar.
  - **Dança:** tirar `arco_iris`. O LED fica na cor dos olhos e sobe a 1,0 no tempo da
    batida (o `sin(t·8)` que já move o corpo). Apagar `arco_iris` se não sobrar uso.
  - **Boné:** trocar o X vermelho por um símbolo neutro na cor do boné, um pouco mais claro (uma
    estrela pequena ou um raio). Também pode ser um "B". Não pode lembrar botão de fechar nem
    alerta.
- [ ] Gerar `caras`, `fundos` e `cena DANCAR` (ou o nome do evento de dança) e comparar.
- [ ] Commit: `fix: sem vermelho de alarme e sem arco-íris (erro vira tonto)`.

## Task 6: sombra de contato (V9)

**Files:** `blip_desktop/corpo.py`, `blip_desktop/animacao.py` (se o `Quadro` precisar de um
campo), `tests/test_corpo.py`.

Hoje ele flutua sobre a barra de tarefas no fundo claro.

- [ ] Teste: com o Blip no chão, há pixels escurecidos logo abaixo da base (`BASE_U`). No meio
  do pulo, a área escurecida é menor que no chão. Voando de hélice, não há sombra.
- [ ] Mudança: elipse preta com alfa 0,16, largura ~70% da cabeça e altura ~1,2 u, centrada
  em `BASE_U + 0.3`. Ela encolhe e clareia com a altura do pulo (o `bob` negativo) e some com a
  hélice. Desenhar primeiro, antes das antenas. Fica dentro do quadro de 26 u: conferir que
  a janela não corta.
- [ ] Conferir em `fundos` (no branco tem que ancorar; no escuro quase não aparece, e está
  certo) e numa `cena BOLA` (pulos).
- [ ] Commit: `feat: sombra de contato sutil (ele pisa no chão)`.

## Task 7: textos miúdos (V11)

**Files:** `blip_desktop/inventario.py`, `blip_desktop/desenho_aderecos.py`.

- [ ] A fonte do inventário passa de 6,5 pt (`inventario.py:97`) para pelo menos 8 pt. Conferir
  que os rótulos cabem no carrossel. Se não couberem, encurtar o rótulo no `pt-BR.json`, não a
  fonte.
- [ ] "SKATE" escrito em 3 px na caixa da pista (`desenho_aderecos.py:555`) é string visível no
  desenho (fere a regra 4) e é ilegível. Trocar por um ícone desenhado: a silhueta de um skate
  com duas rodinhas.
- [ ] Conferir com `python ferramentas/folha.py solto SAIDA.gif caixa` e com o inventário
  aberto no `admin.py`.
- [ ] Commit: `fix: fonte do inventário legível e caixa da pista sem texto`.

## Task 8: conferência final

- [ ] Gerar tudo de novo em `ferramentas/saida/depois/` e montar uma folha antes × depois (pode
  ser um modo `comparar` na `folha.py`, ou só lado a lado à mão).
- [ ] `python ferramentas/admin.py`: 15 min de uso real, com tema claro e escuro do Windows e
  dois papéis de parede (um claro, um escuro). Conferir:
  - ele se lê como personagem nos dois;
  - não tem nada piscando no canto do olho;
  - o balão é legível sobre um documento branco;
  - as caras novas aparecem nas cenas certas;
  - os chapéus ainda encaixam (o contorno não pode criar degrau entre chapéu e cabeça).
- [ ] CPU parado igual ou menor que antes (regra 5).
- [ ] Atualizar o `LEIA-ME.md` se ele falar de "vidro" ou do LED, e o `docs/ARQUITETURA.md` se
  `balao.py` ganhou paletas.
- [ ] Anotar em `docs/superpowers/ideias.md` o plano seguinte ("acabamento": V5, V6, V7, V10).
- [ ] `python -m pytest tests -q` verde.

---

## Pontos de atenção

1. **Testes de pixel são réguas, não o juiz.** O juiz é olhar a folha. Se um teste de
   contraste ou de distinção passar e a imagem continuar ruim, a imagem manda: ajustar o
   desenho e, se for o caso, o limite do teste para cima, nunca para baixo.
2. **Contorno e chapéus:** os chapéus têm contorno próprio e grosso (0,5 u). O contorno novo
   da cabeça fica embaixo do chapéu e não pode aparecer como uma linha dupla na aba. Conferir
   os 4 chapéus em `fundos`.
3. **Tamanho Pequeno:** conferir também o menor tamanho que as Opções oferecem, além do Médio
   (64). O contorno de 0,45 u pode ficar fino demais ali. Se ficar, usar um mínimo de 1 px.
4. **Balão no inventário:** a mesma pintura. Abrir o inventário no `admin.py` nos dois temas.
5. **Cara mudou de forma → fala pode ficar estranha.** A regra 4.1 vale: reler as marcas das
   caras mudadas.
6. **`Humor.PISCANDO` e `Humor.CARREGANDO`** são internos (piscada e atualização). Ficam fora
   do teste de distinção.
