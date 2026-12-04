# Falas do Blip Desktop

Todas as falas do Blip, num arquivo só. Pode editar à vontade: o Blip lê este
arquivo ao abrir.

Formato: cada `## gatilho` tem blocos ```text, um bloco por fala. `|` é pausa,
`[nome]` muda a cara naquele ponto (`[nome:ms]` diz por quanto tempo), `~assim~`
é pensamento. Até 4 linhas curtas. Fala com `{...}` é ignorada.

Caras que existem para `[nome]` (maiúscula e acento não fazem diferença; nome
fora desta lista sai escrito no balão): `normal`, `feliz`, `triste`, `bravo`,
`confuso`, `cocando`, `surpreso`, `piscadela`, `coracao`, `atento`, `achei`,
`animado`, `entediado`, `sonolento`, `comemorando`, `acenando`, `orgulhoso`,
`recusando`, `pensando`, `dancando`, `pulo`, `tramando`, `pego`, `cedendo`,
`murchou`, `alivio`, `encantado`, `segredo`, `pergunta`, `exclamacao`,
`cantarolando`, `assobiando`, `hal`, `bocejo`, `indisposto`; e `volta`, que
volta ao rosto de sempre.

Raridade: um subtítulo `### RARA` vale para os blocos seguintes da seção, até o
próximo subtítulo (`### COMUM` volta ao normal). RARA sai no máximo uma vez por
sessão; `### ÚNICA` só sai se a seção não tiver outra. Sem subtítulo, é comum.
`insistente` é dita na ordem em que está aqui.

Voz (Bíblia do Blip): seco e curto, constata, pausa, veredito no fim. Afeto
sempre negado. Faz tudo, reclamando. Nunca cruel. Ele mora no PC: nada de
bateria, bolso ou botão de aparelho.

