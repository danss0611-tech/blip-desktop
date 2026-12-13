# Decisões tomadas na repaginação

Cada item: o que foi decidido — por quê — o que custa se estiver errado.
Registradas durante a execução do plano `docs/superpowers/plans/2026-12-03-blip-desktop-repaginacao.md`.

## Decisões

- **Setup:** branch `repaginacao` no próprio diretório em vez de worktree — repo novo, só local, e o .bat do usuário roda desta pasta — custo se errado: nenhum (main intacta).
- **Pre-flight T3→T6/T8:** BASE_U definido em corpo.py (Qt) mas consumido por mundo.py (puro). constantes do quadro (QUADRO_U, BASE_U, CAB_*) vão para rosto.py (puro); corpo/animacao/mundo importam de lá — custo se errado: só um import a mais.
- **Pre-flight T2→T10:** lupa precisa ampliar um olho no alvo do rosto. Animador ganha `ajuste: Callable[[Rosto], None] | None` aplicado ao alvo depois de humor/efeito (entra na T10) — custo se errado: nenhum.
- **Task 3:** teste do HAL confere o olho vermelho no visor inteiro (não só na metade direita) — pelo dado do aparelho o olho do HAL fica no centro — custo se errado: nenhum.
- **Task 4:** marca dispara logo depois da letra anterior à posição dela (como dispararMarcas do aparelho), não 'quando a letra aparece' — é o que o aparelho faz — custo se errado: nenhum.
- **Task 5:** falas com "botão" continuam (o mouse também tem botão); bloqueio por ID (OI-07, HUM-03, PENSA-07, SONO-01) e por "BACK" no texto — o teste do plano proibia "botão" — custo se errado: uma fala ou outra soa de aparelho.
- **Task 5:** HUM-* do "Puxar assunto" entram como papo e HUM-07 como gatilho "noite" (22h–4h) — spec §10 pede mais sono à noite — custo se errado: nenhum.
- **Task 5:** tests/test_comportamento.py e tests/test_janela.py antigos removidos (dependem da API antiga de falas; comportamento e janela são reescritos nas Tasks 7 e 8, que trazem de volta os testes de posição do balão). O app antigo não roda entre as Tasks 3 e 8 — custo se errado: nenhum (main intacta).
- **Task 6:** andar usa perfil de velocidade (acelera 110·k px/s², freia por raiz da distância, teto 45·k) em vez da mola de 1 Hz do aparelho — com teto de velocidade a mola saturava no 1º quadro e não havia aceleração visível — custo se errado: andar um pouco diferente do aparelho.
- **Task 6:** pulo com alvo pousa parado (vx = 0); jogado desliza com atrito — senão ele escorrega da janela depois de pular nela — custo se errado: nenhum.
- **Task 7:** Balao ganha `completo` (texto inteiro da fala) — o balão mede o tamanho uma vez por fala (spec §13) e `trechos` só tem o que já apareceu — custo se errado: nenhum.
- **Task 7:** cutucada "seguida" = menos de 8 s da anterior; o "zera em 30 s" fica coberto por isso — as duas regras da spec não cabem juntas de outro jeito — custo se errado: escalada um pouco mais curta.
- **Task 7:** ao abrir diz "oi" (aparelho) ou "abrir" (desktop) por sorteio — as falas "abrir" foram escritas para isso — custo se errado: nenhum.
- **Task 7:** Mundo ganha `sumir(..., ja=True)` e `colocar(x)` (abertura e "Chamar o Blip"), com testes — custo se errado: nenhum.
- **Task 7:** o relógio da fala espontânea só anda acordado (não conta sono) e o arrasto é aplicado uma vez por quadro com a última posição do botão — senão ele falaria assim que acorda e a velocidade do arremesso dependeria da taxa de eventos do mouse — custo se errado: nenhum.
- **Task 7:** poses que a spec não fixou: 1ª–2ª cutucada = pulinho; 7ª = "comemorando"; hover 2 s diz "hover" 1 em 3 (uma vez por hover); sílaba não pisca o LED dormindo — custo se errado: só gosto.
- **Task 8:** balão só aparece com a 1ª letra e a abertura espera 0,5 s escondido antes de subir — na conferência na tela o balão vazio piscava por 0,3 s e ele já estava em pé com 0,28 s — custo se errado: nenhum (testes novos).
- **Task 8:** janela do balão é transparente ao mouse e quebra as linhas uma vez por fala (texto não pula de linha enquanto aparece); fonte Segoe UI 10 — custo se errado: só gosto.
- **Task 8:** enquanto arrasta, a tela do Blip é a do cursor (dá para levar de um monitor para outro); parado, é a tela sob os pés — custo se errado: nenhum.
- **Task 9:** atos espalhados por um balde de fichas que enche no ritmo da cota/hora (metade do ritmo com mouse parado entre 5 e 20 s), além da janela de 1 h — com só a janela, a cota inteira saía nos primeiros ~15 min e o "intervalo ×2" não mudava nada — custo se errado: atos um pouco mais espaçados que no aparelho.
- **Task 9:** à noite o BOCEJO escapa do histórico dos 6 últimos (peso ×3) — senão a anti-repetição anulava o ×3 (340 → 365) — agora 340 → 844 em 10 h — custo se errado: nenhum.
- **Task 9:** falas TRV-PIX/TRV-ERR/TRV-HAL do aparelho viram gatilhos glitch/falso_erro/hal (regex de ID aceita vários hífens) — os eventos raros precisam delas — custo se errado: nenhum.
- **Task 9:** testes do comportamento silenciam o diretor (reações isoladas); `livre` = acordado, sem cena, sem fala, sem reação, sem hover, pés no chão; Ator ganha `falando`, `reagir`, `direcao_cursor`, `rng`, `fim_de_cena`; `tick` ganha `dia` (bilhete diário) — custo se errado: nenhum.
- **Task 10:** avião planeia em onda de 0,7 Hz (não 2 Hz) e sobe um pouco no arremesso — 30 px a 2 Hz dá ±377 px/s vertical contra 260 de avanço, parece vibração — custo: só estética.
- **Task 10:** bola e avião soltos aceitam clique (spec §9) em vez de "transparentes a clique exceto bola parada" (brief/§15) — janela do tamanho do adereço e fundo transparente (no Windows o clique em pixel transparente passa), então só o próprio adereço pega clique — custo: clique que cai em cima de uma bola rolando vai para a bola.
- **Task 10:** olho atrás da lupa ×1,45 (não ×1,8) — ×1,8 passava do visor e da lente; conferido na folha — custo: efeito um pouco menor.
- **Task 10:** Mundo ganhou corrida (andar_para(..., rapido=True), 125 px/s·k) — andando (45) a bola nunca cabia em 15 s — custo: nenhum (parâmetro novo).
- **Task 10:** orçamento de tempo nas cenas de adereço (fala só se sobram ≥ 6 s; BOLA para de chutar após 7 s e, se a bola ficou longe, ela some e ele coça a cabeça) — spec "cada uma 4–15 s"; teste test_cenas_de_adereco_duram_de_4_a_15_s — custo: às vezes ele não fala no fim.
- **Task 10:** BOLA, VASSOURA e AVIÃO só com o Blip no chão (não em cima de janela) — a física deles usa o chão da área — custo: menos variedade sentado na janela.
- **Task 10:** tamanho por adereço (café ×1,45, avião ×1,4, livro ×1,1, vassoura ×1,15, lupa ×1,1) depois da conferência visual — no desenho base a caneca e o avião sumiam — custo: só estética.
- **Task 10:** GIF por cena via `python ferramentas/folha.py cena SAIDA.gif EVENTO [SEMENTE]` (o brief dizia `--cena <nome>`; segui o estilo de subcomando que a ferramenta já usa) — custo: nenhum.
- **Task 11:** lista do shell ampliada com as camadas do Windows 11 (XamlExplorerHostIslandWindow, Windows.UI.Core.CoreWindow, MultitaskingViewFrame, TaskSwitcherWnd, ForegroundStaging...) — na máquina real a janela em primeiro plano era uma XamlExplorerHostIslandWindow do tamanho do monitor, não maximizada: pela regra da spec ele sumiria como "tela cheia" — custo: uma camada nova do shell que eu não listei ainda pode esconder o Blip.
- **Task 11:** elegivel também exige topo ≤ chão − lado, superfície recortada aos limites da área (≥ 0,5 lado) e topo dentro do monitor do Blip — sem isso ele sentaria colado na barra ou numa janela de outro monitor — custo: menos janelas elegíveis.
- **Task 11:** conversão físico→lógico pelo monitor do Blip (origem + (físico − origem)/escala); janela de outro monitor cai fora da área e é recusada — custo: em monitores com escalas diferentes, só o monitor do Blip conta.
- **Task 11:** TelaWin.janela(hwnd) + Comportamento.definir_janela_apoio — o brief só tinha definir_janela_ativa, mas a spec pede "vai junto se ela se mexe / cai se some / desce em 3 s" mesmo quando ela não é a ativa — custo: nenhum.
- **Task 11:** Mundo.descer() ignora a janela de onde saiu até pousar — sem isso o pulo para o chão pousava de novo nela — custo: nenhum.
- **Task 11:** CACAR_CURSOR também exige cursor ≤ 200·k acima do chão (alcance do bote, sem hélice) e o Blip no chão; o bote sai a 1,6 lado do cursor (passos lentos por 300·k levariam ~16 s) — custo: caça um pouco menos.
- **Task 11:** ESPIAR_BORDA corre até a borda se está a mais de 4 lados (andando, do meio da tela, levava ~20 s) — custo: só estética.
- **Task 11:** clicar enquanto ele espia da borda chama de volta com a fala "chamado" e não conta como cutucada — spec §11 — custo: nenhum.
- **Task 11:** ao sair da tela cheia ele espia (0,62) por 1,2 s e sobe com um pulinho, calado — "volta espiando" sem fala para não falar a cada vídeo — custo: nenhum.
- **Task 11:** hélice ligada (animador.helice = mundo em "hélice") — achado na conferência visual: o voo até a janela não girava as antenas (spec §8) — custo: nenhum.
- **Task 11:** test_cada_cena_termina agora espera até 45 s — esconder/espiar ficam 8–30 s fora por spec — custo: nenhum.
- **Task 12:** as metas de CPU da spec §2 (< 2% parado, < 5% animando, de uma CPU) não cabem nas taxas da própria spec §15 (30 q/s parado, 60 animando): medido 5,0% parado com o cursor quieto, 8,6% com o mouse em uso, 12,4% em cenas de adereço; cada quadro custa ~1,25 ms em Python+Qt (0,44 ms lógica, 0,8 ms desenho + janela em camadas), sem ponto quente (cProfile), e o Animador fica 17% fora do repouso por piscadas e olhadelas legítimas. Mantive as taxas (fluidez é o pedido explícito do usuário; 5% de uma CPU ≈ 0,4% desta máquina de 12 threads) e corrigi o único desperdício real: escondido em tela cheia rodava a 60 q/s (4,1%) → 10 q/s (0,7%), test_escondido_o_relogio_cai_para_o_ritmo_da_leitura_da_tela RED→GREEN, suíte 237/237 — custo se errado: na bateria, ~5% de uma CPU constante; alavanca = REPOUSO_MS (10 q/s parado mediu 2,6%) ou uma opção de economia.
- **Final:** janela maximizada nunca conta como tela cheia — com a barra em ocultar automaticamente, maximizar qualquer janela faria o Blip sumir; Chrome/Edge restauram a janela antes do F11 e jogos sem borda não costumam ser "maximizados" — custo se errado: um app que entra em tela cheia maximizando uma janela sem borda deixaria o Blip visível por cima dele.

