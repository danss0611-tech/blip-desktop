# Arquitetura do Blip Desktop

Para quem mexe no código. O manual de quem usa é o `LEIA-ME.md`; as regras do projeto estão no
`CLAUDE.md`; o que mudou em cada versão, no `CHANGELOG.md`; o rumo para a Steam, em
`docs/diagnostico-steam.md`.

## Rodar pelo código

**Abrir:** dê dois cliques em `abrir_blip_desktop.bat` (instala o PySide6 na primeira vez).
Ou, nesta pasta: `python -m blip_desktop`.

**Executável (sem precisar de Python):** `python ferramentas/empacotar.py` gera `dist/Blip/`
com o `Blip.exe`. Leve a pasta `Blip` inteira (o .exe precisa da `_internal` ao lado). As falas
ficam no `falas_desktop.md` ao lado do .exe e podem ser editadas lá.

## Mapa

- **O relógio**: `app.py` → o `Motor` roda 30–60 vezes por segundo (20 na bateria, 10 escondido),
  chama `Comportamento.tick` e entrega a `Saida` às janelas. O que não é desenho (mandar um
  aviãozinho pela rede, abrir um balão) vem numa fila só, `Comportamento.avisos()`, lida uma
  vez por quadro. O `Aplicador` (também em `app.py`)
  recebe toda mudança de opção — da bandeja, da janela de opções e da primeira abertura —,
  confere (`opcoes.py`), grava (`config.py`) e aplica.
- **O cérebro**: `comportamento.py` decide o que acontece em cada quadro (mouse, sono, fala,
  cenas, objetos, rede). `diretor.py` sorteia a próxima cena; `cenas.py` tem os roteiros;
  `ocasioes.py` reage ao programa na frente e à hora do dia. `fase.py` dá o jeito da meia hora
  (curioso, preguiçoso, arrumado, brincalhão, leitor; blocos de 10–20 min, sorteio próprio que
  não gasta o rng das cenas): um `vies` no `Contexto` do diretor multiplica o peso do que pode
  sair, sem soltar o que está barrado nem mexer em cota, foco ou orçamento. A ocasião vence a
  fase, e a fase não aparece (sem fala, sem aviso). `vinculo.py` guarda o afeto (0–100) na
  `Memoria`: cresce com os dias de uso e o carinho (teto de +4 por dia), só cai devagar por
  ausência (piso 20) e, pela faixa (reservado, conhecido, apegado), mexe no raio de atenção ao
  cursor, na piscada lenta e no peso da fase brincalhão. O número nunca aparece. `ritmo.py`
  repara na pessoa (volta de pausa longa, do almoço, 90 min de foco) e vira sinal nas
  `ocasioes` (o espreguiçar junto só sai na pausa); depois de dias fora, a fala da entrada vira
  a de reencontro. `progressao.py` libera os itens do inventário pelos dias de uso (quem já
  usava ganha tudo); o grupo novo cai numa `CaixaPapelao` com `novos` na pausa, e aberta solta
  os itens.
- **A chegada de cada abertura**: `entradas.py` (puro) sorteia a entrada do dia (normais de
  base, especiais de vez em quando, a caixa só em ocasião: versão nova, 14+ dias fora,
  aniversário), com o histórico no `config.json` e as regras do "Como não ficar chato" (nunca a
  mesma duas vezes seguidas, até 2 especiais por dia, sorteio próprio que não gasta o rng das
  cenas). `cenas_entrada.py` (puro) tem os roteiros (`EVENTOS`: id → evento da cena), fora do
  `CATALOGO`; o `Comportamento` só tem `abrir(entrada)`. `primeira_vez.py` (puro) é a máquina
  de estados da primeira abertura (caixa, desligado, ligando, logo, apresentação, opções,
  recolhendo, acordando; o visor fica apagado até o painel recolher); `janela_projecao.py` e
  `desenho_logo.py` são o Qt dela.
- **Sistemas** (Python puro, um `passo(dt)` cada, o `Comportamento` só chama e junta):
  `recolhimento.py` (quieto em reunião/apresentação), `sossego.py` ("Sossegar por 1 hora", da
  bandeja: quieto também, mas o que a pessoa provoca vale), `atividade.py` (teclado: não dormir
  digitando; também entra no foco), `movimento.py` (foco = tecla ou mouse nos últimos 10 s, e o
  orçamento por hora do que sai do lugar: cada evento do diretor é `fica`, `anda` ou `cruza`;
  o diretor consulta), `vizinhos.py` (repara nos outros Blips da rede: quem chegou, o que fazem, o chapéu),
  `versao_nova.py` (estado da cena de atualização: esperando, rodando, recomeça, instala),
  `guarda_roupa.py` (qual cena de chapéu vem agora: chapéu novo, troca do dia, troca sorteada),
  `skate.py` (o pedido da cena do skate, onde ele larga o skate ao descer e o susto do skate
  arremessado), `linhas.LinhasPipa` (a linha de cada pipa: quem segura, cortar, agarrar, o
  pedaço que some), `piscada.py` (a piscada lenta com o cursor parado perto, com sorteio próprio
  que não gasta o rng das cenas), `brincadeiras.py` (cócegas, rodinha do mouse e os pontos
  secretos do clique: ponta da antena e patinha; as reações usam a mesma interface das cenas),
  `postagem.py` (o que sai para a rede, o que espera na tela, onde chega o
  que vem de fora e as falas do resultado e da leitura; o formato do que viaja é o `correio`). Coisa nova vira sistema; o `Comportamento` não cresce mais.
