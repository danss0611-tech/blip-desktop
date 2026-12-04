# Rabisco e papel de presente — design

Data: 2026-12-04

## Por quê

O correio entre Blips (carta, caixa, aviãozinho) já leva papel escrito e objetos do inventário.
Faltam coisas **feitas por quem manda** e um jeito de transformar a caixa num **presente**.
Dois objetos novos:

1. **Rabisco** — um bilhetinho desenhado em poucos segundos, com o mouse.
2. **Papel de presente** — jogado numa caixa fechada, embrulha a caixa, que vira presente. Quem
   recebe rasga o papel antes de abrir.

Ideia descartada nesta rodada: a fita cassete com link do Spotify (fica para depois, se voltar).

## Objetivos

- Rabiscar é **rápido**: abrir, riscar, fechar. Nada de pixel art caprichada.
- O rabisco viaja na **caixa e na carta**; quem recebe vê o desenho de quem mandou.
- Embrulhar é **físico**, como o resto do Blip: arrastar o papel de presente até a caixa.
- Abrir um presente é uma pequena cena: o papel rasga, os pedaços voam, depois as abas abrem.

## Não-objetivos

- Ferramentas de desenho (balde, formas, desfazer em vários passos, zoom, mais de 5 cores).
- Editar o rabisco que veio de outro Blip (rabiscar por cima numa cópia fica para depois).
- Embrulhar outra coisa que não a caixa (carta, objetos soltos).
- Mensagem/cartão no presente (dá para pôr um papel dentro da caixa).

## Anti-objetivos (seria um fracasso mesmo funcionando)

- Um Blip de **versão antiga** perder o que veio num presente. Ele tem de receber uma caixa
  comum com tudo dentro.
- Um dado de rede malformado (rabisco gigante, valor fora da faixa, campo estranho) travar,
  pesar ou desenhar lixo: tudo de fora passa por `conferir`, como hoje.
- Rabiscar parecer uma janela de programa de desenho em vez de um balão do Blip.

## Como é hoje (o que isto toca)

- `correio.py`: `OBJETOS` registra o que cabe na caixa (`salvar` / `conferir` / `criar`);
  `NA_CARTA` diz o que cabe na carta (hoje só `papel`); `para_envio(objetos, tipo)` monta o
  corpo `{"v", "tipo", "objetos"}`; `conferir_tipo` trata tipo desconhecido como `"carta"`.
- `aderecos.py`: `Papel`, `Carta`, `CaixaPapelao` (base `_Assenta`); `FABRICAS` é o inventário,
  na ordem do carrossel.
- `desenho_aderecos.py`: um `_nome(p, estado)` por adereço; `_folha` desenha a folha.
- `balao_form.py`: `BalaoForm.abrir(..., campo=None|"linha"|"texto", acoes=...)`; fechar
  entrega o texto (`ao_escolher("fechar", texto)`).
- `comportamento.py`: um solto do inventário (`do_menu`) jogado em cima de uma carta/caixa
  aberta entra nela (`_por_dentro`, quando `correio.cabe(o.nome)`); o menu do clique vem de
  `o.menu` (`"escrever"`, `"destinos"`), e o app abre o balão (`app.py`, `tipo == "escrever"`
  → `comp.escrever_papel`). `chegou_carta(de, itens, tipo)` faz a coisa cair do alto.
- `falas_desktop.md`: grupos `## nome` (ex.: `carta_chegou`, `caixa_abriu`).

## Abordagens consideradas (para o presente)

- **A. Marca na caixa (escolhida).** O envio segue `"tipo": "caixa"` e ganha
  `"presente": {"estampa": n}`. Blip antigo ignora a chave e recebe uma caixa comum. Reaproveita
  chegada, pouso e espalhar da `CaixaPapelao`; o rasgar é uma etapa antes das abas.
- **B. Tipo de envio novo `"presente"`.** Descartada: o Blip antigo trata tipo desconhecido como
  carta, e a carta só aceita papel — o resto do presente sumiria. Também duplica a caixa.
- **C. Papel de presente como objeto dentro da caixa.** Descartada: embrulho por dentro não faz
  sentido visual e as abas abririam antes de rasgar.

