# Blip Desktop

O Blip na tela do PC: pequeno, sempre por cima, sem moldura e sem atrapalhar.
O clique nos pixels transparentes passa para o que estiver embaixo; só a cabeça dele é clicável.

## Instalar (nos PCs)

1. Baixe o `BlipSetup-X.Y.Z.exe` mais novo em
   <https://github.com/danss0611-tech/blip-desktop/releases/latest>.
2. Dois cliques nele. Não pede administrador: instala só para quem está usando o PC.
   O Windows pode avisar "O Windows protegeu o computador" (o instalador não tem assinatura
   digital): clique em **Mais informações** → **Executar assim mesmo**.
3. Pronto: atalho no menu Iniciar e, se a caixinha ficou marcada, ele abre junto com o Windows.
   Para desinstalar: Configurações → Aplicativos instalados → Blip.

**Atualiza sozinho.** O Blip instalado procura versão nova um minuto depois de abrir e depois a
cada hora. Achou: os olhos viram uma rodinha, ele avisa, baixa, sobe de hélice pela borda de
cima da tela e volta na caixa de papelão já atualizado. Sem internet (ou com o GitHub bloqueado)
ele só não atualiza. Em tela cheia ele espera ela acabar.

## Rodar pelo código

**Abrir:** dê dois cliques em `abrir_blip_desktop.bat` (instala o PySide6 na primeira vez).
Ou, nesta pasta: `python -m blip_desktop`.

**Executável (sem precisar de Python):** `python ferramentas/empacotar.py` gera `dist/Blip/`
com o `Blip.exe`. Leve a pasta `Blip` inteira (o .exe precisa da `_internal` ao lado). As falas
ficam no `falas_desktop.md` ao lado do .exe e podem ser editadas lá.

## O que ele faz sozinho

- Mora na borda de baixo da tela (64 px no tamanho Médio). Respira, pisca, olha em volta,
  passeia de vez em quando e reage com a cara certa (molas e transições como no aparelho).
- Os olhos seguem o mouse; chegou perto, ele fica atento. Passou rápido rente a ele: susto.
- Mouse parado por 1,5 min: fica sonolento; 3 min: dorme (com bolhinhas). Mexeu, acorda.
- **Eventos aleatórios**, um de cada vez e nunca no seu caminho:
  - pequenos: olhar em volta, bocejo, espreguiçar, coçar, antena tremendo;
  - atos: acenar, dançar, assobiar, tramar, falso erro, glitch;
  - com adereços: chutar e correr atrás da **bola**, tomar **café**, ler um **livro** (e cochilar),
    **varrer** o chão, procurar algo com a **lupa**, jogar um **aviãozinho** de papel e, se houver um
    **skate** do inventário largado no chão, ir até ele e dar uma volta;
  - **pista de skate**: com o skate guardado no inventário, ele pega o celular e encomenda uma
    pista; ela cai do céu numa caixa, ele abre e anda de skate nela, com manobras no alto
    (kickflip, giro da tábua, segurando a tábua, sem as mãos). Depois guarda o skate e a pista some
    sozinha. Dá para clicar na caixa (abre), clicar na pista (pulinho) e arrastar ou arremessar as
    duas, mas não dá para guardá-las no inventário;
  - **arruma a bagunça**: um objeto do inventário esquecido no chão por 40 s, ele vai até ele,
    pega e guarda (um de cada vez, com pausas variadas; às vezes dá uma volta no skate antes);
  - **chapéus**: às vezes ele ganha chapéus. Como? Ele não conta. Tem o dele, que pode ser
    trocado por outro; jogue-o para cima e o chapéu voa (ele vai buscar);
  - com a tela: **sentar em cima da janela ativa** (e descer quando você troca de janela ou
    ela fecha), **caçar o cursor** parado, **espiar pela borda** da tela, **se esconder na barra**
    de tarefas.