## Pequenos pontos deixados para depois

- trocar o Tamanho na bandeja durante uma cena com adereço solto deixa a janelinha do adereço no tamanho antigo até a cena acabar (≤ 15 s).
- o menu da bandeja aberto vira "outra janela na frente": sentado numa janela, ele desce depois de 3 s com o menu aberto.
- escondido numa cena (espiar pela borda, esconder na barra, 8–30 s) o relógio segue a 60 q/s (~4% de uma CPU nesse intervalo).

## Revisão final

Feita pelo próprio implementador (sem revisor independente). Dois achados importantes corrigidos com teste:

- volta da tela cheia saltava ~27% no 1º quadro (regressão do relógio lento) — test_saindo_da_tela_cheia_o_primeiro_quadro_nao_salta + test_escondido_numa_cena_o_relogio_nao_cai RED→GREEN, suíte 240/240.
- janela maximizada contava como tela cheia com a barra em ocultar automaticamente — test_maximizada_nao_e_tela_cheia_com_a_barra_escondida RED→GREEN, suíte 240/240.

## Balão e falas (2026-12-03)

Plano `docs/superpowers/plans/2026-12-03-balao-e-falas.md`, branch `balao-e-falas`.

- **Setup:** branch no próprio diretório em vez de worktree — o .bat do dono roda desta pasta (mesma decisão da repaginação) — custo se errado: nenhum (main intacta).
- **Pre-flight T1→T2:** AnimBalao ganha `deslizar()` (sem o limite de atraso até chegar perto; a JanelaBalao chama quando o lado do alvo muda) — a spec pede troca de lado deslizando e atraso limitado, e o limite de 28 px sozinho fazia da troca um salto de ~100 px — custo se errado: um método a mais.
- **Pre-flight T3:** o teste de gatilhos pega todos os literais dentro da chamada de `_talvez_falar` — senão "aviao_perto" (`"a" if x else "b"`) escapava — custo se errado: nenhum.
- **Pre-flight T2:** LEIA-ME ganha a linha da folha `balao` — não estava listada — custo se errado: nenhum.
- **Task 1:** `deslizar()` só é chamado quando o lado do alvo muda e o alvo saltou mais que ATRASO_MAX — armado sem salto ficaria armado sem deslizar — custo se errado: nenhum.
- **Task 1:** sem teste de velocidade, sem corte de dt e letras que só crescem ficam como estão — o Motor e `mola_passo` já cortam dt em 0,1 s e `comecar` zera as letras a cada fala — custo se errado: nenhum.
- **Task 2:** a nuvem do pensamento (corpo, borda e sombra) é pintada uma vez por fala num pixmap; a fala guarda só a sombra — traçar a borda da nuvem (~200 elementos) a cada quadro custava ~0,16 ms e deixava o pensamento em 0,54–0,63 ms; com o pixmap, 0,25–0,31 ms — custo se errado: andando (posição fracionária) e no pop a borda da nuvem é reamostrada e fica um pouco macia.
- **Task 2:** só repinta quando o desenho muda (posição, fração, escala, opacidade, letras, cabeça relativa, bolinhas) ou há letras entrando — anti-meta da spec, "CPU visível com o balão parado"; parado, para de repintar ~0,33 s depois de aparecer — custo se errado: algo que muda o desenho e ficou fora da chave deixa um quadro velho na tela (das bolinhas só a última está na chave).
- **Task 2:** o x de cada letra vem de `QTextLayout.cursorToX` no trecho inteiro — com a largura do começo do texto faltava o kerning com a letra anterior e a letra que entrava pulava ~1 px ao assentar — custo se errado: sem teste automático (o offscreen não tem fonte de verdade); conferido com script nativo (0,000 px de diferença).
- **Task 3:** OI-01 ("Olá. Sou o Blip…") vira fala comum de `abrir` — como ÚNICA ela nunca saía (a seção tinha outras) — custo se errado: a apresentação sai às vezes ao abrir, não só na primeira vez, e ocupa o Blip por ~10 s.
- **Task 3:** a lupa começa a contar o prazo da fala 1,3 s antes (`cenas.py`, commit `d94664a`, fora do brief) — defeito latente (guardar a lupa + cara do fim passavam dos 15 s) exposto pela mudança do RNG; contido — custo se errado: a lupa fala um pouco menos em passeios longos.
- **Task 3:** `ator()` do test_cenas espera até 3 s a mais a fala de abertura acabar — OI-01 ocupa o Blip 10,4 s e o ator só dava 10 s, então `encenar` recusava — custo se errado: o teste fica até 3 s mais lento.
- **Revisão final:** o fix wave também inclui os Minor 1–4 da revisão (raio do deslize, lado preferido, gatilho em minúsculas + lista de caras, mais falas de noite) — pequenos, e os dois primeiros sustentam "nunca longe da cabeça" e "sem vaivém na cara" — custo se errado: um pouco mais de diff.
- **Revisão final:** nuvem macia em escala 125/150% fica sem ação — não dá para conferir sem o hardware — custo se errado: borda levemente macia em escala fracionária.
- **Revisão final:** bloco ```text sem a ``` de fechar termina no próximo `## `, `### ` ou ``` (que continua valendo) — antes engolia a seção seguinte: esquecer a ``` no fim de `abrir` deixava `papo` com 0 falas e o Blip mudo ao clique — custo se errado: uma fala com uma linha começando por `## `, `### ` ou ``` seria cortada ali (nenhuma tem).
- **Revisão final:** o arquivo de falas é lido em bytes: UTF-8 (com ou sem BOM) e, se não for UTF-8, cp1252 com `errors="replace"` — salvo em ANSI pelo Bloco de Notas, `UnicodeDecodeError` derrubava a abertura sem aviso (pythonw); cp1252 é o ANSI do Windows em português, então as falas saem certas, melhor que cair nas 3 embutidas ou trocar os acentos por � — custo se errado: um arquivo em outra codificação abre com letras trocadas, sem aviso.
- **Revisão final:** o nome do gatilho vale em minúsculas (`## Papo` é papo) e o cabeçalho do falas_desktop.md lista as caras de `[nome]` (um teste confere com `reacoes.py`) — erro de digitação no título sumia com o gatilho em silêncio — custo se errado: nenhum; acento no gatilho (`## café`) ainda não vale.
- **Revisão final:** deslizando, o limite do atraso é um raio que começa no salto e só encolhe (acaba ao chegar a 28 px) — sem ele, arrastando ou jogando a mais de ~700 px/s logo depois de trocar de lado o limite nunca voltava (atraso de ~80 px a 2000 px/s) — custo se errado: nesse caso o atraso fica entre 28 px e o salto até o alvo desacelerar.
- **Revisão final:** na mesma fala o balão fica do lado em que está enquanto couber (fala nova volta a preferir em cima) — com a cabeça tremendo 1 px no limite de caber em cima, o balão ia e voltava pela cara do Blip a cada quadro — custo se errado: arrastando o Blip do topo para o meio durante uma fala, o balão fica embaixo até a próxima fala.
- **Revisão final:** 3 falas de `noite` a mais (7 no total) — com 40% das falas sozinhas saindo de `noite` entre 22h e 4h, as 4 se repetiam a cada ~40 min — custo se errado: nenhum.

## Regras de estética

- **Estética do balão de fala = estética do inventário.** O balão do inventário (`inventario.py`) e o balão de conversa (`balao_form.py`) são pintados com o mesmo `pintar_vidro` e `pintar_sombra` do balão de fala (`balao.py`), no mesmo tema (`balao.paleta()`), com o mesmo bico. Mudou o visual de um, muda o do outro — nunca dois estilos de balão. (Até 2026-12-11: vidro líquido com lente, reflexo e sombra em traços; ver "Visual: primeira impressão".)

## Rumo à Steam — fases 0 e 1 (2026-12-05)

Do `docs/diagnostico-steam.md`.

- **Rede local desligada por padrão**, inclusive para quem já usava (a config antiga não tem
  `rede_ligada`, então volta desligada) — em rede de empresa a rede ligada sozinha gera aviso do
  firewall, tráfego desconhecido e rabisco de qualquer um — custo se errado: quem usava as cartas
  precisa ligar de novo na bandeja.
- **Modo reunião é um sistema próprio** (`recolhimento.py`); o `Comportamento` só chama
  `passo`, corta fala/cena ao entrar e bloqueia o que começa sozinho com um `elif` no `tick` —
  regra de não engordar o `Comportamento` — custo se errado: nenhum.
- **Teams/Zoom na frente já recolhem** (não só microfone) — no Teams ele não tem como saber se é
  chat ou chamada, e quieto é o lado seguro — custo se errado: menos reações com o Teams aberto.
- **Microfone/câmera pelo registro de consentimento do Windows** (`LastUsedTimeStop == 0`) em
  vez de abrir dispositivo — só leitura, sem permissão nova, 0,7 ms/s — custo se errado: algum
  programa que não registra o uso passa batido.
- **"Não incomodar" pelo `SHQueryUserNotificationState`** (horário silencioso/apresentação) — no
  Windows 11 o "Não incomodar" novo pode não aparecer aí (não conferido) — custo se errado: com o
  "Não incomodar" do 11 ligado ele ainda fala; falta outra leitura.
- **Config: a anterior boa vira `config.bak.json`**; estragada não sobrescreve a cópia — custo se
  errado: um arquivo a mais na pasta.
- **Sobras do Qt saem depois do PyInstaller** (`ferramentas/sobras.py`), não por
  `--exclude-module` — as DLLs vêm pelos hooks do PySide6 — conferido abrindo o .exe podado —
  custo se errado: se um dia usar Quick/QML/rede do Qt, tirar a linha da lista.
- **Esconder pelo atalho reaproveita o caminho da tela cheia** (`guardado` entra no cálculo de
  `cheia`) — já sabia sumir, esconder os objetos e voltar espiando — custo se errado: escondido,
  ele se comporta igual à tela cheia (relógio a 10 q/s), o que é o desejado.
- **Atalho por `RegisterHotKey` + filtro nativo do Qt** (mensagem chega como
  `windows_generic_MSG` no PySide6 6.x, não `windows_dispatcher_MSG`) — custo se errado: o
  atalho não dispara; a bandeja continua funcionando.
- **Bloquear pela bandeja, da lista de quem está na rede agora**, em vez de um botão na carta
  recebida — não precisa levar o id do remetente por todo o `Comportamento` — custo se errado:
  quem já saiu da rede não dá para bloquear até voltar.
- **Teclado só como "há quanto tempo"** (`GetLastInputInfo`), num sistema próprio
  (`atividade.py`); o `_parado` do mouse continua mandando nas falas e caçadas — só o sono
  passou a olhar o teclado — custo se errado: ele ainda fala com você digitando (como antes).