Para o rabisco a forma foi escolhida na conversa: **rabisco rápido** (traço livre) em vez de
pixel art com grade.

## Rabisco

### O objeto
- Item novo no inventário: **"Rabisco"** (`nome = "rabisco"`), uma folhinha quadriculada de
  bloquinho. Física igual ao `Papel` (cai balançando, assenta). Fica em `FABRICAS` logo depois
  de `papel`.
- Estado: `pontos` — grade **48 × 32**, cada ponto um valor **0..5** (0 = vazio, 1..5 = as 5
  cores da tinta, `N_CORES_TINTA`); `de` (nome de quem mandou, vazio se é daqui).
- Na tela, a folha mostra o rabisco em miniatura (cada ponto vira um quadradinho; dentro da
  folha de 7×9 u cabe com margem). Folha em branco: só o quadriculado.
- `menu = "rabiscar"`. Clique esquerdo dá o pulinho, como o papel; o balão abre pelo mesmo
  caminho do papel (o pedido de menu → o app).

### Desenhar (balão)
- `BalaoForm.abrir` ganha `campo="rabisco"` com um widget de área de desenho no lugar do texto.
  Mesmo vidro, mesmo título ("Rabisco"), largura do balão (`LARGURA` 260): a área ocupa a
  largura toda, proporção 3:2 (cada ponto ≈ 5 px).
- Arrastar com o botão esquerdo risca com a cor escolhida; o traço liga os pontos do movimento
  (sem buracos quando o mouse anda rápido) e tem espessura de 1 ponto da grade.
  Botão direito apaga (borracha) — além do botão de borracha.
- Embaixo, lado a lado: as **5 cores** (bolinhas), **borracha**, **limpar**, **Pronto**.
  A cor escolhida fica marcada. Começa na cor 1.
- Pronto, Esc, clicar fora ou afastar o mouse fecham e **guardam** (como o papel guarda o
  texto). O app chama `comp.rabiscar(ident, pontos)`, que só aceita no rabisco daqui (`de` vazio).
- Rabisco que veio de outro Blip (`de` preenchido): o balão abre **só para ver** — área sem
  interação, sem os botões de cor, título "Rabisco de <nome>".

### Na rede
- `correio.OBJETOS["rabisco"]`; e `NA_CARTA` passa a ser `{"papel", "rabisco"}`.
- Formato: `{"tipo": "rabisco", "pontos": "<1536 caracteres '0'..'5'>"}` (48×32, linha por
  linha). Texto simples, ~1,5 KB, fácil de conferir.
- `conferir`: aceita só `str` com exatamente 1536 caracteres, todos em `'0'..'5'`; qualquer
  outra coisa vira rabisco em branco (o objeto chega, vazio) — mesma postura do papel, que
  limpa em vez de recusar.
- `estado_desenho` da `Carta` conta rabiscos à parte de papéis (o desenho da carta mostra o que
  tem dentro).

### O Blip
- Rabisco chegando (espalhado de uma carta/caixa, ou caindo sozinho): fala nova
  `rabisco_chegou` com cara de surpresa, no lugar da fala genérica.
- Falas novas em `falas_desktop.md`: `inv_rabisco` (pegou do inventário), `rabisco_chegou`,
  `rabisco_visto` (fechou o de outro Blip). Tom e quantidade iguais aos grupos de carta.

## Papel de presente

### O objeto
- Item novo no inventário: **"Presente"** (`nome = "embrulho"`), um rolinho/folha dobrada de
  papel de presente. Física do `Papel` (cai devagar), sem menu (clique só dá o pulinho).
- **4 estampas** (`N_ESTAMPAS = 4`): listras, bolinhas, estrelas, xadrez — cada uma com sua cor
  de fundo e de laço. Sorteada quando sai do inventário.
- **Não vai pelo correio** como objeto (não entra em `OBJETOS`): ele só existe para embrulhar.

### Embrulhar
- O papel de presente jogado ou solto em cima de uma **caixa fechada** (`acerta`, como as
  cartas): a caixa fica embrulhada (`embrulho = estampa`), dá o balancinho de pouso, o papel
  some (volta para o inventário, como quando se guarda um item) e o Blip comemora
  (`presente_embrulhou`).
