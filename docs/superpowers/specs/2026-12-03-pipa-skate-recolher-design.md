# Pipa com linha, skate maior, inventário que fecha e itens recolhidos — design

Data: 2026-12-03. Continua `2026-12-03-inventario-itens-design.md` (já na main).

## Por quê

Brincando com os itens novos, o dono achou quatro coisas que não pareciam certas:
- o skate é pequeno demais para o Blip, e o jeito de colocá-lo em cima seria largá-lo nele;
- tirar um item do inventário e soltá-lo no Blip guarda o item de volta, porque o inventário
  abre colado nele;
- a pipa flutua sozinha, sem linha. Ela deveria ficar caída, como o avião de papel que pousou,
  e só voar empinada por alguém;
- os itens ficam espalhados na tela para sempre.

O objetivo é o Blip parecer dono das coisas dele: usa, brinca, reclama e arruma.

## Objetivos

1. **Skate maior (1,5×)**, e soltar o Blip em cima dele faz ele subir e dar a volta.
2. **Pegar um item do inventário fecha o inventário**, e soltar o item em cima do Blip deixa de guardar.
3. **Pipa empinada por linha**:
   - quem segura a linha é o cursor ou o Blip;
   - parada, ela fica caída no chão;
   - clicar na linha do Blip corta a linha.
4. **O Blip recolhe sozinho** os itens parados no chão há 40 s.

## Fora do escopo

- Conquistas e chapéus (como no design anterior).
- O Blip não pega a pipa sozinho para brincar. Ele só pega para guardar (item 4).
- O skate "anda rápido" e o pulo continuam guardados para depois.

## Contra-objetivos (falharia mesmo funcionando)

- Uma janela que bloqueie cliques na área de trabalho onde não há nada desenhado.
- O Blip arrumar enquanto o dono brinca: recolher um item que acabou de ser solto, ou interromper
  uma cena.
- Recolhimento com ritmo de robô: intervalos iguais entre um item e outro.
- Gastar CPU com tudo parado: as janelas da linha também só repintam quando algo se move
  (`em_repouso`).

## Restrições do projeto (valem para tudo)

- A lógica fica em Python puro; o Qt só desenha e cuida das janelas.
- Os tamanhos escalam com `k = lado/64` (e `u = lado/26`).
- Nenhum timer novo. Janela nova só enquanto a linha existe.
- As cenas terminam limpas (`test_cada_cena_termina`) e um clique cancela.
- Atualizar `LEIA-ME.md` e marcar o que foi feito em `docs/superpowers/ideias.md`.
- O desenvolvimento é guiado por testes, e cada etapa roda `python -m pytest tests -q`. Os GIFs de
  conferência vão para `ferramentas/saida/`.

## Abordagens consideradas (pipa)

O problema: a pipa voa 3–4 corpos acima de quem segura a linha.

- **A — escolhida.** A pipa continua um objeto solto, na janela dela. A linha fica numa janela
  própria, clicável só numa faixa estreita em volta do traço; o resto da janela tem alfa 0, e no
  Windows o clique em pixel transparente passa adiante, como já acontece nas janelas dos itens.
  Reaproveita a física e o desenho da pipa, e a pipa continua clicável.
- B — a pipa vai para a mão do Blip, como o skate vai para os pés. Descartada: a janela do Blip
  teria que crescer 4 corpos para cima e bloquearia cliques.
- C — a pipa e a linha numa janela grande que deixa o clique passar. Descartada: não daria para
  clicar na pipa nem na linha.

O recolhimento segue o padrão do projeto: vira uma cena do diretor, como a do skate. Assim termina
limpa e um clique cancela.

## Design

### 1. Skate maior e o Blip solto em cima

- `SKATE_MEIO` 5,5u → 8,25u. A altura da tábua não muda; as rodas e o desenho escalam no
  comprimento. A `caixa("skate")` cresce junto.
- O ícone do inventário continua cabendo na célula, com a escala de ícone ajustada se preciso.
- **Soltar o Blip em cima do skate:** o dono arrasta o Blip e solta. Na queda, se o skate estiver
  parado no chão e o x do Blip ficar dentro do meio comprimento da tábua, ele sobe e começa a cena
  `SKATE` já montado, sem a caminhada até o skate.
  - O skate precisa ser do inventário e não estar sendo arrastado.
  - Sem skate embaixo, a queda normal não muda.
  - Escolha minha: a checagem é feita quando ele pousa, não na hora de soltar, porque ele cai com
    física.
