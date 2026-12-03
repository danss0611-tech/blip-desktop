# Blip Desktop — Repaginação (design)

Data: 03/12/2026 · Situação: aguardando aprovação

## 1. Por quê

O Blip do aparelho está bom: tem molas no rosto, a troca de cara acontece escondida
numa piscada, ele respira, as antenas têm inércia, e as marcações das falas
(`[recusando]`, `|`, `~pensamento~`) mexem no rosto no momento certo. O Blip desktop é uma
cópia crua disso: 104 px, 5 caras fixas que trocam no estalo, piscar liga/desliga,
anda em velocidade constante, cai reto, desenho sem suavização, e a janela muda de
tamanho a cada quadro quando aparece o balão. Também não tem graça de assistir:
clique é sempre carinho, a fala é uma frase sorteada a cada ~90 s, e ele fica
"surpreso" toda vez que o mouse passa perto.

O dono quer: **menor**, **animação fluida**, **expressões coerentes** e uma **lógica
divertida para quem vê**, com **eventos aleatórios** em que ele **interage com objetos**:
adereços próprios dele (bola, café, livro…) **e** coisas da tela (cursor, barra de
tarefas, topo da janela aberta), **sem atrapalhar o trabalho**.

## 2. Objetivos, não-objetivos e anti-objetivos

**Objetivos**
- O Blip desktop é o **mesmo personagem** do aparelho: mesmas caras, mesmo jeito de mexer,
  mesmas marcações de fala.
- Tudo se mexe por **mola** ou por **física**: nada pula de um valor para outro.
- Menor: **64 px** por padrão, com tamanho ajustável na bandeja.
- Um **diretor de eventos** sorteia cenas curtas (com adereços e com a tela), com pesos,
  sem repetir e com cota por hora.
- O rosto sempre **combina com o que acontece**: ele reage primeiro com o corpo e depois
  com o texto.

**Não-objetivos (agora)**
- Som (o desktop continua mudo).
- Conversar com o aparelho (`ponte.py` fica como está).
- Atravessar de um monitor para outro andando.
- Inteligência real (ler o que está na tela, saber qual programa está aberto).

**Anti-objetivos (se acontecer, falhou mesmo funcionando)**
- **Atrapalhar:** mover janelas, mexer no cursor, roubar foco, cobrir a janela ativa,
  aparecer por cima de jogo ou vídeo em tela cheia, ou falar no meio do trabalho a toda hora.
- **Clippy:** interromper sem motivo, repetir a mesma piada, ser difícil de calar.
- **Tranco:** qualquer salto visual (cara trocando no estalo, janela piscando, posição
  teleportando).
- **Peso:** gastar CPU perceptível parado (meta: < 2% de uma CPU parado, < 5% animando).

## 3. Restrições

- Windows 11, Python 3.12, PySide6 6.12 (já instalados). Sem dependências novas;
  Win32 só por `ctypes`.
- Monitores com escala de DPI: o Qt trabalha em pixel lógico e o Win32 devolve pixel
  físico. Toda coordenada vinda do Win32 é dividida pelo `devicePixelRatio` da tela.
- A pasta não é repositório git. **Chamada minha:** antes de mexer, crio um repositório git
  local e faço um commit com o estado atual, para dar para voltar atrás.

## 4. Abordagens

| | Caminho | Ganha | Perde |
|---|---|---|---|
| **Escolhida** | Evoluir o app PySide6 atual e portar o motor do aparelho (`mascote.cpp`, `mascote_regras.cpp`, `diretor.cpp`, `fala.cpp`) para Python | Mesmo personagem do aparelho; aproveita bandeja, config e testes; é leve | Escrever física e cenas em Python; redesenhar no QPainter com suavização |
| Descartada | Refazer em web (Electron/Tauri + canvas) | Animação web fácil | Troca toda a base, pesa ~100 MB de RAM, perde os testes |
| Descartada | Quadros desenhados à mão (sprites) | Bonito com artista | Cada cara vira dezenas de desenhos; as marcações deixam de valer o mesmo que no aparelho |

O dono deixou o "como" comigo (pediu resultado); a escolha é minha, pelo motivo acima.

## 5. Visão geral: antes e depois

