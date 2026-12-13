# Ideias do Blip Desktop

Caderno de ideias: o que já foi feito, o que ficou para depois e o que foi descartado.
(Atualizado em 2026-12-13: acabamento visual, giro no próprio eixo e primeira vez nova.)

## Feito

| Ideia | Onde está |
| --- | --- |
| Reage ao programa em uso (editor de texto, navegador, música, vídeo, planilha, apresentação, pastas, terminal, chat, Gerenciador de Tarefas, Paint) | `ocasioes.py` (categorias e folgas), `cenas.py` (roteiros), `tela_win.py` (nome do programa) |
| Rotina do dia completa: café de manhã (e o da segunda), lanche no almoço, café da tarde, fim de expediente, sexta à noite, noite, madrugada | `ocasioes.py` (`ROTINA`), lembra o que já fez hoje em `config.json` |
| Volume no máximo: ele tapa os ouvidos | `sinais_win.py` (lê o volume), `ocasioes.py` |
| Passeio voando com a hélice (ato comum, peso 16 de ~118 entre os atos) | `mundo.voar_para`, cena `PASSEIO_VOANDO` em `cenas.py`, falas `voo` |
| Interações comuns do sistema: troca de janela em rajada, Caps Lock esquecido, muito copiar e colar | `ocasioes.py` |
| Inventário em carrossel: 3 à vista, setas e rodinha, a lista dá a volta; fecha ao afastar o mouse | `carrossel.py`, `inventario.py` |
| Itens novos: balão (sobe, murcha, estoura), skate (rola, kickflip; o Blip anda nele quando recebe ou acha um no chão), pipa (flutua, cauda, puxão), bomba de tinta (manchas que somem, transparentes ao mouse) | `aderecos.py` (`FABRICAS`), `desenho_aderecos.py`, `manchas.py`, `janela_mancha.py`, cena `SKATE` em `cenas.py` |
| Pipa com linha (caída por padrão; empinada pelo cursor ou pelo Blip; cortar e agarrar a linha), skate 1,5× e Blip largado em cima dele, inventário que some ao pegar, recolhimento dos esquecidos (40 s) | `aderecos.py` (`Pipa`), `linhas.py`, `janela_linha.py`, cenas `PIPA` e `GUARDAR` em `cenas.py` |
| Conquistas e chapéus (primeiro lote): 5 chapéus (gorro de Natal, cone de Ano Novo, boné, touca, coroa), segredos que os dão, chapéu que cai e é buscado, chapéus dos outros Blips na rede, pistas, memória (contadores e marcos) | `chapeus.py`, `colecao.py`, `segredos.py`, `memoria.py`, `datas.py`, `chapeu_cabeca.py`, falas `chapeu_*`, `pista_*`, `memoria_*` |
| Objetos de verdade: o recolher não apaga o que a pessoa fez e espera a pausa (o que está perto espera ela sair); bola e livro entregues ou achados perto (embaixadinhas, leitura do livro dela); olha o item parado perto (micro no lugar); reação a item jogado nele (bolada com cara de tonto, livro com rebote, abaixa do avião); pista só na segunda entrega do skate | `objetos.py`, `usos.py`, cenas `BOLA`, `LIVRO`, `OLHAR_ITEM`, `PISTA` em `cenas.py`; plano `2026-12-12-objetos-e-vida.md` |
| Vida no lugar, semana 1 (A1, A2, A6): pensar, suspirar, embalar, ajeitar o chapéu e lustrar o visor (micros mudos que valem em foco); piscada lenta com o cursor parado perto | `diretor.py`, `cenas.py`, `piscada.py`, `rosto.Efeito.EMBALO`, `chapeu_cabeca.ajeitar`; plano `2026-12-12-semana-1.md` |
| Brinquedos (C1, C2, C6): rodinha do mouse (antenas; rápido demais, tonto), cócegas, pontos secretos (ponta da antena e patinha) | `brincadeiras.py`, `janela.wheelEvent`, `rosto.ponta_antena_u`, falas `cocegas` |
| Mais programas: leitor de PDF (lê junto com o livro dele), e-mail, edição de imagem e de vídeo | `ocasioes.py`, roteiro `ler_junto` em `cenas.py`, falas `app_pdf`, `app_email`, `app_edicao` |
| Modo reunião (Teams, Zoom, Meet na frente, microfone ou câmera em uso: quieto) | `recolhimento.py` |
| Sono ciente do teclado (não cochila com você digitando de mouse parado) | `atividade.py`, `Comportamento.definir_ocioso` |
| Falas sem voz de tutorial nem emoji (F5) e `{nome}` sem artigo (F6); teste contra xingar outro Blip | `falas_desktop.md`, `tests/test_falas_coerencia.py` |
| Entradas e primeira vez: cada abertura chega de um jeito (4 normais de base, 16 especiais com hora, agitação e item, a caixa só em versão nova, 14+ dias fora e aniversário), nunca a mesma duas vezes seguidas; a primeira vez chega desligada na caixa, liga no clique e projeta logo, apresentação e configurações | `entradas.py`, `cenas_entrada.py`, `primeira_vez.py`, `janela_projecao.py`, `desenho_logo.py`; plano `2026-12-13-entradas-e-primeira-vez.md` |
| Primeira impressão visual: contorno escuro, respiração irregular e LED quieto, balão escuro/claro pelo tema do Windows, caras que se distinguem a 48 px, sem vermelho de alarme nem arco-íris, sombra de contato, inventário a 8 pt | `corpo.py`, `animacao.py`, `rosto.py`, `balao.py`, `sinais_win.py`, `inventario.py`; decisões em `decisoes-repaginacao.md` |
| Acabamento visual (V5, V6, V7, V10): um estilo só (chapéus sem degradê, adereços com o contorno do corpo), mãos maiores e claras que seguram no ponto de pega, pulo com antecipação, esticar e achatar, passo com contato; bola, lupa, fio do balão e vapor legíveis | `docs/estilo-visual.md`, `desenho_chapeus.py`, `desenho_aderecos.py` (`PEGA`), `animacao.py`; plano `2026-12-11-visual-acabamento.md` |
| Giro no próprio eixo: pego pela antena pende para o lado dela, pela patinha fica de ponta-cabeça; solto assim gira, cai de lado ou de ponta-cabeça, fica tonto e levanta (um clique ajuda); o tropeção da chegada cai girando; chapéu e mão seguem o giro | `giro.py`, `pegada.py`, `Comportamento._giro_passo`, `cenas_entrada.py` |
| Primeira vez nova: a caixa cai e joga ele desligado (visor apagado, antenas caídas), "Clique para ligar", o feixe abre o painel de luz (logo, duas telas, ajustes), o painel volta e ele acorda devagar; carregando com uma rodinha só; livro com a capa virada para a pessoa | `primeira_vez.py`, `janela_projecao.py`, `desenho_logo.py`, `rosto.py`, `desenho_aderecos.py` |
| Continuidade (ideia 8, "Humor que dura"): fases de 10–20 min (curioso, preguiçoso, arrumado, brincalhão, leitor); vínculo (afeto salvo, cresce com os dias e o carinho, nunca pune; mexe no raio de atenção, na piscada lenta e na fase brincalhão); ritmo da pessoa (reencontro depois de pausa longa, volta do almoço, espreguiçar junto depois de 90 min de foco, fala de reencontro depois de dias fora); itens chegando com os dias de uso numa caixa na pausa (quem já usava ganha tudo); coroa 1/60; falas de reencontro, almoço, item novo e apego raro sempre desmentido | `fase.py`, `vinculo.py`, `ritmo.py`, `progressao.py`, aba "Convívio" do `admin.py`; plano `2026-12-11-continuidade.md` |