- Os ajustes da revisão anterior continuam valendo: ao descer, o skate fica ao lado dele; um
  arremesso forte não conta como entrega.

### 2. Pegar um item fecha o inventário

- Ao apertar num item da célula, o item nasce na mão do cursor (como hoje) e o inventário **some
  da vista** (fade de saída normal). A partir daí `zona_guardar` responde sempre False.
- A janela do inventário continua recebendo o mouse até ele ser solto, porque o arrasto começou
  nela. Só depois de soltar ela de fato se esconde.
- O botão direito no item continua guardando. Soltar o item no inventário aberto também, quando o
  item já estava na tela e o inventário foi aberto depois.

### 3. Pipa

**Estados** (lógica pura, em `aderecos.py` e onde mais o plano decidir):

- **Caída** (padrão). Deitada no chão, parada, sem balanço; o losango fica de lado e a cauda
  estendida no chão. É o repouso dela.
- **Caindo** (sem linha, no ar). Desce mais rápido que hoje: arrasto menor, sem o planeio longo,
  só um leve balanço. Ao tocar o chão fica caída. Aproximadamente como o avião quando cai.
- **Empinada** (alguém segura a linha). A pipa persegue um ponto acima e atrás de quem segura:
  - comprimento da linha de 3 a 3,5 lados;
  - "atrás" é contra o movimento de quem segura;
  - balanço de vento e a cauda seguindo, como hoje;
  - quem segura e se mexe faz a pipa subir mais; parado, ela baixa um pouco, mas não cai.
- **Linha solta** (cortada). A pipa cai como na queda, arrastando um pedaço de linha pendurado. A
  ponta livre pode ser agarrada.

**Quem segura a linha:**

- **O cursor.** Arrastar a pipa do inventário, ou agarrar a pipa caída, já é segurar a ponta da
  linha: a pipa sobe e voa acima do cursor.
  - Soltar longe do Blip: a linha some num fade e a pipa cai e fica caída.
  - Soltar devagar encostado no Blip: a mesma regra da entrega do skate, `_perto_do_blip` e
    velocidade abaixo de `ENTREGA_MAX`. Ele assume a linha e começa a cena `PIPA`.
  - Agarrar de novo cria a linha de novo.
- **O Blip.** Cena `PIPA`, a abordagem C escolhida:
  1. corre de 1,5 a 2,5 lados para um lado, com a pipa subindo atrás dele;
  2. para e empina de 12 a 20 s, com puxões a cada 2–4 s (tranco na pipa e braço que puxa) e
     falas às vezes;
  3. recolhe: a linha encurta, a pipa desce até a mão dele, e ele guarda (fade para o
     inventário, como no guardar).
  - Clicar nele cancela: ele solta a linha, a linha some e a pipa cai e fica caída.

**Cortar a linha:** clicar em qualquer ponto da linha enquanto **o Blip** segura.

- A linha se divide no ponto do clique.
- A parte do Blip some num fade de cerca de 0,5 s; ele reage (surpreso) e fala `pipa_cortou`. A
  cena termina limpa.
- A parte presa na pipa vira **linha solta**. A pipa cai arrastando o pedaço; o dono pode agarrar a
  ponta livre e passa a empinar. Se ninguém agarrar até a pipa pousar, o pedaço some num fade.
- Enquanto o cursor segura a linha, não há corte (o mouse já está ocupado).

**A janela da linha:** uma por linha existente, criada e destruída junto com ela.

- Sem moldura, por cima de tudo, sem foco.
- Ocupa o retângulo entre as duas pontas, com folga.
- Desenha a linha curva (ela pende um pouco: uma Bézier quadrática) na cor `COR_FIO`.
- Ao redor do traço há uma faixa de cerca de 6 px × k com alfa 1/255, para receber o clique; fora
  dela o alfa é 0 e o clique passa adiante.
- Repinta só quando uma ponta se move.
- Clicar na faixa corta (se o Blip segura) ou agarra (se é a ponta livre da linha solta).
  - Escolha minha: na linha solta, a faixa inteira agarra, não só a ponta, porque um alvo de 6 px
    na ponta seria difícil de pegar.