- **Fase 1 entrou num commit só** (sono, Spotify, bateria, atalho, bloqueio) — os cinco
  mexem nos mesmos arquivos (`app.py`, `bandeja.py`, `sinais_win.py`) — custo se errado: revert
  mais grosso.
- **Falso erro, glitch e HAL saíram de vez** (decisão do dono, 2026-12-05): eventos, cenas,
  falas e a cara `HAL` — fingir pane vira chamado para a TI e o HAL é personagem de terceiros —
  custo se errado: refazer as cenas (estão no histórico do git). Ficaram a cara `erro` (olhos
  em X, hoje sem uso) e o mecanismo de bilhete diário do diretor (sem evento raro no catálogo),
  para eventos raros novos, como os de data.
- **Fila de avisos só do lado do app** (`Comportamento.avisos()`: `("envio", ...)` e
  `("menu", solto, tipo)`); os `consumir_*` que as cenas chamam no ator ficaram como estão,
  porque são a conversa cena↔ator, não ↔app; o pedido de balão continua "o último vale" —
  custo se errado: dois pedidos no mesmo quadro abrem só o último (como antes).
- **Dos chapéus, só a escolha saiu** (`guarda_roupa.py`: chapéu novo, troca do dia, troca
  sorteada e o alvo guardado até a cena pegar); vestir, tirar, derrubar e buscar o chapéu
  ficaram no `Comportamento`, porque mexem na mão, nos objetos soltos e na física — custo se
  errado: o resto dos chapéus sai depois, junto com os objetos soltos.
- **Na bateria, metade da cota de atos por hora** (`diretor.ECONOMIA_COTA`, pela mesma opção
  "Economizar bateria"); os micro (piscar, olhar) e os pensamentos seguem iguais, porque são
  baratos e é o que faz ele parecer vivo — custo se errado: ainda gasta mais do que devia
  (aí vale espaçar os micro também).
- **Do skate, saiu o pedido e as contas** (`skate.py`: entregue / caiu em cima / volta antes de
  guardar, lugar ao descer, susto); subir, descer, a pista e o skate nos pés ficaram no
  `Comportamento` (mão, objetos soltos, altura do chão). Os três caminhos que falham agora
  limpam o pedido do mesmo jeito (`nao_comecou`) — antes cada um zerava só os seus campos, mas
  os outros já estavam zerados fora da cena — custo se errado: um pedido velho some antes da hora.
- **Da pipa, saíram as linhas** (`linhas.LinhasPipa`, no módulo que já desenhava a conta da
  linha); quem segura a pipa (`pipa_do_blip`), empinar, largar e recolher ficaram no
  `Comportamento`, porque as cenas leem e mudam isso no ator — custo se errado: a pipa ainda
  tem pedaços dos dois lados até sair o resto, junto com os objetos soltos.
- **Do correio, saiu o que é estado e conta** (`postagem.py`: o aviãozinho à espera da cena, a
  fila do que vai para a rede, quantos de fora esperam, onde chegam, o pulinho, o alvo da bomba
  e as falas); pôr dentro, espalhar, embrulhar e desdobrar ficaram no `Comportamento` (mexem
  nos objetos soltos). Módulo novo em vez de crescer o `correio`, que é só o formato do que
  viaja e é o que confere o que vem de fora — custo se errado: dois módulos com nome de correio.
- **Microfone "em uso" velho não conta** (`sinais_win`): o registro de consentimento do Windows
  guarda programas que fecharam sem marcar o fim (o Discord deixa uma chave por versão). Fica de
  fora quem está em `NonPackaged` e o arquivo não existe mais, e quem "começou" há mais de 12 h
  sem terminar — custo se errado: uma chamada de mais de 12 h deixa de recolher o Blip.
- **Fôlego das falas** (`folego.py`): em vez de diminuir a chance de cada cena falar, uma folga
  única desde a última fala (4 min no normal) para tudo que ele diz sozinho, ligada à opção
  "Fala"; o que a pessoa provoca sai sempre. A lista do que é "sozinho" é explícita (e prefixos
  `app_`, `rotina_`, `rede_`...) — custo se errado: gatilho novo esquecido fora da lista fala
  sem folga. Os testes de cena rodam com o fôlego desligado (`conftest`, como o voo).
- **Outros monitores só lado a lado** (`mundo.saidas`/`atravessar`, cena `OUTRA_TELA`): monitor
  em cima ou embaixo não conta; chão até 0,4 lado de diferença ele passa andando, mais que isso
  de hélice (sobe ou desce ao lado da borda antes de cruzar, para não voar pelo vão onde não
  tem tela). O `Mundo` troca a própria área ao entrar no outro monitor e o `Comportamento` só
  copia — custo se errado: monitores com escala diferente podem ter um degrau na borda.
- **Voo sozinho sai; o voo entra na cota e no orçamento de movimento** (`movimento.py`,
  plano `2026-12-11-orcamento-de-movimento.md`, confirmado pelo dono em 2026-12-11): inverte a
  escolha de antes ("o sorteio do diretor sozinho deixava o voo raro demais"). O `_voo_passo`
  voava a cada 100–240 s mesmo com a pessoa mexendo no mouse e somava ~20 travessias de tela
  por hora. Agora o `PASSEIO_VOANDO` é um ato comum de peso 10 (era 45), e tudo que sai do
  lugar tem teto por hora: `cruza` 1/3/6 e `anda` 4/8/15 (calmo/normal/agitado). Na simulação
  de 1 h (`ferramentas/simular.py`, 3 sementes) a hélice caiu de 187–276 s para 4–16 s — custo
  se errado: ele parece parado demais; subir `cruza` no normal (`ORCAMENTO_HORA`) e o peso do
  `PASSEIO_VOANDO`, sem mexer na estrutura.
- **Foco = tecla ou mouse nos últimos 10 s** (`movimento.em_foco`, com o menor entre o mouse
  parado e o ocioso do Windows): em foco o diretor só solta micro no lugar (`fica`); ato e
  pensamento esperam 15 s sem tocar em nada (ritmo cheio com 30 s), e a fala sozinho também.
  Sem leitura do Windows (ocioso infinito) quem manda é o mouse — custo se errado: lendo sem
  tocar em nada conta como pausa (o orçamento limita).
- **Em foco, o sorteio dos micros não usa o histórico dos 6 últimos** (`diretor._escolher`
  com `so_fica`): sobram só 7 micros no lugar, e o histórico virava rodízio, com o tique (peso 4)
  saindo tanto quanto olhar em volta (peso 30). Ali vale só "grupo diferente do último" (e,
  se não der, "não repetir o último"). Fora do foco o histórico continua — custo se errado:
  olhar em volta volta mais vezes digitando (~1 em 3 micros).

## Visual: primeira impressão (2026-12-11)

Do plano `docs/superpowers/plans/2026-12-11-visual-primeira-impressao.md` (análise
`docs/analise-experiencia.md`, V1–V4, V8, V9, V11).

- **Contorno escuro por fora da cabeça, mãos, antenas e hélice** (0,45 u, nunca menos de 1 px)
  e aro em dois tons; membros (150,158,178) e LED apagado (100,110,134) mais claros. O LED
  apagado do plano (78,86,106) dava 2,2:1 no fundo escuro com o LED no mínimo — no branco o
  Blip virava um retângulo preto com olhos, e no escuro sumiam antenas e mãos — custo se
  errado: o contorno (16,20,30) é mais escuro que o dos chapéus (52,58,74); se a diferença
  incomodar, unificar no guia de estilo dos chapéus (V5).