| | Hoje | Depois |
|---|---|---|
| Tamanho | 104 px fixo | 64 px (Pequeno 48 · Médio 64 · Grande 88) |
| Quadros | 30/s com dt fixo | 60/s com o tempo real entre quadros |
| Desenho | sem suavização, posição em pixel inteiro | suavizado, posição fracionária |
| Caras | 5 formas fixas | os 27 humores do aparelho, com mola em cada medida |
| Troca de cara | no estalo | escondida numa piscada de 140 ms (igual ao aparelho) |
| Piscar | 0,12 s liga/desliga | pálpebra desce e sobe; às vezes piscada dupla |
| Corpo | parado | respira; antenas com inércia; mãos aparecem quando agem |
| Andar | velocidade constante, vira no estalo | acelera e freia por mola, quica a cada passo, cabeça vira para o caminho |
| Cair | 900 px/s reto | gravidade, quica, achata ao pousar |
| Arrastar | teleporta | fica pendurado, balança, pode ser jogado; chacoalhar deixa tonto |
| Clique | sempre carinho | toque = cutucada (vai ficando irritado); segurar = carinho |
| Mouse perto | "surpreso" o tempo todo | atento (olho estreito, antenas em pé); susto só se o mouse chegar rápido |
| Sono | dorme de repente após 2 min | sonolento (boceja) → dorme → sonha; acorda aos poucos |
| Fala | texto inteiro de uma vez, 5 s fixos, marcações apagadas | letra por letra, com pausas; marcações mexem no rosto; tempo de leitura pelo tamanho; pensamento em balão de nuvem |
| Vida própria | passeia e fala ao acaso | diretor de eventos com cenas, adereços e interação com a tela |
| Janela | muda de tamanho a cada quadro | tamanho fixo que só se move; balão em janela separada |

## 6. Arquitetura

Tudo que decide fica em Python puro (sem Qt) e tem teste. O Qt só desenha, mede o mouse e
mostra janelas.

```
blip_desktop/
  mola.py          Mola + mola_passo (porta de molaPasso)            [puro]
  rosto.py         Humor, OlhoParam, Rosto, rosto_do_humor, efeitos,
                   humor_vivo, troca por piscada, ritmo do olhar      [puro]
  animacao.py      Animador: dono das molas, piscar, olhar, mãos,
                   respiração, antenas; devolve um Quadro por tick    [puro]
  mundo.py         Corpo no espaço: chão, superfícies, andar, pular,
                   gravidade, arrastar/jogar, sumir pela borda        [puro]
  fala.py          Lê marcações, ritmo letra a letra, dispara marcas  [puro]
  falas.py         Bancos de falas por gatilho, sorteio sem repetir   [puro]
  diretor.py       Catálogo de eventos, pesos, cota, anti-repetição   [puro]
  cenas.py         Roteiros dos eventos (passos com tempo)            [puro]
  adereços/        Física e estado de cada adereço (bola, avião…)     [puro]
  comportamento.py O "cérebro": junta entrada, sono, reações,
                   diretor, cenas, fala; comanda animação e mundo     [puro]
  tela_win.py      Win32 via ctypes: janela em primeiro plano,
                   retângulo real, tela cheia (interface trocável)
  corpo.py         Desenha o Quadro no QPainter (porta de roboDesenhar)
  desenho_adereços.py  Desenha cada adereço
  janela.py        Janela do Blip (tamanho fixo, só move)
  balao.py         Janela do balão (aparece, segue o Blip, some)
  janela_adereço.py Janelinha de adereço solto (transparente a clique)
  bandeja.py       Menu da bandeja
  config.py        Config salva
  app.py           Liga tudo
```

`comportamento.tick(dt, entrada) -> Saida` recebe o tempo e o estado do mouse e da tela, e
devolve o que desenhar: o `Quadro` do Blip, a posição dele, o balão (texto visível, tipo
fala/pensamento) e os adereços soltos. A janela não toma decisão nenhuma.

## 7. Corpo e animação (porta do aparelho)

Fonte da verdade: `C:\dev\Arduino\dan_device\mascote.cpp`, `mascote_regras.cpp` e `mascote.h`.
Portar **os números como estão**, para os dois Blips mexerem igual.