## Para depois (aprovadas ou quase)

### Movimento: o que ficou de fora do orçamento (plano `2026-12-11-orcamento-de-movimento.md`)
Da análise (`docs/analise-experiencia.md`), não entrou no plano:
- **Calmo como padrão nos primeiros dias**, e ele ganha espaço conforme a pessoa interage (C3).
- **Discreto / Normal / Animado na primeira abertura**, com o Ctrl+Alt+B e "clique nele para
  acalmar" (C10).
- **Blocos de humor de 10–20 min** (lendo, cochilando, curioso, arrumando) com micro coerentes
  (C8).
- **Estado na rede**: não mandar o "dormindo"; partilhar estado vira opção separada (C5).
- **"Voltou da pausa" como oportunidade de cena**: o momento em que a pessoa volta é melhor que
  o meio da pausa.
- **Vídeo como foco**: assistindo sem tocar em nada conta como pausa; se incomodar, a categoria
  `video` na frente entra no foco.
- **Outro monitor uma vez por dia** (`uma_por_dia=True` no `OUTRA_TELA`), se `cruza` ≤ 3/h ainda
  for muito.

Notado ao aplicar:
- **Rodízio dos micro em foco** (corrigido): em foco sobravam 7 micros no lugar e o histórico
  dos 6 últimos virava rodízio. Fora do foco o mesmo acontece em parte (9 micros, 2–3 sobrando);
  ficou como estava.