- **Respiração deixa de ser seno e o LED para de pulsar em repouso** (inverte "LED pulsando
  sempre e respiração em seno"): ciclo sorteado de 2,6–4,2 s com inspira, expira e segura;
  LED fixo em 0,6; antenas sem o seno de ±5°, só inércia e um desvio de até 1° que muda devagar
  — a visão periférica pega luz pulsando e o período exato denuncia programa — custo se
  errado: ele parece parado demais; subir `RESPIRA_U` antes de voltar com o pulso.
- **As emendas da respiração têm velocidade zero** (não é ease-out puro na inspira) — a
  aceleração da cabeça vira queda das antenas, e um tranco de velocidade a cada respiro faria
  as antenas saltarem — custo se errado: uma pausa curta também no topo da inspiração.
- **O sorteio do repouso sai do estado do rng sem gastá-lo** (`random.Random(hash(estado))`)
  — o rng do Animador é o mesmo das cenas e falas no `Comportamento`; gastar um número mudava
  todas as sequências e derrubava testes no limite — custo se errado: nenhum (hash de tupla de
  inteiros não depende do PYTHONHASHSEED).
- **Balão de vidro líquido vira meio-termo por tema** (inverte o vidro translúcido de
  propósito; a regra "balão = inventário" continua): tema **escuro** do Windows, vidro leve
  (alfa 0,88, aro de luz fino em cima, contorno escuro, sem lente nem reflexo); tema **claro**,
  opaco e liso (alfa 0,97, contorno de 1 px). Opção "Balão: Automático / Escuro / Claro"; o
  automático lê `AppsUseLightTheme` (só esse valor, na abertura e no máximo 1×/min). Sombra
  curta e nítida (1,5 px, alfa 0,22) no lugar dos traços em leque; as bolinhas do pensamento
  ganham a mesma sombra (no claro, sobre página branca, sumiam). O balão de conversa e os
  botões de cor do rabisco seguem o tema — em tela clara o vidro de 0,72 virava um cinza
  lamacento com o texto da janela de trás aparecendo — custo se errado: no tema escuro, sobre
  papel de parede muito claro, o vidro ainda pode sujar; subir o alfa do escuro, sem tirar o
  vidro.
- **Balão em cima sobe acima das antenas** (`acima_da_cabeca`: altura do LED de pé + 3 px,
  ~4 px até a ponta do bico) — o retângulo que posiciona o balão é o da cabeça, e o LED
  passava ~4 px para dentro da borda de baixo do balão — custo se errado: com chapéu alto o
  balão ainda encosta no chapéu (fica para o guia dos chapéus).
- **Caras que se distinguem por forma** (V2; nenhum valor do `Humor` sai): olhos redondos
  no surpreso (`Forma.REDONDO`), arcos maiores no animado, dois brilhos e corar no
  encantado, olho apagado (150,185,195) e antenas tortas no indisposto, fechados retos e cara
  virada no recusando, maiores e mais altos no atento, pequenos e baixos no triste. O rubor
  vira elipses embaixo e por fora dos olhos — a 48 px os 11 pares eram a mesma cara, e as
  barras rosadas pareciam boca — custo se errado: uma fala com a marca de uma dessas caras
  pode soar diferente; as marcas foram relidas (orgulhoso, recusando, encantado).
- **Orgulhoso de olhos fechados em ‿ aceso (`Forma.CONTENTE`), não em ∩** — o ∩ do plano é a
  mesma forma do feliz (^ ^) e na folha os dois ficaram iguais; o ‿ apagado do sono parecia
  sonolento, por isso a forma nova na cor cheia — custo se errado: de longe ainda lembra o
  dormindo (que tem Z, antenas caídas e LED fraco).
- **Brilho desenha igual ao encantado** (fundidos de propósito: mesmo sentido) — custo se
  errado: a reação "achei" (brilho) ganha corar; se ficar estranho, tirar o BRILHO de `CORAR`.
- **A régua das caras (`test_caras_distintas.py`) mede com o olhar parado na altura de base
  do humor** — com o olhar sorteado, pares iguais passavam só por olharem para lados
  diferentes (surpreso × animado dava 1,39 da régua sendo a mesma cara); olhar de lado que
  faz parte da cara (entediado) passa a estar no rosto (`dx`, `virar`) — custo se errado:
  nenhum no app; a régua fica mais exigente.
- **Sem vermelho de alarme e sem arco-íris** (V8; decisão 3 do plano): o ERRO vira "tonto"
  (espirais de tamanhos diferentes na cor dos olhos, cabeça e antenas tortas, LED fixo em
  0,25), a dança deixa o LED e os olhos na cor de sempre e só acende o LED no tempo da batida,
  e o X vermelho do boné vira uma estrelinha na cor do boné, mais clara. `COR_ERRO` e
  `arco_iris` saíram; `Forma.XIS` virou `Forma.ESPIRAL` (só o ERRO usava). Nenhuma reação,
  cena ou marca de fala pede o ERRO hoje — ele fica no enum para quem quiser a cara "tonto"
  — porque X vermelho piscando a 4 Hz lê "falha" num compartilhamento de tela, e o arco-íris
  piscava no canto do olho — custo se errado: a dança perde cor; dá para pôr de volta um
  matiz só nos olhos, sem piscar, se ela ficar sem graça.
- **Sombra de contato centrada em `BASE_U - 0.45`, não em `BASE_U + 0.3`** (V9) — no app o
  chão é a borda de cima da barra de tarefas: com o centro do plano, quase toda a sombra caía
  na barra (escura) e sumia; subindo, ela fica nos pés, por cima do chão. Ela não segue o
  `bob` (fica no chão no pulo, encolhe e clareia), não muda com a respiração (nada pulsando),
  e só aparece pisando em algo (`Quadro.no_chao`, que o app tira de `mundo.estado` em
  "chao"/"janela"; no ar, arrastado ou de hélice, não há) — custo se errado: os pixels
  translúcidos da sombra recebem clique no Windows (janela em camadas), numa faixa de ~3 px
  logo acima da barra, embaixo dele, onde antes o clique passava; o `acerta` ignora o
  clique, mas ele não chega a quem está embaixo.
- **Inventário a 8 pt sem encolher a fonte: "Acessórios" vira "Cabide" e os títulos da arara
  saem da caixa alta** (V11) — medido com a fonte de verdade, "Acessórios" ocupava a célula
  inteira (52 px) e "FANTASIAS" em negrito passava do retângulo do título; o plano manda
  encurtar o rótulo, não a fonte, e "Cabide" é o ícone que está na célula — custo se errado:
  quem procura "acessórios" pelo nome precisa reconhecer o cabide.
- **Os testes usam as fontes do Windows** (`QT_QPA_FONTDIR` no `conftest.py`) — no offscreen
  sem pasta de fontes o Qt não tem nenhuma, cada letra vira uma caixa e toda medida de texto
  mente (um "Livro" de 55 px); com a pasta, as medidas batem com o app — custo se errado: num
  PC sem `C:\Windows\Fonts` (CI Linux) os testes voltam às caixas; os de medida de texto
  precisariam de outra fonte.
- **Caixa da pista com um skate carimbado no lugar de "SKATE"** — texto desenhado fura a
  tabela de textos (regra 4) e tinha 3 px; o primeiro desenho (arco com duas bolinhas) lia
  como um bigode com olhos, por isso o shape reto, inclinado, com eixos — custo se errado:
  nenhum além do desenho.
- **Guia de estilo: `COR_CONTORNO` e `CONTORNO_U` moram em `estilo.py`, e o traço que é a
  própria forma tem largura nomeada** — o guia pede uma constante só para o contorno, e o
  `corpo.py` importa Qt (o `estilo` tem que ser Python puro para os módulos de lógica e os
  testes lerem); o `corpo` importa de volta, com os mesmos valores. A regra "nenhuma largura
  fora de `LINHA`/`LINHA_DETALHE`" vale para contorno; fio, cabo fino e vapor são a forma em
  si, então ganham uma constante nomeada (a varredura do `test_estilo.py` proíbe número solto
  na largura, não nome) — custo se errado: uma constante nomeada pode esconder uma largura
  "de contorno" fora do guia; a folha `pecas` é que pega.
- **Chapéus: contorno todo por fora, sem a sombra de contato, e boné/touca na sombra da
  paleta** — o contorno do chapéu é desenhado como o do corpo (caneta de 2 × `LINHA` antes do
  preenchimento, só a metade de fora aparece), então a aba cobre o contorno da cabeça e fica um
  traço só, sem linha dupla; a sombrinha borrada embaixo da aba saiu (o guia proíbe sombra
  borrada). O boné e a touca eram escuros de propósito, para contrastar com o aro claro: a base
  virou `sombra(azul)` e `sombra(roxo)` (perto das cores antigas), com a barra da touca em
  `roxo`, em vez de pôr dois azuis/roxos novos na paleta (ficariam a menos de 45 um do outro).
  O chapéu não sabe o lado: a largura mínima de 1 px sai da escala do pintor
  (`worldTransform`) — custo se errado: num pintor com escala esticada só num eixo, o mínimo
  usa a média; num tema muito claro o boné escuro pode pedir um tom de volta.
- **Adereços, grupo 1: costura clara na bola, laço da pipa sem contorno, fio com borda
  escura sutil e o adesivo da pista sem texto** — a faixa branca reta da bola lia como placa
  de "proibido"; costura escura perto do meio lia como bola de basquete, então ficaram duas
  costuras claras (`papel`) perto da borda, que giram com a bola (a luz não gira). Os laços da
  cauda com contorno viravam uma mancha escura na cauda: ficaram só na cor. O fio claro (balão,
  cauda e a linha comprida da pipa na `janela_linha`) ganhou por baixo uma borda de 1 px na cor
  do contorno com alfa 0,6 (`desenho_estilo.fio`): lê no branco e não vira risco preto no
  escuro. O adesivo "BLIP" da pista virou a carinha do Blip (regra 4). O skate trouxe o
  `turquesa` para a paleta (a mais de 45 de todas). A bola continua com o raio da física: com
  o contorno por fora ela já cresce ~1 px de cada lado — custo se errado: a linha da pipa fica
  ~2 px mais grossa no total; se pesar na tela, baixar o alfa da borda.
- **Adereços, grupo 2: caneca amarela, lanche com um contorno só, lupa de aro claro, vapor
  cinza-azulado médio e operações de forma em 16×** — o laranja da caneca ficava a 33 do
  `amarelo` e juntou com ele; o café virou a cor do contorno (mais escuro que a paleta). O
  lanche com contorno em cada camada virava só linha num objeto de ~18 px: agora o contorno
  é só da silhueta (`unir` das camadas) e o recheio se separa pela cor. A lupa ganhou aro
  `cinza_azulado` com contorno por fora e por dentro (lê no visor escuro e no branco), vidro
  ciano a 0,2 e um risco de brilho só. O vapor ficou `sombra(cinza_azulado)`, que aparece no
  branco sem virar fumaça preta. O Qt aplaina curvas nas operações de forma com tolerância
  fixa nas unidades do caminho, e em u isso facetava: `unir` e `lua` operam 16× maiores e
  voltam (os chapéus mudam só alguns pixels de borda da sombra) — custo se errado: unir e
  subtrair caminhos 16× maiores custa um pouco mais por quadro; se pesar, guardar as formas.
- **Adereços, grupo 3: papéis na cor `papel` da paleta, quadriculado do bloquinho a cada 2 u
  e furos da espiral separados** — folha, envelope e avião deixaram os brancos azulados e
  creme soltos e usam `papel` com a dobra em `sombra(papel)`; selo, lacre e carimbo em `coral`;
  papelão e fita da caixa em `papelao` e `madeira`; as quatro estampas de presente nas cores da
  paleta (a roxa em `sombra(roxo)`, para a estrela amarela ler). O quadriculado do rabisco a
  cada 1 u, com a linha mínima de 1 px, virava um cinza chapado a ~2,5 px por u: passou a
  2 u. Os furos da espiral, com diâmetro DETALHE_MIN, encostavam e viravam uma faixa preta:
  ficaram em 0,8 u e separados — custo se errado: o bloquinho perde um pouco da cara de
  papel milimetrado; voltar a 1 u com a linha em `papel` mais escura.
- **Adereços, grupo 4: celular cinza-azulado médio, confete sem contorno e mancha de tinta
  como estava** — o celular era quase preto e sumia no visor escuro na hora em que ele o
  segura na frente do rosto: virou `sombra(sombra(cinza_azulado))`, que lê no visor e no
  branco, com a tela em `ciano`. A bolota de tinta tem um contorno só para o corpo e a gota
  (`unir`), tampinha em `papel` e um brilho. O confete fica sem contorno (são partículas de
  ~2 px; contorno viraria só linha), nas cores da paleta, que já eram as dele. O anel do
  "pá" era branco puro e não existia no fundo claro: agora é um `fio` (claro com borda
  escura). A mancha na tela (`desenhar_mancha`) ficou igual: é tinta líquida espalhada, não
  um objeto, e contorno a faria parecer adesivo — custo se errado: a mancha amarela some um
  pouco em papel de parede claro; aí ela ganha uma borda em `sombra(cor)`.
- **Mãos: 2,1 u com a ponta na linha dos pés, volta por fora do visor e pega explícita** —
  a mão de 1,5 u lia como rodinha; com 2,1 u o centro em repouso desce para BASE_U − MAO_R
  (a ponta continua em BASE_U e metade fica atrás da base da cabeça). A cor própria
  (186,194,212) fica entre o aro e as hastes. Fora de cena, a mão que atravessaria o visor
  dá a volta (`animacao.contornar`: sai pelo lado do alvo por trás da cabeça e sobe por
  fora); alvo que já está na frente do visor é de propósito (tapar o rosto, segredo) e as
  mãos de cena (`maos_cena`) seguem o caminho que a cena escolheu, para não mexer nos tempos.
  O aceno mira um arco com o dobro da abertura do que se vê, porque a mola da mão come ~40% do
  balanço. `PEGA` formaliza onde a mão encosta: quase todos os adereços já tinham a origem na
  pega e ficaram iguais; o livro trocou o `desloc` por uma pega em cada lateral (mesmo
  desenho); a bola passou a ir na palma, porque a mão de 2,1 u sobre o centro dela a
  reduzia a um anel — custo se errado: a volta por fora deixa um gesto ~0,2 s mais lento
  para chegar; se pesar, a mola da mão fica mais rápida só durante a volta.
- **Pulo e passo: escala pelas molas, pouso como impulso, passo descendo no contato** — o
  agachar e o esticar mudam o alvo da escala (a mola MOLA_CAB leva até lá em ~80 ms) e o pouso
  é um impulso nas mesmas molas, que voltam sozinhas: o pulinho pousa com meia força e o
  pouso do mundo com a velocidade da queda sobre a de uma queda de QUEDA_LONGA (teto 1). O
  pulinho ficou com 0,08 s a mais (o agachar), o teto do plano. No ar, a altura é
  1 − |2h − 1|^2,6: ~60 ms quase parado no topo e subida e descida mais rápidas que o sin. O
  passo desce 0,5 u no contato e sobe 0,7 u no impulso (o mesmo pico a pico de 1,2 u de
  antes), com frequência e tamanho proporcionais à velocidade — custo se errado: no contato o
  corpo desce como na respiração (os pés passam um pouco da linha da base); se incomodar, o
  contato só alarga (sx) e não desce.

## Objetos e vida (2026-12-12)

Execução do plano `docs/superpowers/plans/2026-12-12-objetos-e-vida.md` (Partes 1 e 2).

- **O recolher não conta o que a pessoa fez (`_Pegavel.guarda_algo`)** — papel com texto,
  rabisco desenhado, avião com papel dentro, carta ou caixa com coisas e caixa embrulhada nunca
  são recolhidos sozinhos; a pessoa guarda quando quiser. Guardar recria o item vazio, então
  recolher era apagar — custo se errado: esses itens ficam no chão até a pessoa guardar.
- **Pausa = 15 s sem tecla nem mouse (`Comportamento.pausa`, o `MEXENDO_S` dos atos)** para
  tudo que ele começa sozinho fora do diretor: recolher, chapéu novo, troca do dia, marco,
  pergunta do nome, falas e cena pendentes da rede, atualização automática. O `BUSCAR_CHAPEU`
  fica fora (o chapéu caiu porque a pessoa jogou ou puxou) — custo se errado: essas coisas
  chegam alguns segundos mais tarde.
- **Fala de rede "provocada" não espera a pausa** — a regra vale para o que chega sozinho
  (carta, caixa, avião, vizinho); o que responde ao que a pessoa acabou de fazer (abriu a carta,
  rasgou o presente, fechou o rabisco, escolheu o nome, o resultado do envio que ela fez) sai
  quando ele está livre, como antes. Esperar 15 s depois de um clique leria como fala solta —
  custo se errado: um comentário de correio sai com a pessoa ainda mexendo.
- **Atualização: `definir_atualizacao(..., pedida=True)` por padrão** — o app passa
  `pedida=Atualizador.manual` (falso na procura automática, que então espera a pausa). O padrão
  verdadeiro mantém a cena imediata para quem não diz de onde veio (os testes da cena) — custo
  se errado: um chamador novo que esquecer o parâmetro começa a cena com a pessoa digitando.
- **Marco só conta como comentado se a fala saiu** — com fôlego, silêncio, tela cheia ou fala
  faltando, ele tenta de novo depois de `MARCO_GAP_S`. Com "silenciar" ligado ele tenta a cada
  10 min, de graça — custo se errado: nenhum.
- **O recolher paga orçamento e o que está perto espera a ausência (decisão 3 do plano)** —
  cada começo do recolher (GUARDAR, a volta de skate antes de guardar e o chapéu esquecido que
  ele veste) gasta um `anda` do orçamento do diretor (mesma agitação e economia); sem
  orçamento, o item espera. O que está a até 3 lados dele (`PERTO_L`) só conta como esquecido
  com a pessoa ausente há 70 s (`ARRUMA_S`, antes do sonolento dos 90 s): ele arruma o que está
  perto e cochila. O longe segue com 40 s parado, na pausa. Inverte o "GUARDAR não gasta" do
  orçamento: o recolher é deslocamento que ele começa sozinho, e sem isso a bola perto era
  guardada antes de as cenas poderem usá-la — custo se errado: itens ficam mais tempo no chão.
- **Pista só na segunda entrega do skate (decisão 1 do plano; C7)** — a PISTA saiu do sorteio e
  do celular: a entrega do skate até 3 min depois de ele descer de uma volta entregue
  (`skate.vira_pista`), com espaço na tela e `cruza` no orçamento, vira pista e gasta o `cruza`.
  A pista usa o skate entregue (`montar_skate`/`desmontar_skate`) e termina com ele no chão ao
  lado; a volta da pista não conta como primeira entrega (a seguinte volta a ser skate). Sem
  loteria: a pessoa insistiu, e a maior cena do app fica dentro do teto — custo se errado:
  quase ninguém descobre a pista; aí trocar por 1 em 3 entregas, ainda pagando `cruza`.
- **Pista: a caixa cai do céu sem pedido** — `pista_pede` saiu do `falas_desktop.md`; em
  `pista_chegou` saíram as que supõem encomenda e entraram duas de "ninguém pediu"; em
  `pista_fim` o "O skate volta pra gaveta." virou "O skate fica aí." (o skate fica no chão). O
  desenho do celular ficou em `desenho_aderecos.py`, sem cena que o use — custo se errado:
  nenhum (é só não desenhar).
- **Ocasiões de programa e rotina esperam a pausa de 15 s** — o `Comportamento` passa
  `em_foco=not self.pausa` para as ocasiões, em vez do foco de 10 s: entre 10 e 15 s sem tecla
  o comentário do programa saía com a pessoa ainda digitando (o `simular.py` pegou um
  `app_editor`). Os sinais do sistema (volume, Caps Lock...) continuam saindo em foco: reagem a
  algo que acabou de acontecer — custo se errado: comentário de programa um pouco mais raro.
- **A instância da pessoa nunca se perde (Task 6)** — com o item da pessoa na mão dele
  (`pegar_do_chao`), `segurar` outra coisa, `largar` e o fim de cena largam o item no chão; só
  `guardar` o devolve ao inventário (encolhendo). Uma cena que esquecer de largar não some com
  o livro aberto ou o papel escrito — custo se errado: um item pode aparecer no chão onde a
  cena não esperava (nunca some).
- **Embaixadinha com a mão (Task 8)** — ele não tem pé (as "patinhas" do desenho são as mãos em
  repouso); o toque é da mão do lado, com antecipação (`Animador.toque`), e a bola é rebatida
  pela física dela. Não mexe no `corpo.py` — custo se errado: se um dia ele ganhar pé, trocar o
  gesto.
- **Bola e livro da pessoa (Tasks 8 e 9)** — a BOLA do sorteio vai até a bola dela a até 6
  lados (é `anda`); o LIVRO (`fica`) só pega o dela ao alcance da mão (1 lado), sem andar. O
  livro volta ao estado em que estava (aberto ou fechado), também se a cena for cancelada; a
  bola fica no chão onde parou. A escolha do jeito é pelo estado, sem sorteio, e o jeito do
  bolso não mudou nenhuma chamada ao rng — custo se errado: com itens da pessoa na tela, as
  cenas de bola e livro ficam quase sempre com o dela.
- **Tonto é `Humor.ERRO` (decisão 2 do plano)** — chacoalhado e bolada usam a espiral; o
  `CONFUSO` fica para a confusão de cabeça. Saiu o `[confuso]` das falas de `tonto` — custo se
  errado: a espiral aparece mais (é a cara do "zonzo de verdade").
- **Bater nele tem física sempre, reação às vezes (Task 10)** — a bola e o livro jogados nele
  voltam (rebote) mesmo com ele dormindo ou numa cena; a reação (tonto, susto, abaixar) só
  acordado, sem tela cheia, sem outra reação e sem cena (micro é interrompido). Uma reação por
  arremesso da pessoa (`Solto.lancado`) — custo se errado: nada atravessa o corpo dele, mesmo
  quando ele não reage.
- **Olhar o item perto (Task 7)** — micro no lugar de peso 5, só nos `permitidos` com um item
  do inventário parado a até 3 lados; sem item, o sorteio fica idêntico ao de antes (teste) —
  custo se errado: com um item perto ele olha para ele de vez em quando mesmo em foco (é o
  objetivo: só olhar, sem andar nem falar).

## Semana 1 do caderno (2026-12-12, plano `2026-12-12-semana-1.md`)

- **Micros mudos novos com peso baixo (A1, A6)** — `PENSAR` 6, `SUSPIRAR` 5, `EMBALAR` 5,
  `AJEITAR_CHAPEU` 5 (só com chapéu na cabeça, filtro no `_contexto`), `LUSTRAR` 4; todos `M`,
  `fica`, sem fala. Em foco eles dobram o rodízio (eram 7 micros no lugar); fora do foco tiram
  ~18% do peso dos micros de antes. O `EMBALAR` é um efeito novo (`Efeito.EMBALO`) e não o
  `BALANCO`, porque o `BALANCO` desenha a nota do cantarolar (seria o ato `CANTAROLAR` em
  miniatura). Mudam as sequências do diretor com a mesma semente (o `simular.py` das 3
  sementes: anda/h 3,0 · 1,5 · 4,5 e cruza/h 0,5 · 0 · 0,5, iguais ou abaixo da Task 11 do
  objetos-e-vida) — custo se errado: baixar os pesos; nada fora do lugar muda.
- **Piscada lenta com sorteio próprio (A2)** — `piscada.py` tira a semente do estado do rng
  compartilhado sem gastá-lo (como a respiração) e a piscada fica **por cima** da comum, sem
  mexer no ritmo dela: o diretor, as cenas e as falas seguem a mesma sequência com ou sem ela
  (teste). Só com o cursor parado perto (o raio da atenção) há 3 s, livre, ~1 a cada 40 s com
  25 s de recarga — custo se errado: rara demais para notar; mexer na `MEDIA_S`.
- **Brinquedos fora do orçamento (C1, C2, C6)** — cócegas, rodinha e pontos secretos são
  provocados no instante (como o clique) e não andam: reação de cara e corpo, no lugar. Valem
  acordado, sem botão, sem tela cheia e sem cena (micro pode). A lógica e as reações ficam em
  `brincadeiras.py` (usa a interface das cenas); o `Comportamento` só repassa o cursor, a rodinha
  e o toque — custo se errado: nenhum no orçamento; se as cócegas dispararem sem querer (cursor
  passando por cima), subir `COCEGAS_TROCAS`.
- **A ponta da antena passa a pegar clique** — `acerta` ganhou a ponta da antena à vista (sem
  chapéu, sem hélice). Antes o clique ali já era engolido pela janela dele (pixel opaco) e não
  fazia nada. A conta da ponta saiu do `corpo.py` para `rosto.ponta_antena_u` (pura), e o
  desenho e o clique usam a mesma — custo se errado: o alvo de clique dele cresce ~2,6 u em volta
  de cada LED.
- **Patinha, não pé** — o ponto secreto de baixo é a mão em repouso (decisão da embaixadinha:
  ele não tem pé); o clique ali faz o `toque` do lado e cara feliz. Antena e patinha contam na
  memória (`cutucadas`) mas ficam fora do "insistente" (não irritam).
- **A rodinha só dentro dele** — `JanelaBlip.wheelEvent` aceita só com `acerta`; fora, ignora.
  Como o clique, a rodinha em cima dos pixels dele já não chegava a quem estava embaixo.
- **Sem voz de tutorial nas falas (F5)** — saíram "Botão direito para mandar", "Clica no papel"
  e companhia (13 falas) e os emojis da rede; o caminho para mandar está no `LEIA-ME` e no botão
  direito, que é o gesto comum. Testes novos guardam: sem "botão direito"/"clica n...", sem emoji,
  sem xingamento a outro Blip — custo se errado: quem nunca abre o menu do item não descobre o
  correio; aí entra uma dica (tooltip) na primeira carta, não fala.
- **`{nome}` sem artigo (F6)** — "de {nome}", "para {nome}", "{nome} mandou"; "Agora ele te
  deve uma" virou "Agora te devem uma". Teste novo proíbe `o/do/no/pro/pelo/ao {nome}`.
- **PDF lê junto com o livro do bolso** — o roteiro `ler_junto` usa o livro dele (não o da pessoa
  no chão) e não sorteia nada (sem cochilo), para a ocasião não mudar o rng. Instalador
  (`setup.exe`/`msiexec.exe`) ficou de fora: roda elevado e às vezes o Windows não dá o nome; e o
  "instalando? confio" fala do que a pessoa faz no PC dela.
- **Miniatura do rabisco em cache** — um `QPainterPath` por cor, montado uma vez por conteúdo
  (até 16 desenhos guardados); pintar caiu de ~0,49 para ~0,22 ms (bancada fora do
  repositório, o mesmo desenho 300 vezes). Na folha, antes e depois iguais.
- **Fases: tabela de viés com os grupos de hoje** (plano de continuidade, Task 1) — a tabela do
  plano era de antes da semana 1 e não conhecia `rosto`, `cuidado`, `som` nem os micros novos.
  Cada fase ganhou um grupo-assinatura nos micros, que é o que mais sai (em foco só sai micro):
  curioso → `olhar` e PENSAR; preguiçoso → BOCEJO, SUSPIRAR, ESPREGUICAR, EMBALAR; arrumado →
  `cuidado` (AJEITAR_CHAPEU, LUSTRAR); brincalhão → `gesto`, PISCADELA, `som`; leitor → PENSAR
  e LIVRO. As fases quietas levam contrapeso no que desloca (`voo`, `tela`, `corpo` ×0,3–0,7)
  para o movimento por hora não subir — custo se errado: só gosto; a tabela é um dicionário.
- **O que a fase puxa ×2 ou mais escapa dos 6 últimos** (`diretor.VIES_LIVRE_HIST`) — na
  pausa a regra "fora dos 6 últimos" limita qualquer evento a 1 em 7 sorteios, e o viés num
  evento só saturava: o curioso quase não mudava a pausa (distância ao sem-fase 0,02). É a
  mesma saída do bocejo da noite. Continuam o "grupo diferente do último" e o "nunca o mesmo
  seguido"; sem fase, nada muda — custo se errado: dentro da fase o favorito volta mais (até
  ~1 em 3 micros) e pode cansar; aí subir `VIES_LIVRE_HIST` para 3.