- **Mola** (`molaPasso`): oscilador amortecido, Euler semi-implícito, passinhos de no máximo
  20 ms, dt cortado em 0,1 s. Também ganha `impulso(m, v)` (soma velocidade), usado para
  pousos e sustos.
- **Rosto por humor** (`rostoDoHumor`): os 27 humores com olho (w, h, pálpebra de cima,
  inclinação, pálpebra de baixo, dx, dy, forma, brilho), virar, achatar/esticar (sx, sy),
  pop e queda de cada antena.
- **Molas por medida**, com as mesmas frequências e amortecimentos do aparelho (olho
  5 Hz/0,55; virar 3/0,6; cabeça 4/0,45; pop 5/0,5; antena 3/0,35; balanço 2,5/0,3).
- **Troca por piscada** (`TrocaHumor`, 140 ms): a forma do olho (pílula, ^, ‿, coração, X)
  só troca com o olho fechado.
- **Piscar**: a pálpebra desce e sobe em 150 ms (600 ms se estiver sonolento); 1 em 6 vira
  piscada dupla; espera de 2,2 a 5,6 s.
- **Olhar**: passeia sozinho no ritmo do humor (`mascoteRitmoOlhar`). Quando há um alvo
  real (cursor, bola, avião), o olhar vai até ele: direção do Blip até o alvo, alcance
  máximo a 300 px × escala. A cabeça vira um pouco para onde ele olha (`virar += olharX × 0,3`).
- **Efeitos** (`efeitoAplicar`): meneio, susto, suspiro, bocejo, tremor, revirar, murchar,
  esticar, balanço, assobio, corações; e a vida própria de cada humor (`humorVivo`).
- **Gestos das mãos**: acenar, comemorar, coçar, dançar, cintura, cruzar, esfregar, rosto,
  segredo, esconder, pender; e os do desktop: **segurar adereço** (uma mão ou as duas
  num ponto dado pela cena) e **pendurado** (mãos pra cima ao ser arrastado).
- **Respiração**: período de 1,9 s (no sono, o mesmo ciclo dos Z); quica a cada passo ao andar.
- **Antenas com inércia**: aceleração vertical da cabeça → queda; aceleração do virar →
  balanço (fatores do aparelho). Ao ser arrastado, entra também a aceleração do corpo na tela.
- **Falando**: a cada vogal digitada, o LED das antenas acende e os olhos apertam 18%
  (como `mascoteAnimSilaba`).
- **Desenho**: suavização ligada, tudo em `QPointF/QRectF`. Pálpebras são polígonos na cor
  do visor, recortados no retângulo do olho. Cores do aparelho (cabeça 200,206,220; membros
  120,128,148; visor 10,14,24; rosa 255,86,150; olhos 120,220,255). Efeitos portados:
  ZZZ, bolha de sono, corações subindo, bolinhas de pensamento, notas.
- **Quadro de desenho**: o mesmo 26 × 26 u do aparelho; u = lado/26.

## 8. Mundo: posição, movimento e física (`mundo.py`)

Tudo em pixel lógico; a velocidade e a gravidade escalam com o tamanho (k = lado/64).

- **Superfícies**: o **chão** é a borda de baixo da área útil (em cima da barra de tarefas),
  as **laterais** são as bordas da tela, e o **topo da janela ativa** entra quando ela é
  elegível (§11).
- **Andar**: deslocamento por mola (1 Hz, amortecimento 0,9, como `passeioM`), com
  velocidade máxima de 45 px/s × k. A cabeça vira para o caminho conforme a velocidade, e o
  corpo quica a cada passo.
- **Pular**: antecipação (achata por 120 ms) → salto em arco até o alvo (velocidade
  calculada pela altura) → pouso com achatamento por impulso na mola da cabeça.
  Para alvos a mais de 250 px × k de altura, ele **voa de hélice**: as antenas giram como
  hélice e ele sobe devagar, balançando.
- **Gravidade**: 2600 px/s² × k. Ao pousar: perde 65% da velocidade vertical (quica até
  parar), achata proporcionalmente à velocidade, e queda grande (> 400 px) dispara susto.
- **Arrastar**: o corpo segue o cursor pelo ponto em que foi pego. A cabeça inclina com a
  velocidade horizontal, as antenas atrasam e as mãos sobem ("pendurado"). Cara: PEGO
  enquanto está no ar.