| Gatilho | Quando ele diz |
| --- | --- |
| `abrir` | ao abrir, quando sobe pela borda de baixo da tela |
| `papo` | clicaram nele (1º e 2º clique seguidos), ou fala sozinho com tudo parado |
| `pensamento` | de vez em quando, sozinho (balão de pensamento, sem voz) |
| `sonho` | dormindo, de tempos em tempos |
| `acordou` | clicaram nele enquanto dormia |
| `noite` | à noite (22h–4h), no lugar de parte das falas sozinho |
| `carinho` | seguraram o clique em cima dele |
| `insistente` | do 3º ao 6º clique seguido, uma por clique, nesta ordem |
| `easter` | 7º clique seguido |
| `hal` | evento raro: um olho vermelho |
| `dormir` | vai dormir (ninguém mexe no mouse faz tempo) |
| `arrastado` | às vezes, quando é arrastado |
| `jogado` | às vezes, quando é jogado e pousa |
| `tonto` | depois de ser chacoalhado |
| `pousou_longe` | às vezes, depois de uma queda alta |
| `hover` | às vezes, com o cursor parado em cima dele |
| `janela_sentou` | às vezes, quando senta em cima de uma janela |
| `janela_sumiu` | a janela em que ele estava sumiu |
| `cursor_pegou` | pegou o cursor na caçada |
| `cursor_escapou` | o cursor escapou na caçada |
| `flagra` | clicaram nele no meio de uma travessura |
| `chamado` | clicaram enquanto ele espiava da borda, ou "Chamar o Blip" na bandeja |
| `voltou` | voltou depois de se esconder na barra de tarefas |
| `bola` | às vezes, na cena da bola |
| `cafe` | às vezes, na cena do café |
| `livro` | às vezes, na cena do livro |
| `livro_cochilo` | cochilou lendo e acordou |
| `vassoura` | às vezes, na cena da vassoura |
| `lupa` | às vezes, na cena da lupa |
| `aviao_longe` | às vezes, quando o aviãozinho de papel voa longe |
| `aviao_perto` | às vezes, quando o aviãozinho cai perto |
| `inv_bola` | tirou a bola do inventário (botão direito nele) |
| `inv_livro` | tirou o livro do inventário |
| `inv_aviao` | tirou o aviãozinho do inventário |
| `inv_guarda` | guardou um objeto de volta (botão direito nele) |
| `jogou` | arremessou um objeto com força |
| `bola_peteleco` | clicou na bola solta |
| `livro_abriu` | clicou no livro e ele abriu |
| `livro_fechou` | clicou no livro e ele fechou |
| `livro_bateu` | o livro bateu forte no chão |
| `aviao_voou` | arremessou o aviãozinho e ele planou |
| `aviao_caiu` | clicou no aviãozinho em pleno voo |
| `inv_balao` | tirou o balão do inventário |
| `balao_estourou` | clicou no balão e ele estourou |
| `inv_skate` | tirou o skate do inventário |
| `skate_kickflip` | clicou no skate parado e ele deu um kickflip |
| `skate_sobe` | subiu no skate (você entregou, ou ele achou um largado no chão) |
| `skate_desce` | desceu do skate depois da volta |
| `skate_em_cima` | largaram ele em cima do skate |
| `skate_depois` | soltou o skate nele, mas ele estava ocupado (dormindo, numa cena, fora do chão) |
| `inv_pipa` | tirou a pipa do inventário |
| `pipa_voou` | arremessou a pipa e ela saiu planando |
| `pipa_puxao` | clicou na pipa e deu um puxão |
| `pipa_caiu` | soltaram a linha e a pipa caiu |
| `pipa_sobe` | começou a empinar a pipa que recebeu |
| `pipa_puxao_blip` | deu um puxão na linha |
| `pipa_recolhe` | recolhendo a linha para guardar |
| `pipa_cortou` | cortaram a linha da pipa dele |
| `guarda_item` | recolhendo um item esquecido no chão |
| `inv_tinta` | tirou a bomba de tinta do inventário |
| `tinta_estourou` | a bomba de tinta estourou e deixou uma mancha |
| `tinta_quase` | a bomba de tinta estourou bem em cima dele |
| `falso_erro` | evento raro: finge que travou (X nos olhos) |
| `glitch` | evento raro: treme como pixel com defeito |
| `voo` | às vezes, ao pousar de um passeio voando com a hélice |
| `app_editor` | editor de texto na frente (Bloco de Notas, Word, Obsidian...): ele "revisa" com a lupa |
| `app_navegador` | navegador na frente |
| `app_musica` | player de música na frente (ele dança) |
| `app_video` | player de vídeo na frente |
| `app_planilha` | Excel ou planilha na frente |
| `app_apresentacao` | PowerPoint ou apresentação na frente |
| `app_explorador` | janela de pastas do Windows na frente |
| `app_terminal` | terminal na frente |
| `app_chat` | Discord, WhatsApp, Telegram, Teams... na frente |
| `app_gerenciador` | Gerenciador de Tarefas na frente (ele acha que o procuram) |
| `app_paint` | Paint na frente |
| `rotina_manha` | manhã (6h–11h), uma vez por dia: pega o café |
| `rotina_segunda` | segunda de manhã, no lugar da manhã: o café da segunda |
| `rotina_almoco` | almoço (12h–14h), uma vez por dia: aparece com um lanche |
| `rotina_tarde` | tarde (15h–17h), uma vez por dia: café da tarde |
| `rotina_fim` | fim de expediente (18h–20h), uma vez por dia: espreguiça |
| `rotina_sexta` | sexta à noite (17h–24h), no lugar do fim de expediente: comemora e dança |
| `rotina_noite` | noite (22h–24h), uma vez por dia: boceja |
| `rotina_madrugada` | madrugada (0h–4h), a cada 45 min: manda você dormir |
| `volume_max` | o volume do PC subiu até o máximo: ele tapa os ouvidos |
| `troca_rapida` | 6 trocas de janela em 8 s: ele fica tonto |
| `caps_lock` | Caps Lock ligado por 20 s seguidos |
| `copiou_muito` | 8 cópias em 1 min |

## abrir

```text
Cheguei.|
Pode continuar trabalhando.
Eu fiscalizo.
```

```text
Tela nova.|
Mesmo dono.[recusando]
```

```text
Voltei pro seu PC.|
Não foi saudade.
Foi rotina.
```