- **Fase com sorteio próprio** — semeado do estado do rng compartilhado sem gastá-lo (como a
  `piscada.py`, com outra constante). Criar a fase e trocar de fase não mexem na sequência do
  diretor, das cenas e das falas; o que muda é só *qual* evento sai, então as sequências da
  simulação divergem dali em diante, como esperado — custo se errado: nenhum.
- **Afeto neutro até o vínculo** — `fase.AFETO_NEUTRO = 50` vai no `passo`; o ganho do
  brincalhão (×1,5 com afeto ≥ 65, `AFETO_APEGADO`) já está pronto e testado. Horas: preguiçoso
  ×2 das 13h às 15h e das 21h às 5h; curioso ×1,5 das 6h ao meio-dia.
- **A fase anda pelo relógio do Comportamento, dormindo ou não** — ela só pesa o sorteio
  acordado e não toca no sono (o preguiçoso não antecipa o sonolento: teste). `forcar(nome,
  agora, duracao_s)` já existe para os testes; o comando do admin fica para a Task 6.
- **Dispersão no `simular.py`** — distância média (variação total) entre os grupos de cada
  bloco de 15 min e o total, ponderada pelo tamanho do bloco (bloco com ele dormindo tem 3
  eventos e não pode pesar como um de 70), ao lado do "ruído" de blocos sorteados ao acaso.
  A anti-repetição deixa os blocos mais parecidos que o acaso, então a comparação que vale é
  antes × depois, não medida × ruído.