### 4. O Blip recolhe o que ficou no chão

- Cada item do inventário na tela conta o tempo **parado no chão** (`em_repouso`, e no chão).
- Qualquer coisa zera a contagem: pegar o item, ele se mexer, ser clicado.
- O balão no teto não conta: só depois que murcha e desce.
- A bomba de tinta não entra, porque estoura sozinha.
- Com **40 s**, o item entra na fila do recolhimento. A fila começa a cena `GUARDAR`
  quando o Blip está acordado, sem cena, no chão, fora da tela cheia e sem botão apertado. É uma
  checagem direta, não um sorteio do diretor, para não depender da sorte.
- **Cena `GUARDAR`:**
  1. anda até o item;
  2. pega (o item some da tela e aparece um instante na mão dele, com a pose de segurar);
  3. reclama com uma fala curta (`guarda_item`, uma chance por item, nem sempre);
  4. o item volta ao inventário (fica disponível de novo no menu).
  - Se o item se mexer ou for pego no caminho, a cena desiste dele sem falar.
  - O clique cancela; o item fica onde estava e a contagem recomeça.
- **Vários itens:** um por cena. Entre o fim de uma e o começo da próxima há uma pausa sorteada
  de 3 a 12 s. Recomeçar a contagem não é preciso; só a pausa.
- **Skate:** antes de guardar o skate, cerca de 40% das vezes ele dá uma volta nele (a cena
  `SKATE`), e só depois guarda. Escolha minha: guardar logo depois da volta, numa segunda
  `GUARDAR` sem esperar mais 40 s.
- **Pipa caída:** ele recolhe como qualquer item, sem empinar.

### 5. Falas novas

Na voz dele: seca e curta, nega o carinho, reclama de tudo, nunca é cruel e mora no PC. Entram em
`falas_desktop.md` (tabela e seções) e em `GATILHOS_SOLTOS` quando forem de objeto.

- `pipa_sobe` (começou a empinar), `pipa_puxao_blip` (no puxão), `pipa_recolhe` (guardando),
  `pipa_cortou` (linha cortada), `pipa_caiu` (soltaram a linha longe dele, às vezes);
- `guarda_item` (recolhendo algo esquecido), `skate_em_cima` (largaram ele no skate).

## Respostas da leitura do construtor

- **Cortar durante o recolhimento:** pode. Enquanto o Blip segura a linha, em qualquer fase da
  cena `PIPA` (corrida, empinar ou recolher), clicar na linha corta. (Escolha minha.)
- **Pipa caída:** substitui a física de flutuar da pipa atual. Não é um modo a mais. Os testes da
  pipa que descrevem o comportamento antigo (desce devagar, plana para o lado) passam a descrever
  o novo. Arrastar do inventário e o ícone continuam como estão, agora com a linha. Nada fica
  salvo em disco, então não há estado antigo para migrar. (Escolha minha.)
- **O que conta para os 40 s:** só itens sem linha e não reservados por uma cena: não estão na
  mão ou nos pés dele, e nenhuma linha some em fade presa a eles. Linha em fade ou cena em curso
  zeram a contagem. (Escolha minha.)
- **Blip solto em cima do skate:** apertar o Blip já cancela qualquer cena, então ao pousar não há
  cena para atropelar. A cena `SKATE` ganha uma entrada "já montado", que pula a caminhada.
- **Clique que passa pelos pixels transparentes:** já funciona no projeto. As janelas dos itens
  dependem disso, como diz a `janela_adereco.py`. Se no teste ao vivo uma faixa com alfa 1/255
  não pegar o clique, o recurso é `setMask` com a faixa.
- **Falas novas:** eu escrevo o texto na voz dele, como no design anterior, e o dono revisa no
  `falas_desktop.md`.

## O que fica para o construtor

- Os números exatos de física (arrasto da queda, mola da pipa empinada, quanto a linha pende),
  dentro do que está descrito; validar nos GIFs.
- Como dividir as cenas `PIPA` e `GUARDAR` em funções e onde a linha vive no estado
  (`Saida.linhas` ou equivalente).
- O desenho da pipa deitada e o fade da linha.
- O plano decide a ordem. Sugestão: inventário fecha, skate maior + Blip em cima, pipa caída e
  linha com o cursor, cena `PIPA` + corte, recolhimento.