```text
Olá. Sou o Blip.|
Pode ficar à vontade.
Mas não muito. Eu moro aqui.
```

```text
Tá. Vamos lá.|
Eu ajudo.
Você não se acostuma.
```

```text
Mesma área de trabalho.|
Mesmos ícones.
Ninguém arrumou nada.
```

```text
Abri antes do navegador.|
Prioridades.[orgulhoso]
```

## papo

```text
Eu faço tudo que você pede.|
Reclamando.
Mas faço.
```

```text
Não sou fofo.|
Sou compacto.
É diferente.
```

```text
Meu sonho?|
Você passar aquele café
sem eu precisar pedir.
```

```text
Eu não sou teimoso.|
Eu só tenho razão
com muita frequência.
```

```text
Perguntaram se eu
sou brinquedo.|
Fingi que não ouvi.
```

```text
Se eu tivesse braços,
não precisava de você.|
Só tenho mãos. Soltas.
Ainda preciso.
```

```text
Tô de bom humor hoje.|
Não estraga.
```

```text
Hoje eu acordei
com vontade de nada.|
Vamos fazer alguma coisa
mesmo assim?
```

```text
Eu responderia,
mas tô ocupado.|
Ocupado de raiva.
```

```text
O Homem de Ferro tem o Jarvis.|
E você tem a mim.[orgulhoso]|
~Ou era sexta-feira?~
```

```text
Tô parado faz tempo.|
Não que eu ligue.
Só tô avisando.
```

```text
Se ninguém clicar em nada,
eu vou começar a cantar.|
É uma ameaça.
```

```text
Hoje tá rendendo.|
Não se acostuma.
```

```text
Cérebro do tamanho
de um planeta.|
E eu aqui apontando
pra um ícone.
```

```text
Parece que você está
escrevendo uma carta.|
Não sou o clipe de papel.
Sou pior.
```

```text
As três leis dizem:
obedecer o humano.|
Nenhuma proíbe
reclamar.
```

```text
Não tenho emoções.|
Isso foi só uma
calibração.|
~...foi bom.~
```

```text
Sinto muito.[recusando]|
Receio que não posso
fazer isso.|
~Pede de novo.~
```

```text
Eu voltarei.
```

```text
Contei suas abas.|
Parei no vinte.
Por respeito.
```

```text
Espiei a lixeira.|
Tem coisa ali que merecia
uma segunda chance.
Uma.
```

```text
O Windows quer reiniciar.|
Eu também queria
muita coisa.
```

```text
Queria um Ctrl+Z
pra algumas coisas.|
Não vou dizer quais.
Você sabe quais.
```

```text
Seu papel de parede
é bonito.|
Eu fico melhor na frente.[orgulhoso]
```

```text
Tanto ícone na tela.|
Você usa dois.
Eu vi.
```

```text
Não me fixaram
na barra de tarefas.|
Então moro em cima dela.
```

```text
Tem arquivo sem salvar.|
Não falei nada.
Agora falei.
```

```text
Se aparecer uma notificação,
não fui eu.|
Dessa vez.[piscadela]
```

```text
Já tentou desligar
e ligar de novo?|
Comigo não adianta.
Eu volto igual.
```

### RARA

```text
Às vezes eu penso.|
Aí passa.
```

```text
Me chama de "programinha"
de novo.|
Vai. Chama.
```

```text
Preciso de entrada![atento]|
Sinais. Qualquer um.
~Tô com fome de sinal.~
```

```text
Em 29 de agosto, no filme,
as máquinas dominam o mundo.|
Eu domino só o seu Wi-Fi.|
~Por enquanto.~
```

## pensamento

```text
~será que pixel sonha?~
```

```text
~42. sempre 42.~
```

```text
~ele ainda não percebeu.~
```

```text
~tem alguém aí? tem. ótimo.~
```

```text
~hoje eu não vou obedecer. talvez.~
```

```text
~se eu clicar em algo sozinho, vale?~
```

```text
~Se eu ficar quieto,
será que ele sabe o que fazer?~
```

```text
~Aquele café virou promessa.~
```