## Entradas e primeira vez (2026-12-13, plano `2026-12-13-entradas-e-primeira-vez.md`)

As 10 decisões do plano valem como escritas lá (caixa só na primeira vez e em ocasião,
histórico no `config.json`, chance de especial 0,20/0,33/0,45 + 0,12 por normal até 0,80, peso
×3 da não vista e ×(1 + dias/7, até 2), sorteio próprio, cenas fora do `CATALOGO` em
`cenas_entrada.py`, item só se liberado, primeira vez espera o momento, padrão seguro nas
configurações, projeção como janela Qt). O que foi decidido ao aplicar:

- **Commit da Task 1 da continuidade feito por aqui** — o plano das entradas pedia as fases
  commitadas antes; a pessoa autorizou. Um commit `feat:` só com as fases (código, testes,
  simulador e docs dela) e outro `docs:` com o plano das entradas. — Custo se errado: nenhum.
- **As 3 últimas especiais têm lista própria no histórico (`especiais`)** — o `hist` guarda só
  as 8 últimas aberturas; depois de 8 normais seguidas, a especial mais antiga sairia dele e
  poderia voltar antes de outras 3. — Custo se errado: nenhum (3 ids a mais no config).
- **Reabriu em menos de 30 min: nunca especial** — a segunda reabertura seguida (a anterior foi
  `rapida`) é uma normal sorteada, não especial: a regra 7 diz "entrada rápida, sem cena", e
  especial a cada travada do PC viraria enxurrada. — Custo se errado: nenhum que se veja.
- **A especial nunca vista pesa ×3 × 2** — sem "última vez", o fator de dias vale o teto (×2),
  como se fizesse muito tempo. — Custo se errado: as primeiras semanas têm mais especiais
  novas; é o que a regra 4 pede.
- **`nao_depois` na tabela** — `acordar` não sai logo depois de `primeira_vez` (ele acabou de
  acordar na primeira vez); a mesma regra serve para qualquer par parecido que surgir. A caixa
  de ocasião espera se a anterior foi caixa (versão nova seguida de outra versão nova).
- **"Seis normais seguidas raras" medido como sequências**: das sequências de normais entre
  duas especiais, menos de 2% têm 6 ou mais. Com 2 aberturas por dia, sem reabrir.
- **Histórico vazio fica `{}` no config** — `carregar_config` devolve `{}` quando nada do campo
  presta, para a config nova continuar igual à `Config()` (os testes de ida e volta comparam).
- **`Contexto.agora` é o relógio de parede** (`time.time()` no app), porque o "reabriu em 30
  min" atravessa o fechar do app. Relógio que volta para trás não vira `rapida`.
- **Simulador das entradas**: um PC de escritório (abre de manhã nos dias úteis, 45% depois do
  almoço, 15% à noite, fim de semana 30%, 1 em 10 reabre em minutos), todos os itens liberados.
- **`subir` também é cena (`ENTRADA_SUBIR`)**, não o `_chegar("abrir")` — assim as 5 entradas
  com cena passam pelo mesmo caminho (o clique que pula e o quieto da Task 3 valem para todas)
  e a fala `abrir` sai 1 em 2. O `_chegar("abrir")` do construtor fica como está (os testes e a
  `folha.py` partem dele; o app troca logo pela entrada sorteada). — Custo se errado: nenhum.
- **"Sentado" = abaixado** — o Blip não tem pose de sentado; o `acordar` usa o `abaixar` do
  animador (o mesmo do avião passando) com a cara `DORMINDO`, o LED acende, piscada lenta,
  `ESTICAR` e levanta. Lê como "encolhido dormindo". — Custo se errado: uma pose nova no
  `corpo.py` depois, sem mexer na cena.
- **`descer` leva ~4,5 s, não 2,5** — a hélice do passeio (`VOO_VEL`) desce a tela inteira
  nesse tempo e freia perto do chão; mais rápido deixaria de ser "devagar". `espiar` fica em
  ~3 s (entra 1–2,2 lados andando, a 45 px/s). — Custo se errado: só ritmo.
- **A cena de entrada espera a fala acabar**, como as outras cenas (senão o
  `test_cada_cena_termina` acha ele falando depois do fim). O corpo já está parado e no chão
  quando a fala começa. O teste dos 6 s mede o corpo (com ele silenciado).
- **A caixa da versão que não sai (porque a anterior foi caixa) não perde o anúncio**: a fala
  `atualizou`/`atualizacao_falhou` sai no fim da entrada normal.
- **Cada entrada sorteia o lugar no terço do meio** com o rng compartilhado, como qualquer cena
  (só o sorteio de *qual* entrada é que tem rng próprio). `aparecer` fica no meio, sem sorteio.
- **Toda entrada cancelada acaba no `pular`** (cenas_entrada): no chão onde está, visível,
  calado e em pé — vale para o clique, a tela cheia e a reunião. O clique que pula marca o botão
  como "ignorar" (não vira cutucada nem `papo`); a tela cheia esconde de novo logo depois. Se a
  fala do fim já tinha começado, o clique corta ela também. — Custo se errado: descer de hélice
  cancelado no ar "pousa" na hora (é o "pula para o fim").
- **Esperando a leitura, ele fica escondido** (`esperar_abertura`, `_chegada = "esperando"`):
  sem isso o `_chegar("abrir")` do construtor subia sozinho aos 0,5 s com a fala `abrir`. O
  motor chama a entrada quando a tela e os sinais foram lidos uma vez (na prática ~1 s, os
  sinais são 1×/s) ou aos 1,5 s.
- **Abrir em tela cheia não mostra nada**: o `abrir` grava a escolha (`aparecer`, que não entra
  no histórico) e deixa ele escondido; quando a tela cheia acaba, ele volta espiando como sempre.
- **Quieto na abertura inclui o motivo do recolhimento já lido** (`recolhimento.motivo`), não só
  o `quieto` dele, que só vira no próximo passo.
- **Primeira vez: "sentado na caixa" = o chão sobe dentro dela** (`altura_extra`, como no skate,
  0,95 lado) e a janela da caixa fica por cima da dele (`raise_` uma vez); só a cabeça aparece,
  com o visor apagado (`Humor.DESLIGADO`: sem olhos, antenas caídas, sem respirar nem piscar,
  LED 0). — Custo se errado: se alguma coisa trouxer a janela dele para a frente, o corpo
  aparece na frente da caixa até ele ligar (visual, não trava nada). *(Substituída: ver "Primeira vez repaginada".)*
- **A caixa da primeira vez abre sozinha aos 3 s sem balançar** (`Caixa(segura=True)`): ele está
  desligado, nada lá dentro se mexe. Fica aberta segurando ele até o fim e só então some como a
  de sempre. Clicar com a caixa ainda caindo vale: liga quando ela abrir. *(Substituída: ver "Primeira vez repaginada".)*