- **Jogar**: ao soltar, a velocidade é a média dos últimos 80 ms de arrasto (máximo
  2500 px/s × k). Ele bate nas bordas da tela (perde 50%) e cai com gravidade.
- **Chacoalhar**: 4 ou mais inversões de direção horizontal acima de 800 px/s em 1,5 s
  deixam ele **tonto** (CONFUSO + revirar + fala de tontura). Leva 10 s para poder ficar
  tonto de novo.
- **Sumir pela borda**: a mola de sumir do aparelho (`sumirM`), recortada na linha do chão,
  dá a impressão de que ele desce atrás da barra de tarefas. A lateral funciona igual: sai
  pela borda e espia.
- **Limites**: ele nunca sai da tela atual, a não ser nas cenas de sumir/espiar. Se a tela
  mudar (resolução, monitor desligado), ele volta para o chão da tela principal.

## 9. Interações com o usuário

| O que o usuário faz | O que o Blip faz |
|---|---|
| Mouse chega perto (< 150 px × k) | ATENTO: olho estreito, antenas em pé, olhar acompanha. Sai do atento com 1 s de folga (sem piscar entre os dois). |
| Mouse chega rápido (> 1500 px/s × k, entrando a < 90 px × k) | Susto (EF_SUSTO + SURPRESO 1 s). Leva 8 s para poder levar outro susto. |
| Mouse parado em cima dele por 2 s | Olha pra cima, para o cursor, com cara de PERGUNTA. |
| Toque (solta em menos de 400 ms, sem arrastar) | **Cutucada**, como o BACK do aparelho, contando as seguidas (cada uma a menos de 8 s da anterior): 1ª e 2ª = papo; 3ª a 6ª = vai ficando irritado (BRAVO + as 4 falas "BACK insistente", em ordem); 7ª = easter egg; da 8ª em diante = RECUSANDO calado. Zera depois de 30 s sem cutucar. Tocar enquanto ele fala completa o texto na hora (e não conta como cutucada). |
| Segurar parado 600 ms | **Carinho**: olhos ^ ^, bochechas coradas, corações subindo; nega na fala ("Isso não é carinho. É calibração."). |
| Arrastar | Pendurado, balança (§8). |
| Soltar no ar / jogar | Cai com física; ao pousar, sacode a cabeça (meneio curto). Se foi longe e rápido: tonto. |
| Chacoalhar | Tonto (§8). |
| Clicar num adereço solto | A bola leva um peteleco na direção do clique; o avião cai; o Blip olha e reage. |
| Clicar no meio de uma travessura (tramando, caçando o cursor, varrendo) | **Pego no flagra**: PEGO + mãos escondidas + fala de flagra. A cena acaba. |
| Clicar ou arrastar no meio de qualquer outra cena | A cena acaba na hora: o adereço da mão some encolhendo (mola, ~200 ms); adereço solto (bola, avião) some com fade. Depois vale a reação normal do clique/arrasto. |

**Ao abrir o app**: ele sobe de trás da barra de tarefas no meio da tela (a cena de sumir ao
contrário), dá um pulinho e diz uma fala OI.

## 10. Ciclo do dia (sono)

- **Acordado** → 90 s sem mexer o mouse → **Sonolento** (pálpebra pesada, boceja a cada
  9–16 s, para de passear) → mais 90 s → **Dormindo** (olhos ‿, Z subindo, cabeça pendendo,
  bolha de sono rara, pensamentos de sonho sem voz em balão apagado a cada ~40 s).
- Ao **mexer o mouse**: dormindo → sonolento por 2 s → boceja e se espreguiça → normal.
  Sonolento → normal na hora.
- **Clique nele dormindo**: susto + SONO-03 ("Quem me acordou? Ah. Você. Claro.").
- Entre 22h e 4h, o diretor puxa mais bocejos e pensamentos de sono.

## 11. Diretor de eventos (`diretor.py`)

Porta do `diretor.cpp`: categorias com intervalos próprios, pesos, anti-repetição (fora
dos últimos 6 e de grupo diferente do último), cota de "atos" por hora, e eventos raros
com bilhete diário.