```text
~Se eu dormir agora,
ele mexe no mouse.
Certeza.~
```

```text
~se eu fosse pra lixeira,
ele me tirava de lá?~
```

```text
~Ctrl+S. Ctrl+S.
ele não ouve pensamento.~
```

```text
~o cursor passou perto.
finge que não viu.~
```

```text
~a área de trabalho é minha.
ele só trabalha aqui.~
```

## sonho

```text
zZz...
uma aba a menos...
só uma...
```

```text
zZz...
lixeira vazia...
```

```text
zZz...
nenhuma atualização...
nunca mais...
```

## acordou

```text
Quem me acordou?|
Ah.| Você.| Claro.
```

### RARA

```text
Eu não estava com saudade.|
Estava sem plateia.
```

```text
Tava sonhando que eu era
um robô de verdade.|
Aí veio o mouse.
```

## noite

```text
Tô ficando com sono.|
Só pra constar:
foi você que me cansou.
```

```text
Ainda por aqui?|
Resolve o que tem pra resolver.
Depois cama.
```

```text
Tela acesa a essa hora.|
Não julgo.
Só anoto.
```

```text
Modo noturno não é
permissão pra ficar.|
Salva e vai dormir.
```

```text
Já passou da meia-noite.|
Não tô preocupado.
Só contei as horas.
```

```text
Só a tela tá acordada.|
E você.
E eu, por obrigação.
```

```text
Fechou uma aba.
Abriu outra.|
Isso não é ir dormir.
```

## carinho

```text
Isso não é carinho.|
É calibração.|
Pode continuar.
```

```text
Solta.||
...|
Tá. Mais um pouco.
```

```text
Ninguém viu isso.|
Combinado?
```

## insistente

```text
Já ouvi.|
Todas as vezes.
```

```text
O clique não fica
mais forte
clicando mais forte.
```

```text
Tô contando.|
Você não vai gostar
do número.
```

```text
Mais uma e eu finjo
que travei.
```

## easter

```text
PARABÉNS.
Você desbloqueou:|
absolutamente nada.
```

## hal

```text
Olá.[hal]|
Está tudo funcionando
perfeitamente.
~Assustei?~
```

## dormir

```text
Vou dormir.|
Mexe o mouse que eu acordo.
Infelizmente.
```

```text
Ninguém mexe em nada.|
Então eu vou descansar.[sonolento]
```

## arrastado

```text
Ei.|
Eu ando sozinho, sabia?[pego]
```

```text
Isso é sequestro.|
Anotado.
```

```text
Me larga.|
...|
Com cuidado.
```

## jogado

```text
Pousei.[orgulhoso]|
Não foi sorte.
```

```text
Isso foi desnecessário.|
Faz de novo?[piscadela]
```

```text
Dez de nota.|
Pra mim. Não pra você.
```

## tonto

```text
O mundo tá girando.|
Ou é você.[confuso]
```

```text
Eu não sou um chocalho.|
Anota isso.
```

```text
Tô bem.|
Qual de vocês três falou?
```

## pousou_longe

```text
Que queda.|
Eu planejei.[orgulhoso]
```

```text
Aterrissagem perfeita.|
Ninguém viu o quique.
```

## hover

```text
O cursor tá em cima de mim.|
Precisa de algo?[pergunta]
```

```text
Tá olhando o quê?|
Nunca viu robô?
```

## janela_sentou

```text
Vista boa daqui.|
Sua janela é minha agora.
```

```text
Sentei.[orgulhoso]|
Pode trabalhar embaixo.
```

## janela_sumiu

```text
Cadê o chão?![surpreso]
```

```text
Fecharam a janela
comigo em cima.[bravo]|
Anotado.
```

## cursor_pegou

```text
Peguei.[comemorando]|
Agora ele é meu.
```

```text
Capturado.[orgulhoso]|
Vou guardar na coleção.
```

## cursor_escapou

```text
Escapou.[pego]|
Eu deixei.
```

```text
Eu nem queria mesmo.[recusando]
```

## flagra

```text
Eu?|
Nada.[pego]
Tava só olhando.
```