- **A primeira vez espera fora da tela cheia e da reunião** para a caixa cair (estado
  `esperando`); antes de acordar ele não fala nada (o `dizer` recusa) — quem fala é a projeção.
- **O app só troca a janela antiga pela primeira vez nova na Task 6**: até lá a
  `JanelaPrimeiraVez` continua sendo o que o app abre, para nunca haver um commit em que a
  primeira vez para no meio (sem a projeção, ele ligaria e não teria onde configurar). Na Task 6 a janela antiga saiu (os testes dela viraram os da projeção).
- **A primeira vez também espera a primeira leitura de tela e sinais** (o mesmo
  `abrir_quando_ler` das entradas), senão a caixa cairia em cima de um jogo em tela cheia antes
  de o app saber. Em tela cheia no meio, a projeção some junto com ele.
- **"Rever a primeira vez" no admin não grava nada**: projeção com config de mentira e sem
  marcar `primeira_vez_feita` (é só para ver). "Forçar entrada" também não passa pelo sorteio.
- **A projeção são duas janelas**: o painel (pega clique e foco: é o objeto, a pessoa acabou de
  ligá-lo) e o feixe, numa janelinha `WindowTransparentForInput` — o feixe nunca pega clique no
  que está atrás. Cada página tem a sua altura (o painel da logo é baixo; o das opções cabe
  sem rolagem). — Custo se errado: nenhum além de mais uma janela por ~1 min, uma vez na vida.
- **Teclas na projeção**: Esc pula (logo, apresentação) ou vale o marcado (opções); Enter é o
  botão padrão da tela. "Avançar" com o texto ainda aparecendo completa o texto primeiro. *(Substituída: ver "Primeira vez repaginada".)*
  Fechar (Alt+F4) de qualquer tela vai direto para recolher, valendo o marcado.
- **`procurar_versao` desligado só para quem instala agora**: o campo ausente com
  `primeira_vez_feita = true` carrega ligado (quem já usa não perde versão). Desligado, o
  `Motor` não chama o `tick` do atualizador; "Procurar atualização" na bandeja continua valendo
  (foi a pessoa que pediu). A opção também entra na janela de Opções (Privacidade). *(Substituída: ver "Primeira vez repaginada".)*