- **Reage ao que você está fazendo** (ele só lê: do programa só a categoria, do que você copia só
  quantas vezes, do teclado só a luz do Caps Lock):
  - **programa na frente** (depois de uns segundos nele, com folgas): editor de texto (Bloco de
    Notas, Word, Obsidian...) ele "revisa" com a lupa; música, ele dança; também navegador, vídeo,
    planilha, apresentação, pastas, terminal, chat, Gerenciador de Tarefas e Paint;
  - **reunião**: com o **microfone ou a câmera em uso** por qualquer programa, com Teams/Zoom na
    frente, em modo de apresentação ou com "Não incomodar" do Windows, ele **fica quieto**: sem
    balão e sem começar nada, só respira e olha de canto. Volta 20 s depois e, se foi uma reunião
    longa, pergunta se você sobreviveu. Do microfone e da câmera ele só sabe "algum programa está
    usando agora" (nada é gravado nem escutado);
  - **rotina do dia**, cada uma uma vez por dia: café de manhã (a segunda tem o seu), lanche no
    almoço, café da tarde, espreguiçar no fim do expediente, comemorar na sexta à noite, bocejar à
    noite e, de madrugada, mandar você dormir (a cada 45 min);
  - **sistema**: volume no máximo (tapa os ouvidos), troca de janela em rajada (fica tonto), Caps Lock
    esquecido, muito copiar e colar, **Spotify tocando** (só com a opção ligada na bandeja: ele
    pensa no seu gosto musical; do Spotify só olha se o título da janela é de música tocando,
    nada é guardado).
  - **sono**: ele não dorme enquanto você digita com o mouse parado (do teclado o Windows só diz
    há quanto tempo foi a última tecla, nunca qual) e acorda quando você volta a digitar;
  - **bateria**: no notebook fora da tomada ele anima a no máximo 20 quadros por segundo.
- **Blips na rede** (vem **desligado**; ligue em **Achar outros Blips na rede**, na bandeja):
  acha os outros PCs da rede local com o Blip aberto, comenta quem chegou,
  quantos são e o nome deles, e troca **cartas**, **caixas** e **aviõezinhos** com eles. Cada
  Blip também conta aos outros o que está fazendo (dormindo, dançando, de skate, voando, lendo,
  de pipa, no café) e o seu comenta: "O Blip de Ana tá dormindo 💤"; se o outro está dançando,
  ele dança junto. Logo depois de chegar, se ainda não
  sabe, ele **pergunta o seu nome** num balão de escrever: é assim que você aparece para os
  outros (sem nome, aparece o nome do computador). Pela rede só vão o nome que você escolheu, o
  nome do computador, uma palavra com o humor do bichinho e o que está dentro da carta: nunca usuário, senha, arquivos ou a tela.
  Na primeira vez o Windows pergunta se o Blip pode usar a rede: permita nas redes privadas.
- **Voando**: ele vive usando a hélice (as antenas giram). No passeio voando cruza a tela por dois a
  quatro pontos no ar e pousa no chão ou no topo da janela ativa; no voo curto, em vez de andar,
  dá um pulo de hélice até outro ponto do chão. Clicar nele no meio do voo faz ele descer.
- **Tela cheia** (jogo, vídeo, F11): ele some pela borda de baixo, para de falar e quase não gasta
  CPU; quando a tela cheia acaba, volta espiando.
- Fala de vez em quando, letra a letra, num balão acima da cabeça.

## Com o mouse