- **Só age com o Blip livre**: acordado, sem cena, sem fala, sem ser arrastado, sem
  reação em curso, e sem tela cheia.
- **Ritmo pelo uso**: se o mouse se mexeu nos últimos 5 s, saem só microeventos (você está
  trabalhando); com 20 s ou mais de mouse parado, sai tudo (você está olhando). Depois de
  um clique nele, o próximo ato espera pelo menos 10 s.
- **Nível "Agitação"** (bandeja): Calmo / Normal / Agitado mudam a cota de atos por hora
  (6 / 12 / 20) e o intervalo (×1,5 / ×1 / ×0,6).

**Catálogo** (peso entre parênteses; "fala?" = se pode soltar uma fala na cena):

*Micro (a cada 6–20 s)*: olhar em volta (30), piscadela (12), antena treme (10), bocejo (8),
espreguiçar (8), coçar a cabeça (10), tique (4), passeio curto (12).

*Atos (a cada 30–120 s, contam na cota)*:

| Evento | Grupo | O que acontece |
|---|---|---|
| Acenar (8) | gesto | Acena para o cursor. |
| Dançar (6) | corpo | Dança 3 s com os olhos em arco-íris. |
| Assobiar (6) | som | Olha pra cima, antenas sobem e descem. |
| Cantarolar (6) | som | Balança no compasso, com notas saindo. |
| Tramar (8) | trav. | Esfrega as mãos olhando para o cursor (dá para pegar no flagra). |
| **Bola** (10) | adereço | Tira a bola, chuta; a bola rola e quica pela barra de tarefas; ele corre atrás, empurra mais uma ou duas vezes, pega e guarda. |
| **Café** (8) | adereço | Caneca com vapor; bebe (olhos ^ ^), suspira; às vezes pensa "Aquele café virou promessa." |
| **Livro** (8) | adereço | Lê com o olhar correndo linha por linha e vira a página; 1 em 3 vezes cochila lendo, o livro escorrega e ele acorda num susto. |
| **Vassoura** (6) | adereço | Varre um trecho da barra de tarefas levantando pozinho; termina orgulhoso. |
| **Lupa** (6) | adereço | Vai até o cursor (ou a borda da janela ativa) e inspeciona: um olho fica enorme atrás da lente; termina em PERGUNTA ou ACHEI. |
| **Aviãozinho** (6) | adereço | Dobra (esfrega as mãos), arremessa; o avião planeja pela tela em onda e pousa; o Blip acompanha com a cabeça; comemora se foi longe e murcha se caiu perto. |
| **Sentar na janela** (8) | tela | Pula (ou voa de hélice) até o topo da janela ativa e fica sentado nela, olhando o movimento (§12). |
| **Caçar o cursor** (6) | tela | Com o cursor parado no chão ou perto dele: chega de fininho (TRAMANDO, passos lentos) e pula para "pegar" o cursor (as mãos fecham nele, sem mexer o cursor). Se você mexer o cursor antes: PEGO, "Escapou." |
| **Espiar da borda** (5) | tela | Sai pela lateral da tela, some de 10 a 30 s e volta espiando com metade do corpo. Clicar nele enquanto espia chama de volta. |
| **Esconder na barra** (5) | tela | Desce atrás da barra de tarefas, some e volta com um pulinho (cena de sumir do aparelho). |

*Raros (bilhete diário)*: glitch de pixel (1 em 200 dias), falso erro (olhos X por 2 s,
"Brincadeira."; 1 em 200), HAL (1 em 500).

*Pensamentos (a cada 40–150 s, só com fala ligada)*: balão de nuvem, sem voz.

## 12. Interação com a tela (`tela_win.py`)

- **Janela ativa elegível**: é a janela em primeiro plano (`GetForegroundWindow`), visível,
  não minimizada, não maximizada, não é janela do Blip nem do shell (`Progman`, `WorkerW`,
  `Shell_TrayWnd`), tem pelo menos 300 px × k de largura, e o topo dela fica a pelo menos
  lado + 8 px abaixo do topo da tela. Retângulo real por
  `DwmGetWindowAttribute(DWMWA_EXTENDED_FRAME_BOUNDS)`, convertido para pixel lógico.