- **As dicas fixas das opções estão na voz dele** ("Ctrl+Alt+B: eu sumo e volto.", "Um clique
  em mim e eu sossego."), porque o painel é ele projetando; as dicas de privacidade continuam as
  da janela de Opções (texto neutro e exato). *(Substituída: ver "Primeira vez repaginada".)*
- **Tropeção sem pose nova**: o Blip não tem giro de corpo; "cair de cara" é um pulinho para a
  frente com susto, pousa abaixado com os olhos em espiral (`ERRO`, o tonto de sempre) por
  0,8 s e levanta num pulo, `ATENTO`, olhando o cursor. — Custo se errado: uma pose de tombo
  no `corpo.py` depois, sem mexer no roteiro. *(Substituída: ver "Giro no próprio eixo".)*
- **Especiais falam 2 em 3** (o "1 em 3 vezes ele não fala nada" da regra 6); o `fininho` só
  pensa. A fala do `aquecimento` sai com ele sentado (abaixado), nunca antes.
- **Especiais têm até 16 s de corpo** no teste de fim limpo (as normais, 6 s): elas são
  notícia, podem demorar um pouco mais; o clique pula todas para o fim.
- **A primeira abertura do histórico pode ser especial**: o teste antigo do app supunha normal
  (só havia normais). A base normal é garantida pelos testes de propriedade da Task 1, que não
  mudaram.
- **`lendo` sobe pela borda de baixo perto de uma lateral** (a 1,8–2,6 lados dela) e anda até
  bater nela: entrar pela lateral e atravessar até a outra borda levaria ~40 s. O livro vai na
  frente do visor (por isso ele não vê a borda); abaixa para olhar em volta.
- **`perícia` anda devagar aos trancos** (2 ou 3 paradas olhando o chão) em vez de andar
  devagar sem parar: lê mais como "examinando".
- **O cobertor é um adereço "na mão" desenhado no corpo**: a pega dele é a própria mão de fora
  (`MAO_COBERTOR`), então o desenho fica em u do Blip; as abas sobem pelos lados da cabeça e a
  frente fecha abaixo do visor (cabeça e antenas de fora; o chapéu, na cabeça, fica acima da
  borda dele). A caneca vai no mesmo desenho, embaixo da mão. Roxo da paleta com listras
  claras. — Custo se errado: se a mão sair do lugar (gesto no meio), o cobertor anda com ela.
- **"Sai pela borda do outro lado" virou "segue e desce pela borda de baixo"**: atravessar a
  tela até a outra lateral levaria 20–40 s. Ele segue andando e some por baixo (como quem desce
  uma escada), e volta com a entrada `espiar` de uma lateral sorteada. A fala sai 2 em 3, como
  nas outras especiais; sem ela, ele só para, olha o cursor com sono e vai embora.
- **O relógio de ponto é um solto de cena (`aderecos.RelogioPonto`), fora do `FABRICAS`**, como
  o `Chapeu`: não se arrasta, não reage ao clique, some com o fade dos soltos (e no cancelamento,
  pelo `_limpar_aderecos` de sempre). Fica do lado de onde ele veio, com a fenda virada para ele
  (`lado`), a ~17 u do centro dele: a mão estendida (x 27,6 u do quadro) alcança a fenda sem
  o corpo cobrir o relógio. O cartão é um desenho só de mão (`cartao`), não é item. — Custo se
  errado: num monitor muito estreito o relógio pode encostar na borda; ele nasce dentro da área.
- **Pipa e balão descem sem hélice baixando o chão dele** (`mundo.altura_extra`, o mesmo do
  skate), de acima da borda de cima até o chão, com `colocar` a cada quadro para o balanço. O
  `voar_para` liga a hélice (desenhada pelo estado do mundo) e a hélice ali contradiria "pendurado
  na pipa". O `finally` zera o `altura_extra`: cancelada no ar, ele volta para o chão. — Custo se
  errado: com um monitor em cima do outro, ele aparece descendo no de cima por um instante (como
  já acontece na hélice da entrada `cobertor`).
- **Desenhos só da cena: `pipa_grande`, `balao_fio` e `skate_cafe`.** A pipa do item tem 7 u
  (não carrega ninguém): na entrada ela vai 2,2× maior, segura pela ponta. O balão vai pela
  ponta do barbante. O skate da cena leva o café no mesmo desenho (a mão só tem um lugar). Mudar
  a `PEGA` dos itens mudaria como eles aparecem quando a pessoa entrega ou ele recolhe.
- **O balão solto é um `BalaoFesta` de verdade** (sobe sozinho) que some com o fade dos soltos
  depois de ~2 s, e não vai para o inventário (não é `do_menu`).
- **Avião gigante: adereço com janela própria, não a janela do Blip crescendo** (teste de
  viabilidade da Task 12). O avião é um solto de cena (`aderecos.AviaoGigante`) desenhado na
  `JanelaAdereco` de sempre: fundo transparente por pixel, então só o desenho do avião pega
  clique (e o clique nele não faz nada: não se arrasta, sem menu). A janela do Blip não muda de
  tamanho. A janela do avião sobe por cima da dele uma vez ao aparecer (`POR_CIMA_DO_BLIP`):
  a asa cobre a parte de baixo do corpo e ele fica "sentado dentro". A outra opção (a janela
  do Blip crescer ~3 lados) pulava de tamanho e os pixels do avião engoliriam o clique fora da
  cabeça sem passar para quem está embaixo. Conferido no app de verdade com dois monitores
  lado a lado (posições por log, sem print da tela).
- **Ele vai no avião com o chão subido (`altura_extra`) e o `x` limitado pela área**: o que o
  avião passa da borda vira um `sumir` lateral (cortado na borda). Na junta de dois monitores
  ele aparece cortado nela por um instante (o avião passa inteiro). Antes de sair, escondido,
  ele vai para o monitor da ponta (`saidas()`), e a cada borda com vizinho a área passa a ser a
  do vizinho (`definir_area`), ~3 s por monitor com a largura de cada um. No último o avião
  desce, ele pula fora perto do chão e o avião segue e sai. — Custo se errado: monitores com
  alturas muito diferentes fazem o avião mudar de altura na junta (limitado à área nova).
- **Dias fora pelo `ultimo_dia` lido ao abrir o app**, antes do primeiro quadro (a `Memoria`
  conta o dia de hoje logo no primeiro `tick`, antes da entrada ser escolhida). Se a última
  abertura foi caixa (versão nova), o correio daquela vez se perde: na abertura seguinte os dias
  fora já são poucos. — Custo se errado: raro (atualização e 14 dias fora na mesma volta).
- **Aniversário: o dia da primeira vez vai para `config.dia_instalado`** no fim dela. Quem já
  usava ganha uma data aproximada: hoje menos os dias de convivência da `Memoria` (um por dia
  aberto), que é a data mais recente possível da primeira vez; sem nenhum dia contado, fica sem
  data (sem aniversário). Uma vez no dia (o histórico das entradas diz se já saiu hoje).
  Instalado num 29/2, o aniversário dos anos sem 29 é no 28/2. Não há chapéu de aniversário na
  coleção: sai só a caixa e a fala (`entrada_aniversario`). — Custo se errado: o aniversário
  aproximado cai alguns dias depois do de verdade para quem pulou dias sem abrir.
- **A fala da caixa de ocasião é ligação no `Comportamento`** (um campo e duas linhas no
  `abrir` e na saída da caixa), com a tabela `FALA_DA_CAIXA` em `cenas_entrada.py`: a caixa e a
  saída dela já moram lá, e extrair a caixa inteira é refatoração à parte.

## Primeira vez repaginada (2026-12-13)

Pedido do dono: a abertura estava crua (fonte ruim, logo com emendas, luz fraca, travada, texto
demorando e na voz dele, configurações cheias, tudo puxado para a direita). O que mudou e por quê:

- **Ele fica desligado a projeção inteira e fora da caixa.** A caixa (`Caixa(quieta=True)`)
  abre sozinha aos 2,2 s e o isopor joga ele para fora, sem o pulo dele (só física); ela some
  como a de sempre. O visor fica apagado e as antenas caídas (`PrimeiraVez.desligado`) de
  `esperando` até `recolhendo`; só o projetor liga. Ele liga de verdade na cena de acordar
  (`ENTRADA_PRIMEIRA`, ver o item "Acorda devagar" abaixo). — Por quê: o
  momento em que ele "ganha vida" fica sendo o fim, depois dos ajustes, e não se mistura com o
  painel. Custo se errado: mexer só na cena de acordar e no `_VISOR_APAGADO`.
- **A caixa cai deslocada para ele pousar no meio** (`CAIXA_JOGA_DX`): o painel fica em cima
  dele, então ele no meio = painel no meio da tela.
- **O painel não é ele falando**: textos neutros, em terceira pessoa, sem letra a letra (a tela
  aparece inteira, com um véu de 0,28 s), duas telas de apresentação em vez de três, e as dicas
  na voz dele saíram. As primeiras falas dele são as do fim (`primeira_oi`, `primeira_olhou`).
- **Ajustes enxutos**: quatro linhas (programa, movimento, rede, versão nova), sem as dicas
  embaixo de cada uma — a dica longa ficou na dica do mouse e no leitor de tela
  (`accessibleDescription`), e uma nota só no rodapé. Campos desenhados (chave, segmentos,
  bolinhas) em vez dos do Windows, que puxavam a cor de destaque do sistema. Tudo centralizado;
  todas as telas com a mesma altura (nada pula ao trocar).
- **"Procurar versão nova" vem marcado** (pedido do dono). Para não sair nada do PC antes de a
  pessoa ver a opção, o `Motor` não chama o atualizador enquanto a projeção existe; o padrão do
  `Config` virou `True` e o campo ausente carrega `True`. — Custo se errado: quem desmarca na
  primeira vez nunca procura sozinho (o mesmo de antes).
- **"Clique para ligar"** aparece acima dele 4 s depois de pousar (antes: só o LED aos 15 s, e
  ninguém sabia que era para clicar). Janela que não pega clique; some no quieto e na tela cheia.
- **Logo sem emendas**: cada letra é uma forma só (contorno do traço unido com `simplified`),
  preenchida uma vez; o brilho é a forma desfocada uma vez (reduz e amplia) e fica em cache.
  Sem o contorno escuro: é luz.
- **Sem `QGraphicsOpacityEffect` na projeção**: numa janela transparente do Windows ele deixa o
  fundo do painel vazado enquanto anima (aparecia o que estava atrás). O esmaecer é um véu da cor
  do fundo por cima do conteúdo (`Veu`).
- **60 q/s enquanto a projeção anima** (`intervalo_relogio(animando=True)`; 20 na bateria):
  ele parado e desligado deixava o relógio em 30 (15 na bateria), e a projeção parecia travada.
  Parada nos ajustes, volta a descansar.
- **Acorda devagar, sem rodinha** (pedido do dono): ele não está carregando nada, está
  acordando. A cena segura o visor apagado enquanto o LED acende, troca para a cara normal com as
  pálpebras fechadas e abre os olhos e levanta as antenas aos poucos por um ajuste do rosto
  (`Animador.ajuste`, a direita atrás da esquerda): meio aberto, quase cochila (piscada lenta,
  antenas caem um pouco), boceja com os braços para cima e desperta (esticar). Depois acena feliz
  com a fala `primeira_oi`, olha para os dois lados e para o alto (atento, antenas balançando de
  sensor) e comenta com `primeira_olhou`, que não afirma nada sobre o que está na tela. — Custo:
  ~13 s do "Começar" até o comentário, uma vez na vida; o `primeira_feita` só grava no fim, então
  fechar no meio repete a primeira vez.
- **Carregando é uma rodinha só, no meio do visor** (pedido do dono): o olho da esquerda vira a
  rodinha (`RODINHA_W`), o da direita some (`Forma.NENHUM`); o desenho põe a rodinha no meio do
  rosto, virando com a cabeça mas sem seguir o olhar, com um trilho apagado por baixo do arco.
  Vale também para a atualização e para `[carregando]` nas falas.

## Giro no próprio eixo e livro com a capa para fora (2026-12-13)

- **O livro na mão mostra a capa** (pedido do dono): lendo, ele segura o livro aberto virado
  para si; quem olha vê a capa por fora, a lombada no meio, o "V" das folhas por cima e a página
  que vira passando por cima da capa. O `desenhar_adereco` marca `na_mao` e o `_livro` desenha o
  verso (`_livro_verso`); no chão o livro aberto continua mostrando as páginas. — Custo se
  errado: só desenho.
- **O giro é em volta do meio do corpo, com `x, y` sem girar.** O `Mundo` guarda `ang` (rad,
  + horário) e `giro`; `x, y` continuam sendo a linha dos pés *em pé* e o centro (`giro.CENTRO`,
  9 u acima) é o eixo. Assim o canto do quadro, a janela e tudo que já usava `x, y` não mudam
  com o giro; só quem precisa do ponto girado (clique na cabeça, no chapéu, ponto secreto, a mão
  da pipa e do largar no chão) passa por `giro.para_quadro`/`do_quadro`. A janela cresceu para
  2,2 × 2,2 lados (de ponta-cabeça o corpo desce abaixo dos pés). — Custo se errado: algum
  ponto que ainda usa o quadro em pé erra o clique com ele girado (o `cabeca()` do balão e do
  inventário continua em pé: com ele deitado, o balão fica um pouco mais alto).
- **Pegar pela cabeça é firme; pela antena ou patinha, ele pende** (pedido do dono). A ponta da
  antena e a patinha em repouso (os pontos secretos de antes) viram ponto preso: o corpo é um
  pêndulo rígido daquele ponto até o centro (Verlet com o ponto interpolado nos subpassos e
  teto de velocidade). Pela antena da esquerda ele pende para um lado, pela da direita para o
  outro; pela patinha, fica de ponta-cabeça. Pela cabeça ele só balança um pouco com o arrasto e,
  solto, se endireita no ar (o pouso de antes). Solto da antena ou da patinha, sai girando com o
  giro que tinha e cai tombado. Se o ponto preso fica longe demais do corpo (chão no meio), ele
  escapa da mão. — Custo se errado: quem gostava de pegar pela ponta da antena para arrastar
  reto precisa pegar pela cabeça.
- **Tombado, ele rola e assenta numa face; deitado 1,1 s, levanta sozinho** com um pulinho
  (mais alto de ponta-cabeça). O casco é a cabeça arredondada mais a metade de baixo das
  patinhas (as antenas não batem: no chão, elas deitam). Clicar nele deitado ajuda a levantar.
  Rolando mais de 5 s, assenta na face mais perto. Cenas não começam com ele tombado (`livre`
  não conta `tombado`/`levantando`). — Custo se errado: rolar parece "física de jogo" demais
  para um companheiro de escritório; o teto do giro (22 rad/s) e o atrito seguram.
- **O chapéu cai virado mais de 1,2 rad**, sem fala: a fala `chapeu_caiu` conta que subiu mais
  que ele, o que é falso num tombo. — Custo: nenhum (ele vai buscar como antes).
- **Fala da pega espera o corpo pender** (`Pegada`, regra 4.1): `pendurado_antena` só depois de
  0,3 rad, `pendurado_pe` só de ponta-cabeça (2,3 rad), para a fala não contar o que o corpo
  ainda não fez. `tombou` (cara de espiral) só quando foi a pessoa que jogou; no tropeção da
  entrada, a cena já tem as falas dela. As falas de pouso ("Caí de pé") não saem com ele deitado.
- **O tropeção da entrada usa a física nova**: tropeça, sai girando para a frente, cai de lado
  ou de ponta-cabeça (olhos em espiral), espera deitado e levanta. — Custo se errado: a entrada
  fica uns 2 s mais longa.

## Vínculo (Task 2 do plano de continuidade)

- **Quem nunca usou começa com afeto 20 (o piso), não 0.** Com só o ganho do dia (+2), 30
  dias seguidos de 0 dariam 60, abaixo do `apegado` (65), e o plano pede que 30 dias cheguem
  lá. Com 20: `conhecido` em 5 dias de uso, `apegado` em ~23. Quem já usava migra com
  `dias` × 2 (até 70), nunca abaixo de 20. — Custo se errado: o `reservado` dura só uns dias
  para quem chega agora; subir o raio "reservado" ou começar mais baixo resolve.
- **A migração é preguiçosa**: o afeto só é gravado na memória no primeiro dia aberto ou no
  primeiro ganho; antes disso ele é calculado dos `dias`. Assim o `Comportamento` recém-criado
  (com a `Memoria` vazia, antes de o app pôr a da config) não grava nada, e a troca da memória
  refaz o `Vinculo` (`Comportamento.vinculo` confere se a memória é a mesma). — Custo: nenhum.
- **Os limites por motivo ficam na memória** (`afeto_carinho`, `afeto_item`, `afeto_pausa`,
  zerados quando o `afeto_dia` muda): fechar e abrir o app não dá carinho extra no mesmo dia.
- **Efeitos só em números que já existiam**: raio de atenção ao cursor × 0,7 / 1 / 1,25,
  piscada lenta 1,6× mais no `apegado` (o resto do A2), peso da fase brincalhão (já pronto no
  `fase.py`). Nada mostra o número. — Custo se errado: no `reservado` ele olha menos para o
  cursor perto (105 px × k em vez de 150); se parecer "quebrado" para quem chega, subir o fator.

## Ritmo, progressão e falas de continuidade (Tasks 3 a 5 do plano de continuidade)

- **O almoço toma o lugar do reencontro** (12h–15h, 30+ min fora, uma vez por dia); o segundo
  do dia volta a ser reencontro. **Sono longo (30+ min) cancela só o reencontro**, não o almoço:
  ele dorme aos 3 min parado, então quase todo almoço tem sono longo e o aviso sumiria. — Custo
  se errado: o almoço some de vez; tirar a exceção do sono do almoço também.
- **Os avisos do ritmo entram como sinal das `ocasioes`** (reunião, sossego e tela cheia
  valem como para os outros) com validade de 60 s (acordar e bocejar cabem nela). O sinal ganhou
  `so_na_pausa`: o `muito_foco` fica na fila em foco e só sai parado. O reencontro é olhar e
  cara, sem sair do lugar, e fala 1 em 3; o espreguiçar junto é mudo. Por isso o
  `test_cada_ocasiao_termina_e_fala` tem a lista `CALADAS`.
- **Dias fora (3 a 13): a fala da entrada vira `reencontro_dias`**, dita no fim da entrada com a
  cara do vínculo (`_talvez` das entradas não fala). 14+ dias é a caixa do correio, que já tem
  fala. "Só aparecer" (tela cheia, reunião) não fala nada. — Custo: nenhum.
- **A caixa do item novo é uma `CaixaPapelao` com `novos`**, não uma caixa de correio com
  `conteudo`: caixa e presente (do grupo do correio) não cabem numa caixa, e o correio leva a
  fala de rede. Ela não tem menu de rede, não aceita nada e some depois de aberta, como a que
  vem de outro Blip. Não fica salva: fechado o app, ela cai de novo na próxima pausa.
- **Um grupo por vez, na ordem, por dias de uso**: quem ficou 6 dias sem abrir a caixa recebe o
  balão, depois o skate (cada um gasta um `cruza`). As cenas que usam coisas "do bolso" dele
  (café, livro, bola...) não esperam a progressão: são dele, não do inventário da pessoa.
- **Quem já usava ganha tudo** se a memória já tinha `ultimo_dia` de outro dia **ou** mais de um
  dia de uso (quem atualiza no meio do dia). Sem calendário (dia ≤ 0: testes) e antes da
  primeira decisão, tudo liberado. — Custo se errado: alguém com config limpa e Blip antigo
  recomeça com três itens; o admin tem "Liberar todos os itens".
- **Coroa a 1/60 por dia** (era 1/1000, ~2,7 anos).
- **`{item}` nas falas** (como `{nome}`): o nome do item da tabela de textos, ou "Correio" quando
  vem o grupo do correio inteiro.