- Em caixa aberta, já embrulhada, enviando, ou em qualquer outra coisa: nada acontece, o papel
  só cai.
- Caixa **vazia** também pode ser embrulhada (pegadinha vale).
- Uma caixa embrulhada não abre as abas nem aceita objetos até ser desembrulhada.

### Na tela
- Caixa embrulhada: o papel cobre a caixa inteira na estampa, com fita em cruz e laço em cima.
  As abas não aparecem.

### Desembrulhar
- **Clique esquerdo** num presente (de quem for — quem mandou ou quem recebeu): o papel rasga.
  Cena curta (~0,6 s): a caixa dá um pulinho, o papel se divide em uns 6–8 pedaços na estampa que
  voam e caem com giro e somem (efeito visual, não são objetos pegáveis), o laço sobe e some.
  Depois disso a caixa é uma caixa comum **fechada**; o clique seguinte abre as abas como hoje
  (ou, se veio de outro Blip e tem conteúdo, espalha).
  Decisão minha: rasgar e abrir são **dois cliques**, para o rasgar ter seu momento.
- Botão direito no presente continua abrindo o "mandar para…": dá para embrulhar e mandar.
- Falas novas: `presente_embrulhou`, `presente_chegou` (no lugar de `caixa_chegou` quando vier
  embrulhado), `presente_rasgou`.

### Na rede
- `correio.para_envio(objetos, tipo, presente=None)`: com `tipo == "caixa"` e caixa embrulhada,
  acrescenta `"presente": {"estampa": n}`.
- `correio.conferir_presente(d) -> int | None`: só para `tipo == "caixa"`; `estampa` int (não
  bool) vira `n % N_ESTAMPAS`; ausente ou estranho → `None` (caixa comum).
- `comportamento.chegou_carta(de, itens, tipo, presente=None)`: caixa cai já embrulhada.
- `rede.py`/`app.py` passam o campo adiante sem interpretar.
- Blip antigo: ignora `"presente"` e recebe a caixa aberta-por-clique normal, com tudo dentro.

## Falas (resumo)

Grupos novos em `falas_desktop.md`: `inv_rabisco`, `inv_embrulho`, `rabisco_chegou`,
`rabisco_visto`, `presente_embrulhou`, `presente_chegou`, `presente_rasgou`.

## Testes

- `correio`: ida e volta do rabisco; `conferir` com tamanho errado, caractere fora da faixa,
  tipo errado (→ rabisco em branco); rabisco cabe na carta; presente no envio e na volta;
  `conferir_presente` com valores estranhos; envio sem `"presente"` continua igual ao de hoje.
- `aderecos`: caixa embrulhada não abre nem aceita objeto; rasgar → fechada comum; clique
  seguinte abre; papel de presente só embrulha caixa fechada.
- `comportamento`: soltar papel de presente numa caixa fechada embrulha e devolve o papel ao
  inventário; `rabiscar` não mexe no rabisco de outro Blip; chegada embrulhada.
- O desenho do traço (ligar pontos do movimento numa grade 48×32) como função pura testada.

## Decisões menores (minhas, na revisão)

- Caixa embrulhada guardada de volta no inventário: desembrulha em silêncio (o inventário não
  guarda estado). O papel de presente já tinha voltado ao embrulhar.
- "Presente" fica no carrossel logo depois de "Caixa".
- Presente que chega vazio: rasga, abre, está vazio e some como a caixa vazia de hoje.
- Rabisco não vai no aviãozinho (o avião continua levando só o papel em que foi dobrado).
- Rabisco, como o papel, não é salvo entre uma sessão e outra.

## Fica para quem constrói

- Desenho exato da folhinha, do rolinho e das estampas (seguindo o estilo de
  `desenho_aderecos.py`).
- Física e tempos dos pedaços de papel rasgado (constantes no topo de `aderecos.py`).
- Texto das falas (no tom das de carta e caixa).
- Ícones dos botões de cor/borracha/limpar no balão (seguir o visual dos botões que o balão já
  tem).