- **O corpo**: `mundo.py` (onde ele está, física), `animacao.py` + `rosto.py` (cara e pose; o
  `rosto.py` também tem a geometria pura do quadro, como `ponta_antena_u`, que o desenho e o
  clique usam), `corpo.py` (desenho: contorno escuro, sombra de contato quando `Quadro.no_chao`,
  que o `Comportamento` atualiza a cada quadro pelo estado do mundo).
- **O giro no próprio eixo**: `giro.py` (puro) tem o casco do corpo, o pêndulo (pendurado pela
  antena ou pela patinha) e o corpo solto que gira, bate, rola e assenta numa face. O `Mundo`
  guarda `ang`/`giro` e os estados `tombado` (rolando ou deitado) e `levantando`; `x, y`
  continuam sendo a linha dos pés *sem girar* e o corpo gira em volta de `giro.CENTRO`, então o
  canto do quadro na tela não muda com o giro. Quem precisa do ponto girado (clique na cabeça,
  no chapéu, nos pontos secretos, a mão) passa por `giro.para_quadro`/`do_quadro`.
  `pegada.py` (puro) guarda por onde a pessoa pegou (cabeça, antena, patinha), quando a fala
  do arrasto cabe e os campos girados do quadro (`Quadro.angulo`, `presa`, `chao_u`); o
  `corpo.py` desenha tudo girado em volta do centro, menos os efeitos.
- **O balão**: `balao.py` (fala e pensamento) com duas paletas, escura (vidro leve) e clara
  (opaca); no automático o app escolhe pelo tema do Windows (`sinais_win.ler_tema_claro`, no
  máximo 1×/min). O inventário e o `balao_form.py` usam a mesma pintura (`pintar_vidro`,
  `pintar_sombra`) e a mesma paleta.
- **Os objetos**: `aderecos.py` (física de cada item), `desenho_aderecos.py` (desenho),
  `inventario.py`/`carrossel.py`/`arara.py` (o balão de itens e a arara de acessórios).
  `objetos.py` (puro) é o registro dos soltos na tela (ids, o arrasto do mouse, o que ficou
  esquecido no chão, o que do inventário está fora dele) e a mão dele; `pegar_do_chao` e
  `largar_no_chao` levam a mesma instância do chão para a mão e de volta (o livro continua
  aberto, o papel com o texto), e `perto` acha o item parado perto dele. O `Comportamento`
  anda pelo registro no passo dos adereços (física, falas, correio, susto). `usos.py` (puro) é
  o que ele faz com o item da pessoa: o pedido da entrega (bola, livro; skate e pipa têm o
  deles) e `atingiu` (item jogado nele: bola e livro voltam, o avião passa por cima dele
  abaixado).
- **O estilo**: `docs/estilo-visual.md` é o guia (contorno único, luz chapada com um tom de
  sombra, detalhe mínimo, sem texto no desenho; paleta-mãe); `estilo.py` tem as constantes dele em Python puro e
  `desenho_estilo.py` os pincéis em Qt (`peca`, `lua`, `detalhe`, `fio`) que o Blip, os
  chapéus e os adereços usam. O que vai na mão tem um ponto de pega em
  `desenho_aderecos.PEGA` (`desenhar_na_mao` encaixa a pega no centro da mão).
- **O Windows** (só leitura): `tela_win.py` (janela ativa e tipo de programa, 10×/s),
  `sinais_win.py` (volume, Caps Lock, contagem da área de transferência, microfone/câmera em uso,
  estado de avisos, última tecla, bateria, 1×/s), `atalho_win.py` (Ctrl+Alt+B),
  `inicio_win.py` (abrir com o Windows).
- **Fora do PC**: `rede.py` + `correio.py` (outros Blips, só com a opção ligada),
  `atualizacao.py` (GitHub).
- **Textos**: falas em `falas_desktop.md`; textos da interface em `blip_desktop/textos/pt-BR.json`
  (`textos.t("chave")`). Idioma novo é um JSON com as mesmas chaves.
- **Janelas de opções**: `janela_opcoes.py` (montada da tabela `opcoes.OPCOES`) e, na primeira
  vez, `janela_projecao.py` (o painel de luz que sai da cabeça dele, ainda desligado: logo de
  `desenho_logo.py`, apresentação neutra e ajustes, com o feixe e o "Clique para ligar" em
  janelas que não pegam clique; quem manda é `primeira_vez.py`).