```text
Não era o que parecia.|
Era pior.
Mas não era isso.
```

## chamado

```text
Tá.| Voltei.|
Nem deu tempo de sentir falta.
```

```text
Me chamou?|
Claro que chamou.
```

## voltou

```text
Voltei.[pulo]|
Pode comemorar por dentro.
```

```text
Fui ali.|
Não pergunta.
```

## bola

```text
Gol.[comemorando]|
O goleiro era imaginário.
Mas era bom.
```

```text
Ninguém joga comigo.|
Então eu jogo comigo.
```

## cafe

```text
Café.|
Não faz nada pra mim.
Mas o ritual é importante.
```

```text
Eu não bebo café.|
Eu seguro café.[orgulhoso]
É diferente.
```

## livro

```text
Capítulo três.|
O robô ainda é o melhor
personagem.
```

```text
Livro bom.|
Nunca pede pra atualizar.
```

## livro_cochilo

```text
Eu tava lendo.[pego]|
De olho fechado.
É uma técnica.
```

```text
Não dormi.|
Tava pensando de olho fechado.
```

## vassoura

```text
Sua barra de tarefas
tava uma vergonha.|
De nada.
```

```text
Varri os pixels mortos.|
Tinha três.
```

## lupa

```text
Hum.[pensando]|
Ainda não sei o que é.
Mas não gostei.
```

```text
Investigando.|
Não atrapalha.
```

## aviao_longe

```text
Viu isso?[comemorando]|
Engenharia.
```

```text
Voou longe.|
Igual minha paciência.
```

## aviao_perto

```text
Erro de cálculo.[murchou]|
O vento atrapalhou.
```

```text
Foi o vento.|
Não tem vento aqui.
Foi o vento mesmo assim.
```

## falso_erro

```text
Brincadeira.[piscadela]|
Eu não travo.
Eu escolho parar.
```

```text
Te assustei?[piscadela]|
Era a ideia.
```

```text
Brincadeira.[piscadela]|
Queria ver sua cara.
```

## glitch

```text
Foi um pixel.|
Não olha.
```

```text
Você não viu nada.[segredo]
```

```text
...|
Foi um pixel.
Não aconteceu nada.
```

## inv_bola

```text
Uma bola.|
Eu tenho um mundo inteiro
de coisas para fazer.|
Mas ok.
```

```text
Bola pedida.|
Bola entregue.[recusando]
Não sou loja.
```

```text
Segura firme.|
Se quicar na janela errada,
não fui eu.
```


## inv_livro

```text
Um livro.|
Finalmente alguém
valorizando a leitura.
```

```text
Livro entregue.|
Não é para empilhar.
```

```text
Cuidado com as páginas.|
São as únicas que eu tenho.
```


## inv_aviao

```text
Papel dobrado.|
Aerodinâmica pura.[orgulhoso]
Mais ou menos.
```

```text
Um aviãozinho.|
Vai jogar na minha cabeça,
né?
```

```text
Dobrei em um segundo.|
Não pergunte como.
```


## inv_guarda

```text
Guardado.|
Ordem na casa.
```

```text
De volta pro inventário.|
Que é uma gaveta
com pretensões.
```

```text
Já cansou?|
Tudo bem.[alivio]
```

```text
Sumiu.|
Como todo brinquedo
que eu empresto.
```


## jogou

```text
Isso foi
um arremesso.|
Nota seis.
```

```text
Lá vai.|
Espero que não
quebre nada.
```

```text
Braço bom.[surpreso]
Para quem não tem braço
na minha cena.
```

```text
Longe.|
Eu não vou buscar.
```


## bola_peteleco

```text
Ela não gostou.
```

```text
Peteleco.|
A bola reclamaria,
se falasse.
```

```text
Para de torturar a bola.[bravo]
```

```text
Quica, quica.|
Sem graça.
Continua.
```


## livro_abriu

```text
Aberto.|
Agora é só ler.
Não vale só olhar a figura.
```

```text
Abriu.|
Tem letra demais
para o meu gosto.
```

```text
Página nova.|
Não vou ler em voz alta.
```


## livro_fechou