- **Sentado na janela**: a base do Blip fica **sobre** a borda de cima (ele ocupa o espaço
  acima da janela, nunca a barra de título), longe dos 160 px × k da direita (botões de
  fechar). Se a janela se mexe, ele vai junto. Se ela é minimizada, fechada ou some, ele cai
  com gravidade. Se outra janela fica em primeiro plano por mais de 3 s, ele desce (pula
  para o chão).
- **Tela cheia**: se a janela em primeiro plano cobre o monitor inteiro do Blip (jogo,
  vídeo, apresentação), ele some pela borda de baixo, o diretor e a fala pausam, e ele volta
  espiando quando a tela cheia acaba.
- **Cursor**: só é lido, nunca movido.
- **Clique**: pixel totalmente transparente deixa o clique passar para o que está atrás (o
  Windows já faz isso em janela com transparência por pixel; verificar). Adereços soltos são
  sempre transparentes a clique, menos a bola parada (dá para dar peteleco).
- Leitura do Win32 a cada 100 ms (não por quadro).
- A interface `Tela` tem uma versão falsa para os testes.

## 13. Fala (`fala.py`, `falas.py`, `balao.py`)

- **Marcações** (formato do banco do aparelho): `[nome]` e `[nome:ms]` mudam a cara/gesto
  na posição exata do texto, com a tabela de `reacoes.cpp` (humor, gesto, duração, efeito,
  pulo). `|` é pausa. `~texto~` é pensamento: linha própria, cor apagada, rosto PENSANDO.
  `[som:x]` é ignorado (sem som). `{n}` e afins: a fala é descartada (como hoje).
- **Ritmo** (do `fala.cpp`): começa depois de 300 ms; 36 ms por letra; vírgula 170 ms;
  ponto 380 ms; `|` 540 ms; pensamento 20 ms por letra; "..." não vira três pausas.
- **Duração na tela**: depois do texto completo, fica 1,6 s + 60 ms por letra (mínimo 2,5 s,
  máximo 7 s), e some com fade de 150 ms.
- **Balão**: janela própria, tamanho calculado uma vez por fala e fixo enquanto ela dura;
  segue o Blip; rabinho apontando para a cabeça; tenta ficar em cima, senão embaixo, depois
  dos lados. Entra com "pop" de mola (escala de 0,85 a 1). Pensamento usa balão de nuvem
  com bolinhas no lugar do rabinho.
- **Quando fala sozinho**: as regras do anti-Clippy do banco. Cota pela bandeja (Pouco
  15 min, Normal 4 min, Muito 90 s). Se ninguém interagir depois de uma fala espontânea, o
  próximo intervalo dobra (até 4×); qualquer clique nele zera. Nunca fala com o mouse se
  mexendo nos últimos 5 s.
- **Bancos**:
  - `blip_banco_de_falas.md` (cópia do aparelho, sem mudar): PAPO/OI como hoje, mais as
    seções sem ID que servem no desktop, lidas por título: "Segurar BACK" → carinho;
    "BACK insistente" → cutucada irritada, em ordem; "7º toque" → easter egg;
    "Dormir e acordar" → SONO-01/02/03…; "Pensamentos soltos" → pensamento.
    Ficam de fora as falas que falam de botão/BACK/módulo/captura e não fazem sentido no PC
    (quem constrói monta a lista de bloqueio lendo o banco). Raridade: COMUM sempre; RARA no
    máximo 1 vez por sessão; ÚNICA e EASTER_EGG só pelos gatilhos delas.
  - **Silenciar** desliga as duas coisas: fala espontânea e pensamentos. Reações ao clique
    continuam com o corpo, sem balão.
  - `falas_desktop.md` (**novo**, mesmo formato): gatilhos só do desktop: abrir o app,
    arrastado, jogado, tonto, pousou de longe, sentou na janela, janela sumiu, caçar o
    cursor (pegou/escapou), pego no flagra, chamado de volta, cada adereço (algumas falas
    por cena). **Chamada minha:** eu escrevo as primeiras falas seguindo a Bíblia do Blip
    (seco, curto, afeto negado, faz reclamando, uma pausa e o veredito) e o dono revisa
    à vontade, porque é só texto.

## 14. Bandeja e config

