# Inventário com carrossel e quatro itens novos — design

Data: 2026-12-03. Conquistas e chapéus ficam para outra conversa.

## Intenção

O inventário do botão direito (bola, livro, avião) ganha uma seta para navegar e quatro
brinquedos novos: **balão, skate, pipa e bomba de tinta**. Cada item novo é tão vivo quanto os
de hoje: sai do menu na mão do mouse, cai com física (arremessado, voa), responde ao clique e
volta ao inventário (botão direito nele ou soltando em cima da caixinha aberta). O Blip comenta
na voz dele. Isto prepara as conquistas, que depois vão liberar itens raros e temporários: o
código precisa receber item novo barato.

## Metas, não-metas, antimetas

- **Metas:** carrossel com sempre 3 itens; 4 itens com física, desenho, clique, falas; o Blip
  anda de skate (entregue ou sozinho); manchas de tinta que somem.
- **Não-metas:** conquistas, chapéus, itens raros; skate rápido e com pulo; o Blip ficar pintado;
  brinquedos interagindo entre si (a bola derrubar o livro etc.).
- **Antimetas (falhou mesmo funcionando):** algo que bloqueie clique no desktop (a mancha
  principalmente); o Blip preso a 60 quadros/s com tudo parado (balão e pipa precisam assentar);
  cena que não termina limpa ou que o clique não cancela; falas fora da voz (seco, afeto negado,
  nunca cruel, mora no PC).

## Restrições do projeto

Lógica em Python puro e testável sem Qt; Qt só no desenho e nas janelas. Medidas escalam com
`k = lado / 64` (e `u = lado / 26` no desenho). Peso: ~5% de um núcleo parado; nada de janela
ou timer a mais além das manchas; quadros só quando algo se mexe (`em_repouso`). Toda fala
nova é um gatilho em `falas_desktop.md` (tabela no topo; `test_todo_gatilho_do_codigo_tem_fala`).
Cenas terminam limpas (`test_cada_cena_termina`). Há mudanças não commitadas do passeio voando:
não desfazer.

## Abordagens consideradas

- **A. Seguir o padrão atual** (ramos `isinstance` em `clicar_solto`, `soltar_solto`,
  `_saida_aderecos`, `pegar_do_menu`): menor diff, mas `comportamento.py` (1046 linhas) cresce
  a cada item e os itens das conquistas repetem o trabalho.
- **B. Arrumação primeiro, depois os itens (escolhida pelo dono).** Cada objeto solto sabe se
  mostrar e responder, e devolve avisos; o cérebro fica genérico. Custa uma etapa sem mudança
  de comportamento, mas cada item novo vira "classe + desenho + falas".
- **C. Arquivo separado só para os novos:** dois estilos convivendo. Descartada.

## Decisões

### 0. Arrumação (etapa sem mudança visível)
Na base `_Pegavel` (em `aderecos.py`), métodos com padrão neutro que cada item sobrescreve:
- `clicar(gx, gy)` — o que o clique faz (peteleco, derrubar, abrir...).
- `ao_soltar()` — chamado depois de `soltar()` na mão do mouse (o avião decide planar ou cair).
- `estado_desenho() -> dict` — as chaves extras para `desenhar_adereco` (hoje montadas com
  `isinstance` em `_saida_aderecos`).
- `avisos() -> list[tuple]` — esvaziada pelo cérebro a cada passo. Formatos:
  `("fala", gatilho, chance)`, `("mancha", x, y, cor)`, `("acabou",)` (o item terminou:
  some e volta ao inventário, sem a fala `inv_guarda`).
- Um registro `FABRICAS: dict[nome, (rotulo, fabrica(gx, gy, u, k, area))]` em `aderecos.py`
  substitui o `if/elif` de `pegar_do_menu`; `NOMES_MENU` passa a ser a ordem do carrossel,
  derivada dele. As falas que hoje saem do cérebro (`bola_peteleco`, `aviao_caiu`, `aviao_voou`,
  `livro_abriu/fechou`, `livro_bateu`, `jogou`) passam a sair como aviso, mantendo chances e a
  regra "só os do menu" (o cérebro filtra `fala` de objetos que não são `do_menu`, como hoje).
- A suíte atual tem de passar sem mudança de expectativa.

### 1. Menu com carrossel
- Ordem: bola, livro, avião, balão, skate, pipa, bomba de tinta. 3 células visíveis do tamanho
  de hoje; uma seta pequena de cada lado (`‹ ›`). Cada clique anda **um** item; a lista dá a
  volta (circular). A rodinha do mouse em cima da caixa faz o mesmo.
- Troca desliza (~0,15 s). A posição do carrossel é lembrada enquanto o app está aberto (não
  vai para a config).
- Lógica em Python puro (ex.: `Carrossel(n_itens, visiveis=3)` com `andar(+1/-1)`, `visiveis()`
  → índices, e o deslocamento animado), testada sem Qt.
- **Fecha ao se afastar:** mouse a mais de ~150 px × k da caixa fecha na hora (com o fade de
  saída). O fecha-sozinho de 5 s continua como reserva. Com um item na mão, nunca fecha.
- Clicar nas setas conta como uso (zera o ocioso).

### 2. Balão de festa
- Gravidade invertida (sobe), balanço lateral suave, quica mole no teto da área de trabalho
  (`area[1]`) e nas paredes. Barbante pendurado que acompanha com atraso.
- **Assenta:** uns 4 s encostado no teto e quase parado → para de balançar e fica `em_repouso`.
- Arrastado: segue a mão, barbante balançando. Arremessado: vai, desacelera com arrasto alto
  (é leve) e volta a subir.