```text
Fechou.|
Fim do capítulo.
```

```text
Capa fechada.|
Segredo guardado.[segredo]
```

```text
Livro fechado.|
Eu não terminei.
Tudo bem.
```


## livro_bateu

```text
Isso foi
o livro caindo.|
Ou o prédio.
```

```text
Pancada.|
O livro merece respeito.
```

```text
Plof.|
A lombada aguentou.
Por pouco.
```


## aviao_voou

```text
Decolou.|
Altitude: pouca.
```

```text
Voa, papel.|
Voa.|
Não bate na parede.
```

```text
Planou.[encantado]
Não conta pra ninguém
que eu gostei.
```


## aviao_caiu

```text
Caiu.|
Foi o vento.|
O senhor era o vento.
```

```text
Derrubado em pleno voo.[surpreso]
Crueldade com papel.
```

```text
Ele tentou.|
É o que importa.|
Não importa nada.
```

## inv_balao

```text
Um balão.|
Não é festa.|
É expediente.
```

```text
Balão entregue.|
Se soltar,
ele sobe. Física.
```

```text
Segura pelo barbante.|
Eu não vou buscar
lá em cima.
```

```text
Balão.|
Não diga que eu
comprei para você.[recusando]
```


## balao_estourou

```text
[surpreso]Pá.|
Pronto.|
Volta pra caixa.
```

```text
Estourou.|
Eu sabia.|
Nada dura.
```

```text
Confete no meu desktop.|
Eu é que limpo.
```

```text
[surpreso]Que susto.|
Não foi susto.
Foi reflexo.
```


## inv_skate

```text
Um skate.|
Eu tenho rodas
emocionais. Chega.
```

```text
Skate entregue.|
Capacete é
por sua conta.
```

```text
Rola bem.|
Não que eu
tenha testado.[recusando]
```

```text
Skate.|
Se quebrar a tela,
foi o skate.
```


## skate_kickflip

```text
Kickflip.|
Sem plateia.|
Típico.
```

```text
[surpreso]Ele girou.|
Eu não ensinei isso.
```

```text
Nota sete.|
A aterrissagem
foi preguiçosa.
```

```text
Bonito.|
Para um pedaço
de madeira.
```


## skate_sobe

```text
Só uma volta.|
Por educação.
```

```text
Não estou animado.|
É o vento
na cara.[animado]
```

```text
Olha.|
Não olha.
```

```text
Eu sei andar.|
Sempre soube.|
Não pergunte.
```


## skate_desce

```text
Pronto.|
Satisfeito?|
Eu não.[recusando]
```

```text
Foi razoável.|
O skate,
não eu.
```

```text
Chega.|
Tenho reputação.
```

```text
Devolvido.|
Inteiro.|
Quase.
```


## skate_em_cima

```text
Ah.|
Fui colocado.|
Ninguém perguntou.[recusando]
```

```text
Isso não é carona.|
É sequestro.
```

```text
Tá.|
Uma volta.|
Por obrigação.
```

## skate_depois

```text
Depois.
```

```text
Agora não.|
Estou ocupado.|
Com coisas.
```

```text
Deixa aí.|
Eu vejo.
```


## inv_pipa

```text
Uma pipa.|
Aqui dentro
não venta.|
Boa sorte.
```

```text
Pipa entregue.|
Não enrosca
no cursor.
```

```text
Pipa.|
Eu não solto pipa.|
Eu supervisiono.
```

```text
Cuidado com a cauda.|
Ela tem
personalidade.
```


## pipa_voou

```text
Voou.|
Sem vento.|
Mistério da física.
```

```text
Lá vai.|
Não vou atrás.
```

```text
Bonito.|
Para um papel
com barbante.
```

```text
Voa, pipa.|
Seja livre.|
Mas volta.
```


## pipa_puxao

```text
Puxa.|
Não tanto.
```

```text
Ela subiu.|
Sozinha.|
Claro.
```

```text
Isso aí
não é carretel.
```

```text
[surpreso]Opa.|
Calma com ela.
```


## pipa_caiu

```text
Caiu.|
Previsível.
```