- **A agitação quase não muda os atos no uso real**: com pausas curtas (ou longas, em que ele
  dorme), o gargalo é a pausa, não o teto. Na simulação os atos ficam em 1–7/h nos três níveis.
- ~~Falas de vigilância que sobraram nos `app_*`~~ (F1): feito no plano
  `2026-12-11-falas-vigilancia.md`.

### Falas: o que ficou de fora (plano `2026-12-11-falas-vigilancia.md`)
Da análise (`docs/analise-experiencia.md`), não entrou no plano:
- ~~**Gênero e artigo com `{nome}`** (F6)~~: feito (semana 1); um teste proíbe o artigo.
- **Bordões repetidos e mais variedade nos `app_*`** (F4): seis falas por programa, muitas no
  mesmo molde ("...sobre mim").
- ~~**Voz de tutorial e emoji no correio e na rede** (F5)~~: feito (semana 1). Se quem nunca
  abre o menu do item não descobrir o correio, a saída é uma dica (tooltip) na primeira carta,
  não fala.
- **Camada de afeto** (F7) e **preparação para tradução** (F8).

Notado de passagem:
- **`test_atualizacao_sequencia_completa` falhou uma vez** na suíte inteira e passou sozinho e
  na rodada seguinte, sem mudança no código da cena: parece depender de tempo ou da ordem.
  Na semana 1 a suíte inteira rodou 3 vezes verde; não reproduziu.
- ~~**`folha.py balao` só desenha textos fixos**~~: feito (`folha.py balao SAIDA.png [TEMA] ID...`).
- ~~**O `test_falas_coerencia` não pega xingamento a outro Blip**~~: feito (`CONTRA_OUTRO_BLIP`,
  nas falas com `{nome}` e nas `rede_*`).

### Visual: o que sobrou
O acabamento (V5, V6, V7, V10) foi feito (ver Feito). O `Humor.ERRO` ("tonto") agora é usado
de verdade: na bolada, no giro (tombou, tonto) e na rodinha rápida demais.

### Chapéus e segredos: o roteiro
- **Datas**: Carnaval (máscara com pluma), Páscoa (orelhas de coelho), Festa Junina (palha, junho
  todo), Dia das Crianças (chapéu de jornal), Halloween (bruxa), aniversário do Blip (coroinha de
  festa).
- **Segredos**: capacete (25 arremessos), boné para trás (50 manobras), cartola (30 dias), gorro
  de pirata (3:33 da madrugada), laço (presente recebido pela rede), auréola (círculo em volta
  dele com o rabisco).
- **Mandar chapéu de presente** pelo correio.
- **Skate, a parte que ficou para depois**: andar rápido e dar um pulo em cima dele.

### Mais reações ao programa em uso
Todas cabem no motor de ocasiões: uma categoria nova é uma linha em `EXES`, uma em `APPS` e
falas em `falas_desktop.md`.
- ~~**Modo reunião**, **leitor de PDF**, **e-mail**, **editor de imagem / vídeo**~~: feitos (ver
  Feito).
- **Instalador** (`setup.exe`, `msiexec.exe`): fica de fora. Roda elevado (o Windows às vezes
  não dá o nome) e o comentário é sobre o que a pessoa faz no PC dela.
- **Jogo lançado** (Steam, Epic): "Vai jogar? Fico quieto." (ele já some sozinho em tela cheia)
- **Tempo seguido no mesmo programa**: 1 h no editor: "Levanta. Alonga."; 3 h: um comentário seco.
- **Vai e volta entre dois programas** (A, B, A, B): "Indeciso."
- **Programa novo abriu** (janela que não existia): "Mais uma janela."
- **Editor de código** (VS Code, Visual Studio): deixado de fora de propósito; pode virar opção.
- **Apps da Microsoft Store** (Calculadora, Configurações): rodam dentro do `ApplicationFrameHost`;
  precisam olhar a janela filha para achar o programa de verdade.