- **Erros**: `registro.py` (log em `%APPDATA%\BlipDesktop\logs`).

## Ferramentas e receitas


- **Testes:** `python -m pytest tests -q`
- **Menu admin:** `python ferramentas/admin.py` abre o Blip pelo código com um painel ao lado:
  disparar qualquer cena, cara ou fala, ganhar/vestir chapéus, ativar segredos, mexer na
  memória, fingir carta/caixa/aviãozinho chegando, fingir a atualização e fingir a data (Natal,
  Ano-Novo, amanhã). Usa uma config separada (`admin-config.json`); `--config-real` usa a de
  verdade e `--sem-rede` não aparece para os outros Blips. Não vai no instalador.
- **Simular 1 h de Blip:** `python ferramentas/simular.py [--horas 1] [--agitacao normal]
  [--semente 1] [--monitores 1]` roda o `Comportamento` sem janela, com um perfil de uso que
  alterna mouse, digitação e pausa, e conta cenas, falas, atos, passeios (`anda`), travessias
  (`cruza`), tempo de hélice e deslocamento, mais a contagem por grupo do `CATALOGO` a cada
  15 min (com a fase de cada bloco) e a dispersão entre os blocos. É como medir quanto ele se
  mexe sem ficar 1 h olhando.
  A trava de verdade é o `tests/test_orcamento_hora.py`.
- **Publicar uma versão** (os PCs instalados se atualizam sozinhos): uma vez, instale o Inno Setup
  (`winget install JRSoftware.InnoSetup`). Depois, no branch `main` e sem nada por commitar:
  `python ferramentas/publicar.py 1.1.0 "o que mudou"`. Ele grava a versão em
  `blip_desktop/__init__.py`, roda os testes, gera o executável e o `dist/BlipSetup-1.1.0.exe`
  (`ferramentas/blip.iss`), commita, cria a tag `v1.1.0`, envia e cria o release no GitHub com o
  SHA-256 do instalador nas notas (o Blip confere o arquivo baixado por ele). A atualização em
  si é `blip_desktop/atualizacao.py` (procura, baixa, agenda) e a cena `ATUALIZAR` em `cenas.py`.
- **Folhas de conferência:** `python ferramentas/folha.py caras SAIDA.png` (todas as caras),
  `... gif SAIDA.gif troca` (troca de humor), `... cena SAIDA.gif BOLA` (uma cena do diretor) e
  `... balao SAIDA.png [escuro|claro]` (o balão em todas as posições, entrada e saída) ou
  `... balao SAIDA.png [escuro|claro] ID [ID...]` (falas de verdade pelo id, ex.:
  `app_pdf-3 carta_lida-4`, no tamanho de 64 px: para conferir fala nova),
  `... fundos SAIDA.png [ESCALA] [LADO]` (caras e chapéus sobre 5 fundos, do branco ao azul),
  `... idle SAIDA.png` (8 s parado: quadros e gráficos de respiração, LED e antenas),
  `... comparar ANTES.png DEPOIS.png SAIDA.png` (um em cima do outro) e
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
  linha em `FABRICAS`, o nome em `textos/pt-BR.json` (`item.<nome>`), o desenho em `desenho_aderecos.py` (seguindo `docs/estilo-visual.md`, com `PEGA` se vai na mão) e as falas em `falas_desktop.md`. Chapéu novo: o id em `chapeus.CHAPEUS` e o nome em `chapeu.<id>`. A leitura do Windows é só leitura (janela ativa e programa, a cada 100 ms, em `tela_win`;
  volume, Caps Lock e área de transferência, a cada 1 s, em `sinais_win`). Uma categoria de programa
  nova é uma linha em `ocasioes.EXES` e outra em `APPS`, mais as falas em `falas_desktop.md`.
- **Ideias para depois:** `docs/superpowers/ideias.md`.
- **Rede e correio:** `rede.py` (anúncio UDP na porta 47231, cartas por TCP; threads, sem Qt)
  e `correio.py` (o que cabe numa carta). Para pôr um **objeto novo dentro da carta**, registre o
  tipo em `correio.OBJETOS` (como salvar, como conferir o que chega de fora, como recriar o
  adereço): a carta, o envio e a chegada já tratam qualquer tipo registrado; tipo desconhecido
  vindo de outra versão é ignorado. O balão de escrever e de escolher é `balao_form.py`.
- **Futuro:** `blip_desktop/ponte.py` é a interface vazia para falar com o Blip dispositivo
  (fora do app até existir o aparelho).
- **Opção nova:** uma linha em `opcoes.OPCOES`, o campo na `Config` (com a conferência em
  `carregar_config`), os textos em `textos/pt-BR.json` e o efeito em `Aplicador.aplicar`.