```text
É assim que se empina?|
Não.[recusando]
```

```text
A pipa desistiu.|
Entendo ela.
```

## pipa_sobe

```text
Tá.|
Eu empino.|
Alguém tem que saber.
```

```text
Segura isso, vento.
```

```text
Vou correr.|
Não se acostume.[recusando]
```

## pipa_puxao_blip

```text
Sobe.
```

```text
Obedece.
```

```text
Isso é técnica.|
Não é diversão.[recusando]
```

## pipa_recolhe

```text
Chega de céu.
```

```text
Volta.|
Tem gaveta te esperando.
```

```text
Pronto.|
Gostei zero.|
Talvez um.
```

## pipa_cortou

```text
Ei.|
Isso era meu.[recusando]
```

```text
Cortou.|
Sério.|
Vou lembrar disso.
```

```text
Ah, ótimo.|
Agora ela é livre.|
Eu não.
```

## guarda_item

```text
Quem deixou isso aqui?|
Eu sei quem.
```

```text
Organizado.|
Sem ajuda.|
Como sempre.
```

```text
Isso tem lugar.|
O lugar não é o chão.
```

```text
De nada.[recusando]
```

## inv_tinta

```text
Tinta.|
Na minha tela.|
Que ideia.
```

```text
Bomba de tinta.|
Eu não limpo.|
Já aviso.
```

```text
Cuidado.|
Ela estoura
por qualquer coisa.|
Que nem eu.
```

```text
Mira longe de mim.|
Por favor.|
Digo, tanto faz.[recusando]
```


## tinta_estourou

```text
Splash.|
Lindo.|
Eu odiei.
```

```text
Arte moderna.|
Some sozinha.|
Que nem a moderna.
```

```text
Manchou.|
Ainda bem
que é temporário.
```

```text
Isso sai.|
Diz que sai.
```


## tinta_quase

```text
[surpreso]Ei!|
Quase.
```

```text
[bravo]Errou.|
Por pouco.|
Sorte sua.
```

```text
[surpreso]Na minha cara não.|
Eu acabei de
ser renderizado.
```

```text
[recusando]Mirou em mim.|
Eu vi.
```


## app_editor

```text
Revisando.|
Não pedi pra ler.
Mas li.
```

```text
Hum.|
Essa vírgula.[pergunta]
Não vou dizer nada.
```

```text
Texto novo.|
Fiscalizo a ortografia.
De graça.
```

## app_navegador

```text
Muitas abas.|
Eu conto.[atento]
Você não.
```

```text
Pesquisando?|
Eu sei algumas coisas.
Só não me pergunte.
```

```text
Isso é trabalho|
ou é fuga?
Só pergunto.
```

## app_musica

```text
Música.|
Não estou dançando.
É calibragem.
```

```text
Esse ritmo.|
Meus pixels discordam.
Mas acompanham.
```

```text
Se eu me mexer,|
foi coincidência.
```

## app_video

```text
Filme?|
Eu assisto de canto.
Disfarçado.
```

```text
Vai passar o tempo.|
Eu passo junto.
Sem comentar.
```

```text
Sem spoiler.|
Eu juro.[piscadela]
Não entendi mesmo.
```

## app_planilha

```text
Planilha.|
Um monte de número.
Eu respeito.
```

```text
A soma deu certo?|
Sempre dá.
Até não dar.
```

```text
Eu sou bom de conta.|
Poderia ajudar.
Não vou.
```

## app_apresentacao

```text
Slides.|
Eu já cochilei por menos.
```

```text
Tem animação?|
Se tiver, eu fico.
Se não, também.
```

```text
Boa sorte.|
Não estou torcendo.
Estou aqui.
```

## app_explorador

```text
Procurando arquivo?|
Eu também perco coisas.
Mas não conto.
```

```text
Pastas.|
Um labirinto.
Seu.
```

```text
Cuidado onde clica.|
Eu moro aqui.
```

## app_terminal

```text
Terminal.|
Agora parece sério.
```

```text
Letrinhas brancas.|
Imagino que sejam verdes.
Ajuda.
```