| Você faz | Ele |
|---|---|
| Clique na cabeça | dá um pulinho e responde |
| Vários cliques seguidos | fica bravo; insistindo muito, tem surpresa |
| Clique enquanto ele fala | completa a frase de uma vez |
| Segurar o clique | carinho: corações (e nega que gostou) |
| Arrastar | leva ele; soltando, ele cai e quica no chão (ou na janela) |
| Arrastar e jogar | voa e quica; de muito alto, leva um susto |
| Sacudir enquanto arrasta | fica tonto |
| Deixar o mouse parado em cima | fica curioso |
| Clicar na bola ou no avião soltos | peteleco: a bola pula, o avião cai |
| Botão direito na cabeça | abre o **inventário**: um balão com 3 objetos à vista e setas `‹ ›` (ou a rodinha do mouse) para ver os outros; a lista dá a volta. Tem Bola, Livro, Avião de papel, Balão, Skate, Pipa, Tinta, Papel, Carta e Caixa |
| **Cabide** no inventário (quando já tem chapéu) | clicar nele (ou na setinha) abre a **arara de acessórios**: uma coluna que cresce do próprio inventário, em cima do cabide, com os chapéus ganhos; arraste um dali como qualquer objeto. Clicar de novo recolhe. A setinha `^` no alto (ou a rodinha) mostra os próximos |
| Afastar o mouse do inventário | ele fecha (também fecha sozinho depois de uns segundos sem uso) |
| Arrastar um objeto do inventário até o desktop | ele nasce na mão do mouse e o inventário some (soltar em cima do Blip não guarda mais); soltando, cai com física (soltando em movimento, é arremessado) |
| Clicar no livro | abre ou fecha; arrastado e jogado, ele gira e tomba |
| Arremessar o avião | ele planeia para o lado do arremesso (solto parado, só cai) |
| Soltar o balão | ele sobe até o topo da tela, balança e assenta; depois de ~30 s murcha e desce até o chão |
| Clicar no balão | estoura em confete e volta para o inventário |
| Arremessar o skate | ele rola longe e, se bater na parede, volta dando uma volta; clicar nele parado dá um kickflip |
| Soltar o skate encostado no Blip | ele sobe e anda de skate de um lado para o outro; clicar nele no meio faz ele descer |
| Arrastar o Blip e soltar em cima de um skate parado | ele já cai em cima e sai andando |
| Arrastar a pipa | ela vem com a **linha** na mão do cursor e voa acima e atrás dele (andando, sobe mais); soltando, cai e fica deitada no chão, e a linha some. Pegando de novo, a linha volta |
| Soltar a linha da pipa encostado no Blip | ele assume a linha: corre um pouco, empina dando puxões, recolhe e guarda. Clicar nele ou na pipa: ele solta e ela cai |
| Clicar na linha da pipa do Blip | **corta**: o pedaço dele some e a pipa cai arrastando o resto da linha; agarrando esse pedaço (antes de ela pousar), você empina |
| Jogar a bomba de tinta | estoura ao bater forte (ou ao clicar) e deixa uma mancha que some em uns 7 s; o clique atravessa a mancha. No máximo 3 manchas; a bomba volta para o inventário |
| Clicar no papel | abre um balão para **escrever** (Ctrl+Enter, clicar fora ou afastar o mouse fecha e guarda o texto); no papel que veio de outro Blip, mostra o que ele escreveu |
| No balão do papel, **✈ nome** de um Blip da rede | **aviãozinho**: o Blip dobra o papel, joga com força para a borda da tela mais perto e o avião sai voando por ela; no outro PC ele entra voando pela borda, plana e pousa. Clicar no avião pousado desdobra o papel e abre para ler |
| Clicar na carta | abre ou fecha. **Aberta**, solte ou jogue um papel em cima dela: vai para dentro (a carta só leva papel e rabisco) |
| Clicar na caixa | abre ou fecha as abas. **Aberta**, solte ou jogue qualquer objeto do inventário em cima dela (bola, livro, avião, balão, skate, pipa, tinta, papel, rabisco, até uma carta com os papéis dela; só outra caixa não): vai para dentro e fica espiando pela boca |
| Botão direito no rabisco | balão de **rabiscar**: arraste para desenhar nas 5 cores da tinta, botão direito apaga; fechar guarda. O que veio de outro Blip só abre para ver |
| Papel de presente numa caixa | solte ou jogue o **papel de presente** numa caixa **fechada**: ela vira presente, com fita e laço. Clicar no presente rasga o papel; o clique seguinte abre |
| Botão direito na carta ou na caixa | balão com os **Blips da rede**: escolha um e ela sobe e vai; o Blip diz se chegou. Também esvazia; clicar fora ou afastar o mouse fecha o balão |
| Chegou carta | a **carta** cai do alto, fechada, e fica parada até você abrir (clique); o Blip diz de quem é, e com o mouse em cima aparece o remetente. Abrindo, saem os papéis |
| Chegou presente | a caixa cai **embrulhada**; o primeiro clique rasga o papel, o segundo abre. Um Blip de versão antiga recebe uma caixa comum |
| Chegou caixa | a **caixa** cai do alto e espera; abrindo, o que tem dentro pula para fora e ela some. A **bomba de tinta** que veio sai voando pela tela e estoura num lugar qualquer |
| Botão direito num objeto que veio de outro Blip | joga fora (ele some) |
| Botão direito num objeto do inventário | guarda de volta (só um de cada por vez) |
| Clicar enquanto ele espia da borda | ele volta |
| Clicar enquanto ele dorme | acorda assustado |
| Clicar nele durante uma cena | a cena acaba na hora e os adereços somem; se era travessura (tramar, caçar o cursor, varrer), ele é pego no flagra |