Menu: **Silenciar** · **Fala** (pouco / normal / muito) · **Agitação** (calmo / normal /
agitado) · **Tamanho** (pequeno / médio / grande) · **Chamar o Blip** (traz de volta para o
chão, no meio da tela, com um pulinho) · **Sair**.
O ícone da bandeja é o rosto desenhado com o renderizador novo.
Config em `%APPDATA%\BlipDesktop\config.json`, com os campos novos (`tamanho`,
`agitacao`) e valor padrão quando faltar (config antiga continua valendo).

## 15. Janelas e desempenho

- **Janela do Blip**: tamanho fixo de 2,2 × lado de largura e 2,0 × lado de altura (espaço
  para adereço na mão, mãos fora da cabeça, Z e corações), sempre por cima, sem foco, sem
  botão na barra de tarefas. Só **move**, nunca muda de tamanho (muda só quando o usuário
  troca o tamanho na bandeja).
- Posição na tela arredondada só na hora de mover a janela; o desenho dentro dela usa a
  parte fracionária, então o movimento não tem degrau.
- **Relógio**: `QTimer` preciso de 16 ms; o dt é o tempo real medido por
  `QElapsedTimer` (cortado em 0,1 s). Parado (dormindo, sem nada se mexendo) cai para
  30 quadros/s.
- **Adereços soltos** (bola rolando, avião voando): cada um numa janelinha transparente a
  clique, criada quando é solto e fechada quando volta para a mão. Nada de janela do tamanho
  da tela.

## 16. Testes e verificação

- **Testes de unidade** (pytest, sem Qt, com relógio e sorteio controlados): mola (chega,
  passa do ponto, estável com dt grande); rosto (cada humor bate com o aparelho, nos números
  tirados do C++); troca por piscada (forma só troca fechado); leitor de marcações e ritmo
  da fala (tempos e posição das marcas); diretor (pesos, anti-repetição, cota, raros,
  ritmo pelo uso do mouse); mundo (gravidade, quique, jogar, limites, sentar e cair da
  janela, tela cheia); comportamento (cutucada vai escalando, carinho por segurar, tonto,
  ciclo de sono, flagra, fala espontânea com recuo).
- Os 40 testes de hoje: os que testam regra que continua valendo são adaptados; os que
  testam regra que mudou (ex.: clique = carinho) são reescritos.
- **Verificação visual**: um script desenha, fora da tela, uma folha com todas as caras e
  um GIF de cada cena e transição, para ver a fluidez; depois roda o app de verdade e
  confere na tela (screenshot): tamanho, balão, sentar na janela, tela cheia e clique
  passando pela transparência.
- **Desempenho**: medir a CPU com o app parado e animando (meta da §2).

## 17. Ordem de entrega (cada etapa já fica usável)

1. **Motor**: mola, rosto, animação, desenho novo, janela fixa a 60 quadros/s, tamanho
   menor, física de andar/cair/arrastar/jogar, fala com marcações. *Resolve fluidez,
   tamanho e coerência das caras.*
2. **Comportamento**: cutucada, carinho, atento/susto, tonto, sono, diretor com micro e
   atos sem adereço, bancos de fala, bandeja nova.
3. **Adereços e tela**: bola, café, livro, vassoura, lupa, avião; sentar na janela, caçar o
   cursor, espiar da borda, esconder na barra, tela cheia.

## 18. Chamadas minhas (para o dono conferir)

- Tamanho padrão de 64 px, com três opções na bandeja.
- Sem som.
- Toque = cutucada e segurar = carinho (como o BACK do aparelho), em vez de clique = carinho.
- Sono: sonolento aos 90 s de mouse parado e dormindo aos 3 min (hoje: dorme direto aos 2 min).
- Ele senta **em cima** da janela ativa (nunca sobre a barra de título) e desce quando você
  troca de janela por mais de 3 s.
- Some em tela cheia.
- Escrevo as falas novas do desktop; o dono revisa.
- Crio um git local com o estado atual antes de mexer.

## 19. Deixado para quem constrói

- O desenho exato de cada adereço (estilo chapado do Blip: 2–3 cores, sem contorno).
- Os tempos finos de cada cena, desde que a cena inteira dure de 4 a 15 s.
- O estilo de letra do balão (legível em 9–10 pt; hoje é Consolas 10).