- **Detecção por título da janela** (ex.: YouTube vs. resto do navegador): dá mais graça, mas o
  título pode ter coisa privada. Só com opção ligada pelo dono, e sem guardar o texto.

### Mais interações comuns do sistema
(As que acontecem toda hora, no lugar de bateria, pendrive e lixeira.)
- **Janela de erro/aviso do Windows** (classe `#32770`): ele se assusta, "Não fui eu."
  Barato: a classe da janela já é lida.
- **Mouse sacudido** (procurando o cursor): ele aponta para o cursor, "Está aqui."
  Só precisa da posição do mouse, que já existe.
- **Volume zerado / mudo**: "Silêncio. Respeito."
- **Cliques nervosos** em qualquer lugar (10 em 3 s): "Está nervoso?" (dá para ler o estado do botão
  do mouse sem gancho global.)
- **Voltou depois de bloquear a tela / ficar fora**: "Sentiu minha falta? Não responda."
- **Tempo de PC ligado** (6 h seguidas): comentário sobre a maratona.
- **Monitor novo conectado / tela mudou de tamanho**: "Tela nova."
- **Lembretes de corpo**, bem espaçados: água, postura, olhar longe a cada 50 min de uso. É o
  mais "útil" e o mais fácil de virar chato; precisa de botão de desligar na bandeja.

### Melhorias de base
- ~~**Sono ciente do teclado**~~: já estava feito (`atividade.py`); ver Feito.
- **Rotina por dia fica só na config**; falta uma faixa para datas especiais (ver abaixo).
- **Opção na bandeja** para desligar só as ocasiões (programa em uso, rotina, sistema), sem
  silenciar o resto.
- **Não redesenhar no "segura" da respiração** (plano visual, Task 2): em repouso o relógio
  fica em 30 q/s e a janela chama `update()` todo tick. No "segura" (20% de cada ciclo, 0,5 a
  0,8 s) e entre as olhadelas, o quadro sai igual ao anterior; comparar o `Quadro` com o último
  e pular o `update()` cortaria esses redesenhos (regra 5). Medir antes de fazer.
- ~~**`no_chao` dentro do `Comportamento`**~~: feito (semana 1), ao lado do `helice`. Fica a
  outra metade: se a faixa de clique da sombra incomodar, testar sombra sem alfa onde não há pé
  (só nas bordas) ou `WM_NCHITTEST` devolvendo transparente.
- **Adesivo "BLIP" escrito na pista de skate** (`desenho_aderecos.py`, 2 px): mesmo caso do
  "SKATE" da caixa (texto desenhado, ilegível). É o nome, então não precisa de tradução, mas
  um desenho (a carinha dele) leria melhor.
- ~~**Rabisco em miniatura custa ~1,7 ms por desenho**~~: feito (semana 1) com um caminho por
  cor em cache, não `QImage` (a imagem mudaria o antialias na escala da mão); ~0,49 → ~0,22 ms.

### Objetos e vida: o que ficou de fora (plano `2026-12-12-objetos-e-vida.md`)
A Parte 3 do plano (saída como estado, canto dele, os outros itens) é esboço e fica lá até as
fases e o ritmo do plano de continuidade rodarem. Sem data:
- Andar no topo da janela em que ele já está sentado (o `Mundo` já sabe; só na pausa, `anda`).
- Viagem pela barra de tarefas.
- Favorito: o item que ele mais usou; ele reage diferente quando a pessoa entrega.
- Ler um capítulo por dia, com marcador salvo (o número das falas vem do código).
- Largado em cima da caixa ou do livro, ele entra ou lê (como o "largado em cima do skate").
- Skate e pipa no `usos.ENTREGA`, se um dia isso deixar menos código.

Ideias da segunda revisão, cada uma já passou pelo teste do escritório (esforço P/M/G),
agrupadas pelos planos novos que a revisão propôs:

**Plano "Vida no lugar"** (o que mais rende: vale em foco)
- (feito) ~~**A1 Repertório mudo (P):**~~ três micros novos no lugar: pensar (olha para cima com a cara
  `pensando`, sem balão), suspirar (`Efeito.SUSPIRO`) e balançar cantarolando sem som.