## Ícone na bandeja

- **Silenciar**: sem balões.
- **Fala**: pouco, normal ou muito.
- **Agitação**: calmo, normal ou agitado (quantas cenas por hora).
- **Tamanho**: pequeno (48 px), médio (64 px) ou grande (88 px).
- **Chamar o Blip**: acorda e traz ele de volta, subindo pelo meio da borda de baixo.
- **Esconder / trazer de volta (Ctrl+Alt+B)**: some na hora, como na tela cheia; de novo, volta.
  O atalho **Ctrl+Alt+B** funciona de qualquer programa (se outro programa já usa a
  combinação, só a bandeja vale).
- **Achar outros Blips na rede**: liga e desliga a rede local (vem desligada).
- **Bloquear um Blip da rede**: lista quem está na rede agora; o bloqueado some da lista e nada
  dele chega. "Desbloquear todos" desfaz.
- **Comentar a música do Spotify**: vem desligado; ligado, ele olha se o título da janela do
  Spotify é de música tocando (o título é comparado e esquecido).
- **Meu nome na rede...**: o nome que os outros Blips da rede veem.
- No topo, a **versão** que está rodando (ajuda a saber o que cada PC tem).
- Só na versão instalada: **Abrir com o Windows** (liga e desliga) e **Procurar atualização**
  (procura agora; se não tiver nada, ele diz).
- **Sair**.

As escolhas ficam em `%APPDATA%\BlipDesktop\config.json` (a gravação anterior fica em
`config.bak.json`, e ele volta por ela se a config estragar). Erros vão para
`%APPDATA%\BlipDesktop\logs\blip.log`, que só fica no seu PC.

## Falas

Todas as falas estão em `falas_desktop.md`, um arquivo só. **Pode editar à vontade**; o Blip
lê o arquivo ao abrir (se ele sumir, sobram três falas embutidas).

- Formato: `## gatilho` e, embaixo, um bloco ```` ```text ```` por fala; `|` é pausa, `[cara]`
  muda a expressão, `~assim~` é pensamento. Um `### RARA` vale para os blocos seguintes da seção.
- No topo do arquivo há a tabela de gatilhos: quando ele diz cada um.

## Peso

Medido neste PC (Python + Qt, 60 quadros/s animando, 30 parado, 10 escondido), em % de **um**
núcleo: ~5% parado, ~9% com o mouse em uso, ~12% durante cenas, 0,7% escondido em tela cheia.
Num processador de 12 threads isso aparece no Gerenciador de Tarefas como 0,4% a 1%.

## Para quem mexe no código