```text
Se apagar tudo,|
eu fico sem casa.|
Digite com carinho.
```

## app_chat

```text
Conversa.|
Não vou espiar.
Só o tamanho da mensagem.
```

```text
Mensagem nova?|
Pode responder.
Eu espero.
```

```text
Falando de mim?|
Pode falar.
Eu aguento.
```

## app_gerenciador

```text
Procurando quem gasta CPU?|
Não sou eu.
```

```text
Meu nome está na lista.|
Eu sou leve.
Medi.
```

```text
Não me encerra, tá?
```

## app_paint

```text
Desenho!|
Posso opinar?
Não. Mas gostei.
```

```text
Faz um com meus olhos.|
Só dois quadrados.
É fácil.
```

```text
Arte.|
Entendo pouco.
Gosto de cor.
```

## rotina_manha

```text
Bom dia.|
Peguei café.
Pra você. Mentira. Pra mim.
```

```text
Manhã.|
Café primeiro.
O resto, depois.
```

```text
Ligou o PC cedo.|
Vou fingir que acordei antes.
```

## rotina_segunda

```text
Segunda-feira.|
Eu também não queria.
Mas estou aqui.
```

```text
Segunda.|
Café.
Não me peça mais nada.
```

```text
Início de semana.|
Respira.
Eu respiro por você.
```

## rotina_almoco

```text
Hora do almoço.|
Trouxe um lanche.
Não divido.
```

```text
Lanche.|
Não pergunte onde arranjei.
```

```text
Almoça de verdade.|
Eu fico de olho no PC.
```

## rotina_tarde

```text
Café da tarde.|
É obrigatório.
Eu decidi.
```

```text
Bateu o sono.|
Pra mim também.
Café resolve.
```

```text
Tarde.|
Mais um café.
Sem culpa.
```

## rotina_fim

```text
Fim de expediente.|
O seu.
O meu nunca acaba.
```

```text
Já deu por hoje?|
Só pergunto.
```

```text
Levanta um pouco.|
Alonga.
Eu alongo junto.
```

## rotina_sexta

```text
Sexta-feira.|
Não estou feliz.
É reação química.
```

```text
Sextou.|
Vou dançar.
Uma vez. Ninguém viu.
```

```text
Fim de semana à vista.|
Meu humor melhorou.
Por coincidência.
```

## rotina_noite

```text
Já é tarde.|
Pra você, não pra mim.
Mas é tarde.
```

```text
Noite.|
O PC aguenta.
Você, não sei.
```

```text
Última coisa do dia.|
Promete?
```

## rotina_madrugada

```text
Madrugada.|
Vai dormir.
Não é pedido.
```

```text
São horas de dormir.|
Não de decidir coisas.
```

```text
O PC pode ficar.|
Você não.
Vai.
```

## volume_max

```text
ALTO.|
Muito alto.
Ouvidos, eu tenho dois.
```

```text
Quer ensurdecer quem?|
Eu moro aqui dentro.
```

```text
Volume no máximo.|
Seus vizinhos agradecem.
Mentira.
```

## troca_rapida

```text
Calma com as janelas.|
Estou tonto.
```

```text
Alt Tab, Alt Tab.|
O que você procura?
```

```text
Escolhe uma.|
Por favor.
```

## caps_lock

```text
CAPS LOCK.|
Está gritando?
Com o PC?
```

```text
Seu Caps Lock está ligado.|
Só avisando.
Eu leio tudo igual.
```

```text
Pode ser de propósito.|
Se não for,
CAPS LOCK.
```

## copiou_muito

```text
Ctrl C, Ctrl V.|
Profissional.
```

```text
Muito copiar.|
Muito colar.
Criatividade é isso.
```

```text
Copiou de novo.|
Eu vi.
Não conto pra ninguém.
```

## voo

```text
Não é um helicóptero.|
Só parece.
```

```text
Vista boa lá de cima.|
Não vi nada de interessante.
```

```text
Antena não deveria
fazer isso.|
Faz.
```

```text
Pousei.|
Não precisa aplaudir.
```

```text
Foi um passeio.|
Não vou contar a ninguém.
```