- (feito) ~~**A2 Piscada lenta (P):**~~ com o cursor parado perto, às vezes fecha os olhos bem devagar; mais
  vezes no vínculo "apegado".
- **A3 Posturas de descanso (M):** sentado, de bruços, encostado; troca a cada 10–20 min.
- **A4 Antenas que contam o dia (P):** em pé de manhã, uma caída depois do almoço; o café
  levanta. Sem parecer a cara `indisposto`.
- **A5 Atenção de canto (P):** quando a janela da frente muda, olha para ela uma vez; no máximo
  um olhar a cada 1–2 min. Só o retângulo que já é lido.
- (feito) ~~**A6 Cuidado de si (P):**~~ ajeita o chapéu (só com chapéu), lustra o visor.
- **A7 Expediente junto (G):** depois de ~25 min de foco, na pausa pega o livro e lê quieto ao
  lado; precisa de repouso com adereço parado.
- Junto: o repouso com adereço parado na mão (`comportamento.py:2456`).

**Plano "Brinquedos e raros"**
- (feito) ~~**C1 Rodinha do mouse (P):**~~ girar em cima dele gira as antenas; rápido demais, fica tonto.
- (feito) ~~**C2 Cócegas (P):**~~ cursor indo e voltando rápido em cima dele, sem clicar: ele treme feliz.
- (feito) ~~**C6 Pontos secretos (P):**~~ ponta da antena, pé, LED: cada um responde de um jeito.
- **C5 Soluço (P–M):** raro, só na pausa; a pessoa cura com um susto ou um clique.
- **F1 Visitante (P–M):** uma joaninha de pixel pousa na antena, ele fica vesgo, ela vai embora.
- **F2 Espirro (P):** o chapéu voa e ele vai buscar (gasta `anda`; gatilho próprio).
- **F3 Datas pequenas (P):** 1º de abril (dorme de mentira e pisca), sexta-feira 13, dia 256,
  solstícios, bolinho nos marcos de convivência.

**Plano "Afazeres dele"**
- **B1 Jeitos de passear (P):** pé ante pé, marchando, saltitando, de costas.
- **B2 Ginástica dele (P–M):** na pausa depois de muito foco, polichinelos; nunca manda a pessoa
  levantar.
- **B3 Pescaria (M):** pesca um 0, um 1, um pixel, uma meia; mostra e solta.
- **B4 Proezas que dão errado (M):** blocos que caem, malabarismo, pião.
- **B5 Bolhas (P):** abana uma varinha; as bolhas ficam dentro do quadro dele.
- **B6 Assiste junto (M):** com player de vídeo local na frente, senta e assiste quieto.
- **B8 Consequências que ele resolve depois (M):** antena torta depois de um arremesso forte,
  que ele desentorta na pausa; sacode a poeira; lava a caneca.

**Plano "Itens 2"** (depois da progressão)
- **D1 Ioiô (M)**, **D2 Cobertor (P–M**, entregue com ele dormindo, ele se cobre),
  **D3 Cubo mágico (M**, precisa do inventário guardar o estado do item),
  **D4 Lanterna (P**, leitura depois das 22h), **D5 Óculos e fones (M**, acessórios da arara).

**Plano "Lembranças"**
- **F4 Sonha com o dia (P–M):** o sonho mostra o último item que ele usou (o `usos` avisa).
- **E1 Presentinho (M):** raro, ele deixa um achado ao lado; vai para a coleção.
- **E2 O dia dele (M):** na bandeja, três linhas sobre o dia **dele** ("2 cafés. 1 voo.").
- **E3 Álbum (M):** fotos só do desenho dele em momentos marcantes, nunca da tela.
- **F5 Manias que nascem do uso (M):** contadores liberam jeitos novos sem aviso.

(Feitos na semana 1: A1, A2, A6, C1, C2 e C6; o "mais vezes no apegado" do A2 entrou com o
vínculo. Ver Feito.)

**Top 10 da revisão por vida/esforço:** ~~A1, A2, C1+C2+C6, A6~~, B1, A5, F2, C5, F4, B8.
**Por marco:** semana 1 = A1, A2, A6, C1/C2/C6, B1, C4 + bola e livro entregues (este plano);
mês 1 = fases e vínculo, A3, A5, B8 com F2, F4, B2, D1, D2, E2; mês 3 = F5, E1, E3, D3, D5, F1,
F3, A7, B3, B6.