- **Testes:** `python -m pytest tests -q`
- **Menu admin:** `python ferramentas/admin.py` abre o Blip pelo código com um painel ao lado:
  disparar qualquer cena, cara ou fala, ganhar/vestir chapéus, ativar segredos, mexer na
  memória, fingir carta/caixa/aviãozinho chegando, fingir a atualização e fingir a data (Natal,
  Ano-Novo, amanhã). Usa uma config separada (`admin-config.json`); `--config-real` usa a de
  verdade e `--sem-rede` não aparece para os outros Blips. Não vai no instalador.
- **Publicar uma versão** (os PCs instalados se atualizam sozinhos): uma vez, instale o Inno Setup
  (`winget install JRSoftware.InnoSetup`). Depois, no branch `main` e sem nada por commitar:
  `python ferramentas/publicar.py 1.1.0 "o que mudou"`. Ele grava a versão em
  `blip_desktop/__init__.py`, roda os testes, gera o executável e o `dist/BlipSetup-1.1.0.exe`
  (`ferramentas/blip.iss`), commita, cria a tag `v1.1.0`, envia e cria o release no GitHub com o
  SHA-256 do instalador nas notas (o Blip confere o arquivo baixado por ele). A atualização em
  si é `blip_desktop/atualizacao.py` (procura, baixa, agenda) e a cena `ATUALIZAR` em `cenas.py`.
- **Folhas de conferência:** `python ferramentas/folha.py caras SAIDA.png` (todas as caras),
  `... gif SAIDA.gif troca` (troca de humor), `... cena SAIDA.gif BOLA` (uma cena do diretor) e
  `... balao SAIDA.png` (o balão em todas as posições, entrada e saída) e
  `... solto SAIDA.gif NOME [cair|jogar|clicar|empinar] [SEGUNDOS] [ESCALA]` (um objeto do
  inventário: solto parado, arremessado, clicado ou levado num vaivém antes de soltar — a pipa
  na linha; ex.: `... solto skate.gif skate jogar 8 1.0`). Cenas que precisam de objeto:
  `... cena SAIDA.gif SKATE`, `... cena SAIDA.gif PISTA`, `... cena SAIDA.gif PIPA` (pipa entregue) e
  `... cena SAIDA.gif GUARDAR:NOME` (um objeto esquecido ao lado) e
  `... cena SAIDA.gif ATUALIZAR` (a atualização fingida: rodinha, falas e a subida).
- Lógica em Python puro (`mundo`, `animacao`, `rosto`, `comportamento`, `diretor`, `cenas`,
  `aderecos`, `tela_win`, `ocasioes`); Qt só no desenho e nas janelas (`corpo`, `janela`, `balao`,
  `janela_adereco`, `janela_mancha`, `janela_linha`, `inventario`, `bandeja`, `app`). A linha da
  pipa é `linhas.py` (pura) e uma janelinha que só pega o clique numa faixa em volta do traço. Um objeto novo do
  inventário é uma classe em `aderecos.py` (física, `clicar`, `estado_desenho`, avisos) com uma
  linha em `FABRICAS`, o desenho em `desenho_aderecos.py` e as falas em `falas_desktop.md`. A leitura do Windows é só leitura (janela ativa e programa, a cada 100 ms, em `tela_win`;
  volume, Caps Lock e área de transferência, a cada 1 s, em `sinais_win`). Uma categoria de programa
  nova é uma linha em `ocasioes.EXES` e outra em `APPS`, mais as falas em `falas_desktop.md`.
- **Ideias para depois:** `docs/superpowers/ideias.md`.
- **Rede e correio:** `rede.py` (anúncio UDP na porta 47231, cartas por TCP; threads, sem Qt)
  e `correio.py` (o que cabe numa carta). Para pôr um **objeto novo dentro da carta**, registre o
  tipo em `correio.OBJETOS` (como salvar, como conferir o que chega de fora, como recriar o
  adereço): a carta, o envio e a chegada já tratam qualquer tipo registrado; tipo desconhecido
  vindo de outra versão é ignorado. O balão de escrever e de escolher é `balao_form.py`.
- **Futuro:** `blip_desktop/ponte.py` é a interface vazia para falar com o Blip dispositivo.
