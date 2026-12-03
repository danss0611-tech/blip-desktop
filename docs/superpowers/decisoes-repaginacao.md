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