- Clique: estoura (confete curto desenhado na própria janela, ~0,5 s) e avisa `("acabou",)` →
  volta ao inventário. Falas: `inv_balao`, `balao_estourou`.
- **Murcha e desce (escolha do dono):** o teto é a faixa das barras de título e abas; o balão
  não pode ficar ali para sempre tapando cliques. Depois de ~30 s no teto, ele murcha aos poucos
  (encolhe um pouco, perde o brilho) e desce devagar até o chão, onde fica parado como os
  outros, `em_repouso`. Murcho, o clique ainda estoura. Arrastado de novo, continua murcho (não
  volta a subir); guardado e tirado do menu outra vez, vem cheio.

### 3. Skate
- Tábua com rodinhas, pouco atrito no chão; arremessado, desliza longe; bateu na parede: volta
  girando a tábua (uma volta em torno do eixo, só visual) e perde velocidade.
- Clique: "kickflip" — pulinho com a tábua girando, cai de rodas para baixo.
- **Entregar ao Blip:** soltar o skate a menos de ~1 corpo do Blip (no chão ou em cima dele),
  com o Blip livre, acordado e no chão → começa a cena `SKATE`. "No chão" é só o estado
  `"chao"` do `mundo` (o chão da área de trabalho); em cima de uma janela (`"janela"`) não
  vale, nem para entregar nem para o evento sozinho. Skate arremessado que só passa
  por ele: susto, sem cena. Blip dormindo, em cena ou fora do chão: o skate só cai; às vezes
  fala `skate_depois`.
- **Sozinho:** `Evento.SKATE` no catálogo (ato, grupo "adereco", peso como os adereços). Só
  permitido quando há um skate do menu parado no chão e o Blip está no chão (o `_contexto`
  tira o evento de `permitidos` caso contrário).
- **Cena `SKATE`:** (se veio sozinho, anda até o skate) → recolhe o solto e desenha o skate nos
  pés → desliza de um lado a outro na velocidade de andar, corpo balançando, ~6–10 s → desce, o
  skate volta a ser solto ao lado dele (ainda fora do inventário). Fala no começo/fim
  (`skate_sobe`, `skate_desce`). Clicar no Blip cancela: o `finally` desce e devolve o skate
  solto no lugar. **Sem** andar rápido e sem pulo nesta rodada.
- Falas soltas: `inv_skate`, `skate_kickflip`, `skate_depois`.

### 4. Pipa
- Leve: solta parada, desce flutuando com balanço, mais devagar que o avião; arremessada,
  plana para o lado do arremesso. Cauda (laços) que ondula enquanto se move e para no chão.
- Arrastada: voa atrás do cursor com atraso (mola), inclinada pelo vento do movimento.
- Clique no ar: puxão para cima (sobe um pouco e volta a flutuar). No chão: um pulinho.
- Falas: `inv_pipa`, `pipa_voou`, `pipa_puxao`.

### 5. Bomba de tinta
- Bolinha com tampa/pavio-de-tinta, física como a bola mas sem quique.
- **Estoura** ao bater no chão ou na parede acima de uma velocidade mínima, ou ao ser clicada.
  Solta parada no chão: não estoura. Ao estourar: aviso `("mancha", x, y, cor)` e `("acabou",)`
  → a bomba volta ao inventário.
- Acertou o Blip (estourou a menos de ~1 corpo dele): a mancha fica no chão ao lado e ele fala
  `tinta_quase`. Ele não fica pintado.
- **Mancha:** janela própria por mancha (`Qt.WindowTransparentForInput` desde a criação, só do
  tamanho da mancha), forma irregular determinística por semente, cor de uma paleta de 5.
  Parada ~6 s (sem quadros), depois fade de 1 s. No máximo 3 ao mesmo tempo (a 4ª apaga a
  mais antiga). A lógica do tempo e do limite fica em Python puro (o cérebro expõe
  `Saida.manchas`); a janela só desenha.
- Falas: `inv_tinta`, `tinta_estourou`, `tinta_quase`.

### Comum a todos
- Um de cada na tela (regra atual de `nomes_fora`); item temporário que "acabou" libera o ícone.
- `caixa(nome)` por item (pipa e balão mais altos por causa de cauda e barbante).
- Cada item novo tem `parada` correta para o modo de repouso.

## Etapas e conferência

0. Arrumação. 1. Carrossel. 2. Balão. 3. Skate (objeto, depois a cena). 4. Pipa. 5. Bomba de
tinta e manchas. Suíte inteira a cada etapa (`python -m pytest tests -q`). GIF de conferência
de cada item com `ferramentas/folha.py` (ganha um modo para um solto: soltar/arremessar/clicar,
e um para a cena `SKATE`). Atualizar `LEIA-ME.md` (tabela "Com o mouse" e lista do inventário)
e marcar feito em `docs/superpowers/ideias.md`.

## Escolhas que fiz (para o dono conferir)
- Distância que fecha o menu: ~150 px × k da caixa; o fecha de 5 s fica como reserva.
- Posição do carrossel lembrada só enquanto o app está aberto; troca desliza em ~0,15 s.
- Balão: assenta no teto em ~4 s, murcha depois de ~30 s; murcho não volta a subir.
- Skate: entregar = soltar a menos de ~1 corpo do Blip; clique dá kickflip; volta de 6–10 s.
- Pipa: clique no ar dá puxão para cima.
- Bomba: solta parada não estoura; clicada estoura; acertou o Blip, mancha ao lado e fala.
- Mancha: 6 s parada + 1 s de fade, no máximo 3, paleta de 5 cores.

## Deixado para quem constrói
Constantes de física, desenho exato de cada item, texto das falas (na voz), a paleta da tinta,
o formato do confete e a forma da mancha, e o novo modo do `folha.py`.