Notado ao aplicar:
- O desenho do celular (`desenho_aderecos._celular`) ficou sem cena que o use (a pista não
  pede mais pelo celular).
- ~~O exemplo da regra 4.1.2 do `CLAUDE.md` ficou velho~~: corrigido (semana 1).
- O prefixo `pista_` do fôlego vale para a pista de skate e para as pistas de chapéu
  (`pista_<chapeu>`); se um dia uma das duas virar provocada, separar os nomes.

### Semana 1: o que ficou de fora e o que apareceu (plano `2026-12-12-semana-1.md`)
- **B1 jeitos de passear**: cada jeito é um ciclo de passo novo no `animacao.py`; vale um plano
  visual com a folha.
- **A3, A4, A5, A7**: depois das fases do plano de continuidade (a ordem do `objetos-e-vida`).
- **Boing da antena discreto**: na folha a antena estica pouco (`BOING_V = 9`); conferir no app de
  verdade e subir se não for notado.
- **Cócegas sem querer**: 4 idas e voltas em 1,2 s em cima dele. Se o cursor passando por cima
  no trabalho disparar, subir `COCEGAS_TROCAS`.
- **Ligar/desligar só as ocasiões** (programa, rotina, sistema) na bandeja continua aberto; o
  "programa" já tem a opção `ler_programa`.
- **O desenho do celular** segue sem cena que o use.

### Entradas e primeira vez: o que ficou de fora
O plano `2026-12-13-entradas-e-primeira-vez.md` foi feito (ver "Feito"). Ficou para depois:
- **"Mudança"** (entra empurrando a caixa com as coisas dele, "Me mudei. De novo.").
- **Entrada que espera a pessoa mexer** quando o app abre junto com o Windows.
- **Som curto de "blip"** na logo (com opção de desligar).
- **Entradas de datas** (Natal, Ano Novo).
- **Chapéu de aniversário** dentro da caixa do aniversário: não há um na coleção; hoje sai só
  a caixa e a fala.
- **Peso da especial de janela rara**: com a tabela cheia (16 especiais), a normal ficou em
  ~56–61% no "normal" (meta: 60–70%). Baixar a chance de base faz a `noite` (que só pode sair
  à noite) às vezes não sair em 60 dias. Ideia: a especial que ainda não saiu e cuja janela é
  rara pesa mais quando a janela aparece; aí a chance de base pode baixar.
- **O avião na junta de dois monitores** aparece cortado nela por um instante (o Blip, não o
  avião).

### Giro no próprio eixo: o que pode usar a física nova
- **Bolada**: a bola jogada nele com força derruba (hoje ela só volta).
- **Pouso da pipa e do balão "de cara"** de vez em quando, tombando e levantando.
- **A caixa da primeira vez** jogar ele para fora girando (hoje cai em pé e desligado).
- **Jogado pela cabeça** com muita força às vezes tomba também, em vez de sempre se endireitar.
- **Cambalhota de alegria** como reação rara (com o orçamento de movimento).
- **O balão de fala e o inventário** seguirem a cabeça girada (chapéu e mão já seguem;
  os dois ainda usam a cabeça em pé).

### Rotina: o que falta
- **Datas especiais**: Natal, Ano Novo, Halloween, aniversário do Blip, dia 1º do mês.
- **Primeira abertura do dia** com "quanto tempo faz" desde a última vez. (Em parte: depois de
  3 a 13 dias fora, a fala da entrada vira `reencontro_dias`, sem contar os dias.)

### Continuidade: o que ficou de fora (plano `2026-12-11-continuidade.md`)
- **Calmo como padrão nos primeiros dias (C3)** pode usar o vínculo: `reservado` = calmo.
- **Testar com um `config.json` antigo de verdade** no app (ponto de atenção 3 do plano): a
  migração foi testada só com memórias montadas no teste.
- **A caixa do item novo não fica salva**: fechado o app sem abrir, ela cai de novo na próxima
  pausa (sem fala nova seria melhor? hoje fala de novo ao pousar).
- **`{dias}` real no `reencontro_dias`** (o plano deixava, vindo do código): ficou sem número.
- **Energia** (a outra metade da ideia 8): só o afeto foi feito.
- **Estado na rede (C5)**: o vínculo não vai para os outros Blips.

## Ideias da primeira rodada (ainda não pedidas)

5. **Mais itens no inventário** (skate, pipa, balão e bomba de tinta já feitos):
   bichinho do Blip que o segue.
6. **Brinquedos que interagem**: a bola derruba o livro, o avião bate no balão.
7. **Mini-jogos de 30 s**: pega-pega com o cursor, jogar a bola no cesto, "quente ou frio".
8. **Humor que dura** (feita, ver Feito: fases e vínculo; a energia ficou de fora): afeto salvo
   na config (quem faz carinho todo dia ganha um Blip mais à vontade; quem ignora, um mais
   independente, nunca triste).
9. **Memória** (feita, ver Feito): ele lembra de quantas vezes foi arremessado, clicado, etc., e comenta.
10. **Conquistas escondidas** que liberam cenas e itens raros (chapéus: primeiro lote feito).
12. **Sons opcionais** (bipe por letra do balão, "boing" no quique), começando desligados.
13. **Atalho global** (feito: Ctrl+Alt+B esconde e traz de volta).
14. **Modo comando**: campo de texto no balão; ligado à `ponte.py` com o Blip dispositivo.
    A `ponte.py` saiu do app (2026-12-05) até existir o aparelho; o módulo e o teste ficam.
15. **Cenas e falas por arquivo**: terceiros criam travessuras sem mexer em Python.

## Descartadas

Do plano `2026-12-12-objetos-e-vida.md` (rascunho 1):

| Ideia do rascunho 1 | Por quê |
|---|---|
| Consertar um pixel "torto" | Pane fingida no monitor da pessoa. "Falso erro, glitch e HAL saíram de vez… fingir pane vira chamado para a TI" (`decisoes-repaginacao.md:134`) |
| Carta aberta e lida | Ou mostra o texto da pessoa num balão (tela compartilhada), ou finge ler: espionagem (§1.3; F1, `carta_lida`) |
| Rabiscar o papel, dobrar papel com texto | Estraga o que a pessoa escreveu (`escrever_papel`, `comportamento.py:1521`) |
| Mancha de tinta no corpo | Contradiz o desvio da tinta (`comportamento.py:1226`) e as falas "Quase."/"Errou."; lê como sujeira em tela compartilhada |
| Assinar mancha no chão | Pouco ganho e perto do "carimbar adesivo", descartado como intrusivo |
| Varrer a mancha; a vassoura limpar de verdade | A mancha some sozinha em 7 s (`manchas.py:8-9`); fazer ela ficar é sujeira na tela |
| Passe, avião e presente "perto do cursor" | Item solto pega clique (`janela_adereco.py:1-8`; `decisoes-repaginacao.md:32`) |
| Correr atrás do cursor como reação; cutucar o cursor parado | Mouse mexendo é foco (`diretor.py:253`); reação fica fora do orçamento; cursor parado é o de quem digita (C7) |
| Pedir ajuda olhando para o cursor | Pede que a pessoa pare o que faz. Vira "tenta, desiste" (balão, Parte 3) |
| Pular de uma janela para outra | Ler as outras janelas é leitura nova (§2: só com opção) e Win32 a mais (§5); hoje só se lê a da frente (`tela_win.py:122`) |
| Construção, uma peça por dia | Sequência diária disfarçada: vira obrigação de abrir |
| Post-it de tarefas na bandeja | Lista de feito/falta é cobrança, mesmo opcional |
| `tarefas.py` como agenda do dia | Terceiro decisor ao lado do diretor e das fases; tarefa vira viés da fase "arrumado" da continuidade |
| Livro de degrau, empilhar itens para subir | A física dos itens usa o chão (`decisoes-repaginacao.md:36`); `inv_livro` diz "Não é pra empilhar." |
| Livro de travesseiro para cochilar | Sono falso fora do sistema de sono; `livro_cochilo` diz "Eu tava lendo." |
| Ele ir buscar os itens da progressão | A continuidade decidiu: caixa na pausa, a pessoa abre, sem lembrete (`2026-12-11-continuidade.md:234`) |
| Entregar o correio | Rede congelada (C9) |

Antes:


- **Eventos de sistema raros** (bateria fraca, carregador, pendrive, lixeira cheia): não
  acontecem com frequência; a rodada de "interações comuns" acima toma o lugar.
- **Ele mexer nas janelas de verdade** (empurrar janela, esconder o cursor, carimbar adesivo):
  intrusivo demais.
