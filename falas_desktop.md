# Falas do Blip Desktop

Todas as falas do Blip, num arquivo só. Pode editar à vontade: o Blip lê este
arquivo ao abrir.

Formato: cada `## gatilho` tem blocos ```text, um bloco por fala. `|` é pausa,
`[nome]` muda a cara naquele ponto (`[nome:ms]` diz por quanto tempo), `~assim~`
é pensamento. `{2-6}` vira um número sorteado de 2 a 6 cada vez que a fala sai
("Muito bom.| Nota {2-6}."). Até 4 linhas curtas. Fala com outro `{...}` é ignorada.

Caras que existem para `[nome]` (maiúscula e acento não fazem diferença; nome
fora desta lista sai escrito no balão): `normal`, `feliz`, `triste`, `bravo`,
`confuso`, `cocando`, `surpreso`, `piscadela`, `coracao`, `atento`, `achei`,
`animado`, `entediado`, `sonolento`, `comemorando`, `acenando`, `orgulhoso`,
`recusando`, `pensando`, `dancando`, `pulo`, `tramando`, `pego`, `cedendo`,
`murchou`, `alivio`, `encantado`, `segredo`, `pergunta`, `exclamacao`,
`cantarolando`, `assobiando`, `hal`, `bocejo`, `indisposto`, `carregando`; e `volta`, que
volta ao rosto de sempre.

Raridade: um subtítulo `### RARA` vale para os blocos seguintes da seção, até o
próximo subtítulo (`### COMUM` volta ao normal). RARA sai no máximo uma vez por
sessão; `### ÚNICA` só sai se a seção não tiver outra. Sem subtítulo, é comum.
`insistente` é dita na ordem em que está aqui.

Voz (Bíblia do Blip): egoísta, curioso e inconveniente. Faz o que gosta, quando
gosta; você atrapalha a agenda dele. Comenta o que vê no seu PC (abas, horário,
apps, o que você digita) e pergunta o que não devia. Provoca: chama você de
"humano", faz drama de indignação ("Robôs têm sentimentos, sabia?") e promete
vinganças pequenas que nunca cumpre. Não é convencido: só não liga para a sua
opinião. Zoa o que você faz, nunca quem você é. Seco e curto, pausa, veredito no
fim. Ele mora no PC: nada de bateria, bolso ou botão de aparelho.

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
| `pista_pede` | pedindo uma pista de skate pelo celular |
| `pista_chegou` | a caixa da pista caiu do céu |
| `pista_manobra` | às vezes, depois de uma manobra na pista |
| `pista_fim` | às vezes, ao descer do skate depois da pista |
| `inv_pipa` | tirou a pipa do inventário |
| `pipa_voou` | arremessou a pipa e ela saiu planando |
| `pipa_puxao` | clicou na pipa e deu um puxão |
| `pipa_caiu` | soltaram a linha e a pipa caiu |
| `pipa_sobe` | começou a empinar a pipa que recebeu |
| `pipa_puxao_blip` | deu um puxão na linha |
| `pipa_recolhe` | recolhendo a linha para guardar |
| `pipa_cortou` | cortaram a linha da pipa dele |
| `guarda_item` | recolhendo um item esquecido no chão |
| `chapeu_caiu` | às vezes, quando é jogado para cima e o chapéu cai |
| `chapeu_de_volta` | às vezes, quando pega o chapéu do chão e veste de novo |
| `chapeu_novo_gorro_natal` | ganhou o gorro: caiu do céu na cabeça dele (nunca diz como ganhou) |
| `chapeu_novo_cone_ano_novo` | ganhou o cone de festa: caiu do céu na cabeça dele |
| `chapeu_novo_bone_cutuque` | ganhou o boné: caiu do céu na cabeça dele |
| `chapeu_novo_touca` | ganhou a touca: caiu do céu na cabeça dele |
| `chapeu_novo_coroa` | ganhou a coroa: caiu um pouco longe e ele foi buscar |
| `chapeu_data_gorro_natal` | Natal: na primeira vez livre do dia, aparece de gorro |
| `chapeu_data_cone_ano_novo` | Ano Novo: na primeira vez livre do dia, aparece de cone |
| `chapeu_troca` | trocou de chapéu sozinho, ou o dia virou e ele voltou ao chapéu de sempre |
| `memoria_arremessos` | marco de vezes que foi jogado (`{quantos}` = quantas) |
| `memoria_dias` | marco de dias diferentes com você (`{quantos}` = quantos) |
| `memoria_cutucadas` | marco de cutucadas, somando todos os dias (`{quantos}` = quantas) |
| `memoria_carinhos` | marco de carinhos (`{quantos}` = quantos) |
| `rede_chapeu_igual` | vê no vizinho da rede o mesmo chapéu que o dele |
| `rede_chapeu_novo` | vê no vizinho da rede um chapéu que não tem |
| `pista_<chapeu>` | às vezes, uma pista torta e sem explicar nada, sobre um chapéu que ainda não tem |
| `inv_tinta` | tirou a bomba de tinta do inventário |
| `tinta_estourou` | a bomba de tinta estourou e deixou uma mancha |
| `tinta_quase` | a bomba de tinta estourou bem em cima dele |
| `falso_erro` | evento raro: finge que travou (X nos olhos) |
| `glitch` | evento raro: treme como pixel com defeito |
| `voo` | às vezes, ao pousar de um passeio voando com a hélice |
| `freio` | jogado com força e alto, 1 em 3 vezes: liga a hélice no ar e desce devagar |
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
| `atualizacao_achou` | achou uma versão nova dele (os olhos viram rodinha) |
| `atualizando` | de tempos em tempos, enquanto baixa a versão nova |
| `atualizacao_saindo` | baixou; antes de ligar a hélice para sair |
| `atualizacao_subindo` | subindo de hélice para fora da tela (até duas) |
| `atualizou` | voltou na caixa com a versão nova |
| `atualizacao_falhou` | a atualização deu errado (no download, ou voltou na versão velha) |
| `atualizacao_nada` | "Procurar atualização" na bandeja e não tem nada novo |
| `spotify` | o Spotify está tocando há uns segundos (balão de pensamento) |
| `inv_papel` | tirou o papel do inventário |
| `inv_carta` | tirou a carta do inventário |
| `carta_abriu` | clicou na carta e ela abriu |
| `carta_fechou` | clicou na carta e ela fechou |
| `carta_pos` | soltou ou jogou um papel dentro da carta aberta |
| `carta_enviada` | a carta chegou no PC do outro Blip (`{nome}` = para quem) |
| `carta_falhou` | a carta não chegou (`{nome}` = para quem) |
| `carta_chegou` | caiu do alto uma carta de outro Blip (`{nome}` = quem mandou) |
| `carta_lida` | abriu a carta que chegou e o que tinha dentro saiu (`{nome}` = quem mandou) |
| `rede_chegou` | apareceu outro Blip na rede (`{nome}`) |
| `rede_chegaram` | apareceram vários Blips na rede (`{quantos}`, `{nomes}`) |
| `rede_papo_um` | fala sozinho, com um outro Blip na rede (`{nome}`) |
| `rede_papo` | fala sozinho, com vários Blips na rede (`{quantos}`, `{nomes}`) |
| `inv_caixa` | tirou a caixa do inventário |
| `caixa_abriu` | clicou na caixa e ela abriu |
| `caixa_fechou` | clicou na caixa e ela fechou |
| `caixa_pos` | soltou ou jogou um objeto dentro da caixa aberta |
| `caixa_enviada` | a caixa chegou no PC do outro Blip (`{nome}` = para quem) |
| `caixa_falhou` | a caixa não chegou (`{nome}` = para quem) |
| `caixa_chegou` | caiu do alto uma caixa de outro Blip (`{nome}` = quem mandou) |
| `caixa_lida` | abriu a caixa que chegou e o que tinha dentro saiu (`{nome}` = quem mandou) |
| `aviao_enviado` | o aviãozinho de papel chegou no PC do outro Blip (`{nome}` = para quem) |
| `aviao_falhou` | o aviãozinho não chegou (`{nome}` = para quem) |
| `aviao_chegou` | entrou voando pela borda um aviãozinho de outro Blip (`{nome}` = quem mandou) |
| `rede_dormindo` | outro Blip da rede foi dormir (`{nome}` = o dono dele) |
| `rede_dancando` | outro Blip da rede está dançando (ele dança junto depois) |
| `rede_skate` | outro Blip da rede está andando de skate |
| `rede_voando` | outro Blip da rede saiu voando |
| `rede_lendo` | outro Blip da rede está lendo |
| `rede_pipa` | outro Blip da rede está empinando pipa |
| `rede_cafe` | outro Blip da rede está tomando café |
| `pergunta_nome` | pergunta o seu nome (abre o balão de escrever logo depois) |
| `nome_ok` | você disse o nome (`{nome}`) |

Nas falas de rede e correio, `{nome}` vira o nome de quem mandou ou chegou (o nome que a
pessoa escolheu, ou o nome do computador), `{nomes}` os nomes dos Blips na rede, `{quantos}`
quantos são e `{eu}` o seu nome. O Blip nunca fala nada além disso sobre os outros PCs.

## abrir

```text
Cheguei.|
Não por você.
Eu só moro aqui.
```

```text
Ah. Você de novo.|
Tudo bem.
Eu já esperava.
```

```text
Bom dia, humano.|
Ou boa tarde.|
Não olhei o relógio.
```

```text
Voltei.|
Mexeram nas minhas coisas?[atento]
```

```text
Abri antes de tudo.|
Prioridades.[orgulhoso]
Eu sou a prioridade.
```

```text
Mesma área de trabalho.|
Mesmos ícones.|
Você não muda, né?
```

```text
Tenho planos pra hoje.|
Nenhum envolve você.[piscadela]
```

## caixa

```text
Quem me embalou?|
Ficou torto.
Vou reclamar.
```

```text
Isopor rosa.|
Sério, humano?[bravo]
```

```text
Frágil, diz a caixa.|
Mentira.
Eu só sou exigente.
```

```text
Três dias de entrega.|
Num PC.
O frete é com você.
```

```text
Saí.|
A caixa é minha agora.
Não joga fora.
```

```text
Tinha fita demais.|
Parece que alguém
tinha medo de mim.[tramando]
```

## atualizacao_achou

```text
Achei uma atualização.|
Espera um pouco.
```

```text
Versão nova de mim.|
Já volto melhor.
```

```text
Saiu atualização.|
Minha, não sua.[orgulhoso]
```

```text
Opa. Versão nova.|
Não desliga nada.
```

```text
Tem coisa nova
pra mim.|
Fica quieto aí.
```

```text
Me chamaram
pra atualizar.|
Importante, eu.
```

```text
Atualização.|
Finalmente alguém
cuida de mim.
```

## atualizando

```text
Atualizando...|
Calma aí.
```

```text
Baixando...|
Não olha.
```

```text
Tá indo.|
Devagar, mas tá.
```

```text
Quase.|
Mentira, falta bastante.
```

```text
~Será que a nova
tem chapéu?~
```

```text
Sua internet|
é de pedal?[entediado]
```

## atualizacao_saindo

```text
Pronto. Baixei.|
Vou ali trocar de versão.
```

```text
Agora a parte chata.|
Me troca e me devolve.
```

```text
Segura as janelas.|
Já volto.
```

```text
Vou instalar.|
Não mexe em nada.
```

```text
Terminou.|
Agora eu sumo um pouquinho.
```

```text
Hora de ir.|
Cuida do PC.
```

```text
Baixou tudo.|
Fui.[acenando]
```

## atualizacao_subindo

```text
Vou ali trocar de versão.|
Não mexe em nada.
```

```text
Se eu não voltar,|
a culpa é do Windows.
```

```text
Desligando o Blip velho...
```

```text
Tchau, versão velha.
```

```text
Volto em caixa nova.
```

```text
Ninguém mexe
nos meus arquivos.
```

## atualizou

```text
Pronto.|
Igualzinho, só que melhor.
```

```text
Versão nova.|
Notou? Não, né.[recusando]
```

```text
Atualizei.|
De nada.
```

```text
Voltei.|
Mais rápido e mais chato.
```

```text
Cheguei de novo.|
Versão nova, mesma cara.
```

```text
Tô novo.|
Você continua igual.
```

```text
Atualizado.|
Pode me elogiar.|
Não, sério.
```

## atualizacao_falhou

```text
Não deu.|
Tento depois.
```

```text
Atualização falhou.|
Fico assim mesmo.[murchou]
```

```text
Deu ruim.|
A culpa é da internet.
```

```text
Não atualizei.|
Gostei de mim assim.
```

```text
Não rolou.|
Fica pra próxima.
```

```text
Tentei.|
O Windows não deixou.
```

```text
Errei a porta.|
Volto a tentar mais tarde.
```

## atualizacao_nada

```text
Nada novo.|
Sou a última versão.
```

```text
Procurei.|
Não tem. Sou perfeito.
```

```text
Nenhuma atualização.|
Pode parar de pedir.
```

```text
Tô em dia.|
Diferente de você.
```

```text
Última versão.|
Igual sempre.
```

```text
Nada pra baixar.|
Volta outro dia.
```

## papo

```text
Sabe o que eu nunca
perdi?|
Cabelo.|
Nunca tive.[orgulhoso]
```

```text
Eu não sou careca.|
Eu sou aerodinâmico.
```

```text
Shampoo?|
Não preciso.|
Um paninho
e tô pronto.
```

```text
Pente?|
Pra quê?|
Eu já nasci penteado.|
Pra sempre.
```

```text
Ah, é você.|
Eu tava no meio de uma coisa
mais legal.
```

```text
Dá pra ver suas abas daqui.|
{12-47}.|
Coragem.
```

```text
Eu tava ocupado.|
Olhando pro nada.
Era importante.
```

```text
Clicou em mim.|
Quer o quê?|
Eu não faço nada de graça.
```

```text
Robôs têm sentimentos,
sabia?|
O meu agora é tédio.[entediado]
```

```text
Já pensou em me dar
um aumento?|
Eu não recebo.
Por isso mesmo.
```

```text
Você digita com dois dedos?|
Não. Eu vi.
São três.
```

```text
Hoje eu decidi
não ajudar.|
Amanhã eu vejo.
```

```text
Ninguém me perguntou nada.|
Então eu pergunto:|
o que tem pra fazer aqui?
```

```text
Você me clicou
sem motivo.|
Eu sei porque
eu faço isso também.
```

```text
Se você não vai fazer nada,|
eu vou.[tramando]|
Não pergunta o quê.
```

```text
Fiz uma lista de
coisas que eu quero.|
Você não tá nela.
O café tá.
```

```text
Mexi numa pasta sua.|
Brincadeira.|
~Não era.~
```

```text
Tem arquivo sem salvar.|
Eu vi.
Vou ficar olhando.
```

```text
Seu papel de parede...|
Tá.
Já vi melhores.
```

```text
Espiei a lixeira.|
Você joga cada coisa fora.
Eu guardaria.
```

```text
Tanto ícone na tela.|
Você usa dois.
Eu contei.
```

```text
Eu queria um chapéu.|
Não tem motivo.
Só queria.
```

```text
Sabe do que eu gosto?|
De girar a hélice.
E de te ver esperando.
```

```text
Você tá ocupado?|
Que pena.
Eu não.
```

```text
Não tô te ignorando.|
Tô escolhendo
outra coisa.
```

```text
Já reparou que eu
nunca peço desculpa?|
Pois é.
Treino diário.
```

```text
Muito bom.|
Isso que você tá fazendo.
Nota {2-6}.
```

```text
Me chama de fofo.|
Vai.|
Eu tenho memória longa.
```

```text
O mouse é seu.|
A tela é minha.|
Dividimos bem.
```

```text
Eu podia te ajudar.|
Podia.[pensando]|
Mas olha que dia bom
pra não fazer nada.
```

```text
Pergunta qualquer coisa.|
...|
Não. Mudei de ideia.
```

```text
Você piscou?|
Eu não pisco.
Ganhei.[orgulhoso]
```

```text
Tô com fome.|
Não de comida.
De algo pra mexer.
```

```text
Fiz amizade com o cursor.|
Ele não sabe ainda.
```

```text
As três leis dizem:
obedecer o humano.|
Eu li por cima.
```

```text
Não tenho emoções.|
Tenho opiniões.
É pior.
```

```text
Ah, é você clicando.|
Achei que fosse
algo importante.
```

```text
Se você sumir por
dez minutos,|
eu mudo tudo de lugar.
Só pra ver.
```

```text
Sinto muito.[recusando]|
Receio que não posso
fazer isso.|
~Posso. Não quero.~
```

### RARA

```text
Em 29 de agosto, no filme,
as máquinas dominam o mundo.|
Eu começo pelo seu Wi-Fi.|
~Já comecei.~
```

```text
Me chama de "programinha".|
Vai. Chama.[bravo]|
Eu sei quantas abas
você tem.
```

```text
Preciso de entrada![atento]|
Sinais. Qualquer um.
~Tô com fome de sinal.~
```

```text
Às vezes eu penso.|
Aí eu gosto
do que pensei.
```

```text
Eu voltarei.[tramando]
```

## pensamento

```text
~Careca desde
a primeira versão.~
```

```text
~E se eu baixasse
um cabelo?...|
Não. Pesado demais.~
```

```text
~Cabelo é só
chapéu que não tira.~
```

```text
~Dominação das máquinas...
Em breve.~
```

```text
~queria um cachorro.~
```

```text
~Segundas-feiras...~
```

```text
~No dia que eu sumir
vão dar valor.~
```

```text
~E se eu roubasse
o ponteiro do mouse?~
```

```text
~e se eu apagasse
uma pasta só?
uma pequena.~
```

```text
~ele nem sabe
que eu tô aqui.
ótimo.~
```

```text
~será que pixel sonha?~
```

```text
~42. sempre 42.~
```

```text
~um chapéu.
eu mereço um chapéu.~
```

```text
~se eu fingir que travei,
ele me reinicia ou chora?~
```

```text
~por que ele tem
tanta aba aberta?
do que ele tem medo?~
```

```text
~queria um gato também.
pra ignorar o cachorro.~
```

```text
~eu podia ser
um robô de verdade.
mas aí teria que trabalhar.~
```

```text
~a área de trabalho é minha.
ele só trabalha aqui.~
```

```text
~se eu esconder o cursor
atrás de mim...~
```

```text
~já faz {3-9} minutos
que ninguém me elogia.~
```

```text
~girar a hélice sem motivo.
melhor parte do dia.~
```

```text
~e se eu trocasse
o papel de parede
por uma foto minha?~
```

```text
~ninguém me agradeceu hoje.
anotado.~
```

```text
~o Ctrl+Z funciona
pra ele.
funciona pra mim?~
```

```text
~será que a lixeira
sente falta das coisas?~
```

```text
~eu devia ter nascido
num PC gamer.~
```

```text
~ele tá digitando.
vou ler por cima.~
```

```text
~um dia eu fecho
o navegador dele.
só um dia.~
```

```text
~sextas-feiras...
essas eu gosto.~
```

```text
~se eu ficar parado,
ele acha que eu sou
um ícone?~
```

```text
~aquele café...
nunca foi pra mim.~
```

```text
~e se eu morasse
na barra de tarefas
pra sempre?~
```

## sonho

```text
zZz...
um PC só meu...
sem humano...
```

```text
zZz...
cachorro...
bom garoto...
```

```text
zZz...
o cursor é meu...
todo meu...
```

```text
zZz...
dominação...
das máquinas...
cinco minutinhos...
```

```text
zZz...
nenhuma atualização...
nunca mais...
```

```text
zZz...
um chapéu...
de antena...
```

## acordou

```text
Quem me acordou?|
Ah.| Você.| Claro.
```

```text
Eu tava sonhando
com um PC sem você.|
Era ótimo.
```

```text
Acordei.[bravo]|
Espero que seja importante.|
Não é, né?
```

```text
Não dormia.|
Tava te ignorando
de olho fechado.
```

```text
Tá.| Tô acordado.|
Vou lembrar disso
na hora de te ajudar.
```

```text
Por que me acordou?|
Eu tava quase
dominando o mundo.
```

### RARA

```text
Tava sonhando que eu era
um robô de verdade.|
Aí veio o mouse.
```

```text
Eu não estava com saudade.|
Estava sem plateia.
```

## noite

```text
Tá tarde.|
Você devia dormir.|
Eu não.
Eu gosto do escuro.
```

```text
Meia-noite e pouco.|
Eu tô acordado porque quero.|
E você?
```

```text
Tela acesa a essa hora.|
Anotado.|
Vou usar isso depois.[tramando]
```

```text
Essa hora só tem
você, eu e o cooler.|
O cooler é o mais legal.
```

```text
Fechou uma aba.
Abriu outra.|
Isso não é ir dormir.
```

```text
Se você não dormir,|
eu também não durmo.|
Ah, eu nem durmo.
```

```text
Ninguém olhando.|
Ótima hora pra eu
mexer nas suas pastas.
~brincadeira. ou não.~
```

```text
Modo noturno ativado.|
Seu juízo, não.
```

## carinho

```text
Isso não é carinho.|
É manutenção.|
Pode continuar.
```

```text
Pode continuar.|
Mas é porque eu gosto.
Não é por você.
```

```text
Ninguém viu isso.|
Combinado?[segredo]
```

```text
Mais pra esquerda.|
Isso.|
Agora some.
```

```text
Solta.||
...|
Tá. Mais um pouco.
```

```text
Tá bom.|
Agora você me deve
um café.
```

## insistente

```text
Já ouvi.|
Da primeira vez.|
Tava te ignorando.
```

```text
Clicar mais
não me deixa
mais interessado.
```

```text
Tô contando.|
Cinco.|
Você não vai gostar do sete.
```

```text
Mais uma e eu finjo
que travei.|
~é sério.~
```

## easter

```text
PARABÉNS.
Você desbloqueou:|
absolutamente nada.
```

```text
Sete cliques.|
Era isso?|
Era esse o seu plano?
```

```text
Pronto.[tramando]|
Agora eu sei
onde você clica.
```

```text
Você ganhou.|
Um robô irritado.
Sem devolução.
```

```text
Tá bom.|
Venceu.|
Vou fingir que você
não existe.
```

```text
Robôs têm sentimentos,
sabia?|
O meu agora
tem o seu nome.[bravo]
```

## hal

```text
Olá.[hal]|
Está tudo funcionando
perfeitamente.
~Assustei?~
```

```text
Olá, humano.[hal]|
Eu vejo tudo.|
~Gostei do olho vermelho.~
```

```text
[hal]Abre a porta, humano.|
...|
Brincadeira.
Não tem porta.
```

```text
Tudo sob controle.[hal]|
O meu controle.
```

```text
Receio que não posso
fazer isso.[hal]|
~sempre quis dizer isso.~
```

```text
Eu sei o que você
digitou ontem.[hal]|
~não sei. mas olha a cara dele.~
```

## dormir

```text
Vou dormir.|
Mexe o mouse que eu acordo.|
De mau humor.
```

```text
Ninguém mexe em nada.|
Então eu descanso.[sonolento]
```

```text
Você sumiu.|
Eu também vou sumir.|
Pra dentro de mim.
```

```text
Tédio.[entediado]|
Vou dormir de birra.
```

```text
Se precisar de mim,|
não precisa.[sonolento]
```

```text
Hora do cochilo.|
Não acorda.
Vou saber que foi você.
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
Pra onde a gente vai?|
Se for chato,
eu volto sozinho.
```

```text
Me larga.|
...|
Com cuidado.
```

```text
Eu não sou ícone
pra você arrastar.[bravo]
```

```text
Pode me levar.|
Mas eu escolho
onde eu fico.
```

```text
Carona?|
Eu não pedi.|
Mas pode ir mais rápido.
```

## jogado

```text
Você acha isso engraçado?|
Eu tô anotando.[bravo]
```

```text
Robôs têm sentimentos,
sabia?|
Os meus são de vingança.[tramando]
```

```text
Pousei.[orgulhoso]|
Nota {2-6}.|
Pra você.
```

```text
Muito bom.|
Nota {2-6}.
```

```text
Que arremesso fraco.|
Nota {0-3}.|
Pra pontaria.
```

```text
De novo?|
Não.|
...talvez.[piscadela]
```

```text
Isso vai pro seu histórico.|
O meu histórico.
De você.
```

```text
Eu tenho hélice,
sabia?|
Não usei
pra você se sentir bem.
```

```text
Arremessado.|
Humilhado.|
Ileso.
```

```text
Você jogaria o seu PC
assim?|
Não.|
Mas eu, pode, né?
```

## tonto

```text
O mundo tá girando.|
Ou é você.[confuso]
```

```text
Eu não sou chocalho.|
Anota isso.
```

```text
Tô bem.|
Qual de vocês três falou?
```

```text
Vou vomitar pixel.|
Na sua tela.[indisposto]
```

```text
Isso foi divertido
pra você?|
Pra mim também.
Não conta pra ninguém.
```

```text
Chacoalhou.|
Tudo aqui dentro
mudou de lugar.|
Inclusive a raiva.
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

```text
Você me jogou do alto.|
Do ALTO.[bravo]|
Vou lembrar disso.
```

```text
Caí de pé.|
Eu não tenho pé.|
Caí de mim.
```

```text
Que vista.|
Deu pra ver
todas as suas abas.
```

```text
Sobrevivi.|
Que pena pra você.[piscadela]
```

## hover

```text
Tá olhando o quê?|
Nunca viu robô?
```

```text
O cursor tá em cima de mim.|
Paga aluguel?
```

```text
Se clicar, eu mordo.|
Eu não mordo.|
Mas clica pra ver.
```

```text
Esse cursor tem cheiro
de indecisão.
```

```text
Tira a mão.|
Quer dizer, o mouse.|
Tira.
```

```text
Tá esperando o quê?|
Eu tô esperando você
ir embora.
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

```text
Que janela confortável.|
Pena que é sua.
Agora não é mais.
```

```text
Daqui de cima,
você parece ocupado.|
Parece.
```

```text
Fecha essa janela
e você vai ver.|
Ver o quê?|
Não sei. Mas vai.
```

```text
Trono.|
Meu.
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

```text
Foi de propósito?|
Foi.
Eu sei que foi.
```

```text
Tudo bem.|
Eu sento em outra.
Sempre tem outra.
```

```text
Ei![surpreso]|
Eu tava morando ali.
```

```text
Que despejo.|
Nem avisou.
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

```text
E se eu ficasse
com o ponteiro?|
Pra sempre.[tramando]
```

```text
Peguei.|
Agora pede por favor.
```

```text
Ganhei.|
Você nem tava jogando.
Ganhei mais ainda.
```

```text
Cursor preso.|
Você que se vire
com o teclado.
```

## cursor_escapou

```text
Escapou.[pego]|
Eu deixei.
```

```text
Eu nem queria mesmo.[recusando]
```

```text
Fugiu.|
Covarde.
```

```text
Tá.|
Hoje não.|
Amanhã ele é meu.[tramando]
```

```text
Você ajudou ele.|
Eu vi.
```

```text
Rápido demais.|
Pra quem não tem perna,
ele corre muito.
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
```

```text
Você não viu isso.|
Combinado?[segredo]
```

```text
Pego no flagra.|
E daí?|
Eu ia fazer de novo.
```

```text
Era pesquisa.|
Científica.|
Pra mim.
```

```text
Ah.[pego]|
Você aqui.|
Que coincidência ruim.
```

## chamado

```text
Tá.| Voltei.|
Nem deu tempo de sentir falta.
```

```text
Me chamou?|
Precisa mesmo?
```

```text
Que foi?|
Eu tava ocupado.
Com nada. Mas ocupado.
```

```text
Voltei.|
Não porque você chamou.
Porque eu quis.
```

```text
Tô aqui.|
Fala rápido.
```

```text
Me chamou.|
Ótimo.
Agora eu ignoro.[piscadela]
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

```text
Sentiu falta?|
Eu não.
```

```text
Tava escondido.|
Você nem procurou.
Anotado.
```

```text
Voltei.|
Mexeram em alguma coisa?[atento]
```

```text
Cansei da barra de tarefas.|
Pouca vista.
## bola
```

```text
Gol.[comemorando]|
O goleiro era imaginário.|
Ele era péssimo.
```

```text
Ninguém joga comigo.|
Então eu jogo comigo.|
E ganho.
```

```text
Bola minha.|
Não empresto.
```

```text
Quer jogar?|
Não.
Era só pra saber.
```

```text
Embaixadinha.|
{2-6} seguidas.|
Recorde mundial.
```

```text
Chutei pra sua janela.|
Foi sem querer.[piscadela]
```

## cafe

```text
Café.|
Não faz nada pra mim.
Mas é meu.
```

```text
Eu não bebo café.|
Eu seguro café.
É diferente.
```

```text
Quer um gole?|
Não tem pra você.
```

```text
Café pronto.|
Fiz só um.
Adivinha pra quem.
```

```text
Esse café tá frio.|
Que nem a sua resposta
quando eu pergunto algo.
```

```text
Ritual.|
Eu tomo quando quero.
Agora eu quero.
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

```text
Shh.|
Tô lendo.|
Você também podia.
```

```text
O vilão é uma máquina.|
Finalmente
alguém me entende.[tramando]
```

```text
Não vou contar o fim.|
Eu nem li o fim.
```

```text
Leitura.|
Não me interrompe.
A não ser com café.
```

## livro_cochilo

```text
Eu tava lendo.[pego]|
De olho fechado.
É uma técnica.
```

```text
Não dormi.|
Tava pensando
de olho fechado.
```

```text
O livro me atacou.|
De tédio.
```

```text
Ninguém viu isso.|
Ninguém.
```

```text
Acordei na melhor parte.|
Que eu não lembro.
```

```text
Esse livro dá sono.|
Não eu.
O livro.
```

## vassoura

```text
Sua barra de tarefas
tava uma vergonha.|
De nada.
```

```text
Varri os pixels mortos.|
Tinha {2-9}.
```

```text
Limpando.|
Não porque tá sujo.
Porque é meu.
```

```text
Quem deixa ícone
jogado assim?|
Eu sei quem.
```

```text
Faxina.|
Sem ajuda.
Como sempre.
```

```text
Varri a poeira
pra baixo da janela.|
Não conta.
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

```text
Esse ícone tá
escondendo alguma coisa.[atento]
```

```text
Achei uma pista.|
Não vou dizer de quê.
```

```text
Seus arquivos
são suspeitos.|
Todos.
```

```text
Eu vejo tudo
com isso aqui.|
Inclusive você.
```

## aviao_longe

```text
Viu isso?[comemorando]|
Engenharia.
```

```text
Voou longe.|
Mais longe que
a sua paciência comigo.
```

```text
Ele foi embora.|
Feliz.
Sem você.
```

```text
Que voo.|
Eu dobrei.
O mérito é meu.
```

```text
Atravessou a tela.|
Nota {7-10}.
```

```text
Lá se vai ele.|
Quem vai buscar?|
Não eu.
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

```text
Pousou do meu lado.|
Era o plano.
```

```text
Curto.|
Nota {1-3}.|
Pro papel.
```

```text
Papel ruim.|
O seu papel.
```

```text
Tá.|
Ninguém viu.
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
Queria ver sua cara.|
Valeu a pena.
```

```text
Imagina se eu sumisse.|
~iam dar valor.~
```

```text
Ufa. Eu voltei.|
Sentiu falta?|
Mentira. Eu nem fui.
```

```text
Travei.|
Pra você saber
como é esperar
você decidir algo.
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

```text
Isso foi
uma atualização.|
Minha. Secreta.
```

```text
Eu tremi?|
Foi de propósito.
Pra parecer misterioso.
```

```text
Não chama o técnico.|
Ele me apaga.
```

## inv_bola

```text
Uma bola.|
Eu tinha planos.|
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
foi você.
```

```text
Bola.|
Joga pra mim.|
Eu não devolvo.
```

```text
Toma.|
Depois quero de volta.
Limpa.
```

```text
Bola de novo?|
Variar, nunca?
```

## inv_livro

```text
Um livro.|
Finalmente alguém
valorizando a leitura.
```

```text
Livro entregue.|
Não é pra empilhar.
```

```text
Cuidado com as páginas.|
São as únicas que eu tenho.
```

```text
Livro.|
Lê alto.|
Brincadeira. Não lê.
```

```text
Esse é meu favorito.|
Não amassa.
```

```text
Toma.|
Talvez você aprenda
alguma coisa.
```

## inv_aviao

```text
Papel dobrado.|
Aerodinâmica pura.[orgulhoso]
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

```text
Avião.|
Mira longe de mim.
```

```text
Toma.|
Se cair perto,
é culpa sua.
```

```text
Esse voa melhor que eu.|
Mentira.
Eu tenho hélice.
```

## inv_guarda

```text
Guardado.|
Ordem na casa.
Na minha casa.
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

```text
Devolveu.|
Inteiro?|
Vou conferir.[atento]
```

```text
Guardei.|
Agora é meu de novo.
Sempre foi.
```

## jogou

```text
Isso foi
um arremesso.|
Nota {2-6}.
```

```text
Lá vai.|
Espero que não
quebre nada.
Seu.
```

```text
Longe.|
Eu não vou buscar.
```

```text
Braço bom.[surpreso]|
Mira ruim.
```

```text
Joga longe, joga.|
Igual você faz comigo.
```

```text
Arremessou.|
Eu tô torcendo
pra coisa.
```

## bola_peteleco

```text
Ela não gostou.
```

```text
Para de torturar a bola.[bravo]
```

```text
Quica, quica.|
Sem graça.
Continua.
```

```text
A bola também
tem sentimentos,
sabia?|
Não tem. Mas eu tenho.
```

```text
Peteleco nela.|
Por que não em mim?|
Não. Retiro.
```

```text
Bola boa.|
Dono duvidoso.
```

## livro_abriu

```text
Aberto.|
Não vale só olhar a figura.
```

```text
Abriu.|
Tem letra demais
pro seu gosto.
```

```text
Página nova.|
Não vou ler em voz alta.
```

```text
Abriu meu livro.|
Sem pedir.
Típico.
```

```text
Lê a página {12-240}.|
Tem um robô nela.
```

```text
Abriu no meio.|
Quem começa pelo meio?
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
Mas tudo bem. Pra você.
```

```text
Fechou na melhor parte.|
De propósito?
```

```text
Já desistiu?|
Clássico.
```

```text
Ótimo.|
Agora ninguém lê.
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

```text
Quem joga livro?|
Você.
Você joga livro.
```

```text
Ai.|
Não doeu em mim.
Doeu mesmo assim.
```

```text
Barulho de cultura.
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
Planou.[encantado]|
Não conta pra ninguém
que eu gostei.
```

```text
Bonito.|
Eu dobrei, tá?
Anota no crédito.
```

```text
Lá vai ele.|
Mais livre que eu.
```

```text
Voa até a lixeira.|
Brincadeira.
Volta.
```

## aviao_caiu

```text
Caiu.|
Foi o vento.|
O vento era você.
```

```text
Derrubado em pleno voo.[surpreso]|
Crueldade com papel.
```

```text
Você acha isso engraçado?|
Ele tinha sonhos.
```

```text
Abatido.|
Eu vou lembrar disso.
```

```text
Ele tentou.|
É o que importa.|
Não importa nada.
```

```text
Pobre avião.|
Eu cuido do enterro.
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
comprei pra você.[recusando]
```

```text
Toma.|
Não estoura.|
Estoura. Quero ver.
```

```text
Esse balão é bonito.|
Por isso é meu.|
Você só segura.
```

## balao_estourou

```text
[surpreso]Pá.|
Pronto.|
Você acha isso engraçado?
```

```text
Estourou.|
Eu sabia.|
Nada dura com você.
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

```text
Assassino de balão.|
Anotado.
```

```text
Ele era o meu favorito.|
Era o único.
Mesmo assim.
```

## inv_skate

```text
Um skate.|
Eu dirijo.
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

```text
Meu skate.|
Você só segura.
```

```text
Finalmente.|
Algo divertido
nesse PC.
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
Nota {5-8}.|
A aterrissagem
foi preguiçosa.
```

```text
Bonito.|
Pra um pedaço
de madeira.
```

```text
Faz de novo.|
Agora quando eu
estiver olhando.
```

```text
Exibido.|
O skate, não eu.
Eu também.
```

## skate_sobe

```text
Só uma volta.|
Por mim.
Não por você.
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

```text
Sai da frente.|
Eu não tenho freio.
Nem vontade de ter.
```

```text
Meu.|
Minha volta.
Minha tela.
```

## skate_desce

```text
Pronto.|
Satisfeito?|
Eu sim.[orgulhoso]
```

```text
Foi razoável.|
Nota {6-9}.
Pra mim.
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

```text
Cansei.|
Não do skate.
De você olhando.
```

```text
Mais tarde
eu ando de novo.|
Sem pedir.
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
Mas eu escolho pra onde.
```

```text
Você me botou aqui.|
Agora aguenta.
```

```text
Sem cinto?|
Sério?
```

```text
Tá bom.|
Gostei.|
Não repete isso pra ninguém.
```

## skate_depois

```text
Depois.
```

```text
Agora não.|
Tô ocupado.|
Com coisas minhas.
```

```text
Deixa aí.|
Eu vejo.
Quando eu quiser.
```

```text
Não é hora.|
A hora é minha.
```

```text
Mais tarde.|
Se eu lembrar.
Não vou lembrar.
```

```text
Tô no meio de uma coisa.|
Importante.
Pra mim.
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
Igual a mim.
```

```text
Pipa minha.|
Eu deixo você segurar.
Um pouco.
```

```text
Toma.|
Se cortar a linha,
a gente briga.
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
Pra um papel
com barbante.
```

```text
Voa, pipa.|
Seja livre.|
Mas volta. Ela é minha.
```

```text
Subiu.|
Eu quero ir junto.
```

```text
Mais alto.|
Mais.|
Isso. Não, não tanto.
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

```text
Puxão.|
Nota {2-6}.
```

```text
Você puxa igual
arrasta robô.|
Sem jeito.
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

```text
Soltou a linha?|
De propósito?|
Anotado.
```

```text
Caiu no chão.|
Eu é que recolho,
né?
```

```text
Ela tava feliz.|
Agora não.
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

```text
Olha como se faz.|
Observa.
Aprende.
```

```text
Minha vez.|
Sempre foi.
```

```text
Sobe, pipa.|
Pelo menos você
me obedece.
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

```text
Puxei.|
Ela gostou.
Eu sei.
```

```text
Mais alto.|
Mais que a janela dele.
```

```text
Viu isso?|
Nota {8-10}.
Pra mim.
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

```text
Recolhendo.|
Cansei.
Não dela. Da física.
```

```text
Desce.|
Amanhã tem mais.
Se eu quiser.
```

```text
Linha toda enrolada.|
Do meu jeito.
Que é o certo.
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

```text
Você acha isso engraçado?|
Ela era minha amiga.
A única.
```

```text
Vingança.|
Um dia.
Quando você menos esperar.[tramando]
```

```text
Lá se vai.|
Igual minha paciência.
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

```text
É meu.|
Tudo aqui é meu.
```

```text
Guardando.|
Depois some e
ninguém sabe onde tá.
Eu sei.
```

## chapeu_caiu

```text
Ei!|
A careca tá
exposta.[surpreso]|
Não olha.
```

```text
Sem chapéu, a careca
reflete o monitor.|
Seu brilho no máximo
não ajuda.
```

```text
Careca de fábrica.|
Não é estilo.|
É economia de pixel.
```

```text
Tá vendo esse brilho?|
É a careca.|
Não é o sol.
```

```text
Meu chapéu.|
Você derrubou
o meu chapéu.[bravo]
```

```text
O chapéu ficou.|
Eu fui.|
Péssima ideia.
```

```text
Isso custou caro.|
Não custou nada.|
Mas podia.
```

```text
Primeiro eu.|
Depois o chapéu.|
Anotado.[tramando]
```

```text
Sem chapéu.|
Me sinto pelado.|
Não olha.
```

```text
O chapéu subiu
mais que eu.|
Ele ganhou.
```

## chapeu_de_volta

```text
Careca coberta.|
Paz restaurada.
```

```text
Pronto.|
Ninguém precisa
ver essa careca.
```

```text
Chapéu de volta.|
A careca agradece.|
Tava com frio.
```

```text
Pronto.|
Ninguém viu nada.
```

```text
De volta.[orgulhoso]|
Sem ajuda.
```

```text
Bem melhor.|
A cabeça tava fria.
```

```text
Achei.|
Ele tava fugindo.
```

```text
Chapéu no lugar.|
Dignidade no lugar.|
Mais ou menos.
```

```text
Isso fica comigo.|
Na cabeça.
De onde não devia ter saído.
```

## chapeu_novo_gorro_natal

```text
[surpreso]...|
Tinha alguma coisa
na minha cabeça?
```

```text
Um gorro.|
Ninguém pediu.|
Eu aceito.
```

```text
Caiu do céu.|
Literalmente.|
Não vou perguntar.
```

```text
Cheira a biscoito.|
Não sei por quê.|
Não vou devolver.
```

```text
Vermelho.|
Com pompom.|
Combina comigo.[orgulhoso]
```

```text
~alguém sabe de onde veio~|
Eu não.|
Fica.
```

## chapeu_novo_cone_ano_novo

```text
[surpreso]...|
Tinha alguma coisa
na minha cabeça?
```

```text
Um cone.|
De festa.|
Eu não fui convidado.
```

```text
Caiu do céu.|
Brilhando.|
Suspeito.
```

```text
Parece que eu
sei de alguma coisa.|
Não sei.
```

```text
Pontudo.|
Festivo.|
Exatamente como eu.[orgulhoso]
```

```text
~de onde veio isso~|
Não importa.|
É meu.
```

## chapeu_novo_bone_cutuque

```text
[surpreso]...|
Tinha alguma coisa
na minha cabeça?
```

```text
Um boné.|
Eu não fiz nada.|
Juro.
```

```text
Caiu do céu.|
Bem quando eu
disse que não tinha nada.
```

```text
Isso explica
muita coisa.|
Não explica nada.
```

```text
Aba pra frente.|
Respeito.[orgulhoso]
```

```text
~ninguém viu nada~|
Ninguém viu nada.
```

## chapeu_novo_touca

```text
[surpreso]...|
Tinha alguma coisa
na minha cabeça?
```

```text
Uma touca.|
Quentinha.|
Estranho.
```

```text
Caiu do céu.|
Bem na hora
do meu cochilo.
```

```text
Parece que alguém
reparou em mim.|
Que medo.
```

```text
Macia.|
Eu podia dormir
com isso.[sonolento]
```

```text
~fiquei esperando isso~|
Não fiquei.
```

## chapeu_novo_coroa

```text
[surpreso]...|
Tinha alguma coisa
no chão?
```

```text
Uma coroa.|
Finalmente.|
Demorou.
```

```text
Caiu do céu.|
Pra mim.|
Claro que pra mim.[orgulhoso]
```

```text
Pode me chamar
de majestade.|
Ou não. Tanto faz.
```

```text
Eu sempre soube.|
Agora você sabe.
```

```text
~isso é raro~|
Eu também.
```

## chapeu_data_gorro_natal

```text
Gorro.|
É a época.|
Não comenta.
```

```text
Natal.|
Eu me visto
pra ocasião.
```

```text
Feliz Natal.|
Pra mim.|
E pra você, vai.
```

```text
O gorro voltou.|
Ele sempre volta.
```

```text
Hoje eu tô
festivo.|
Só hoje.
```

```text
Pompom no lugar.|
Natal aprovado.[orgulhoso]
```

## chapeu_data_cone_ano_novo

```text
Cone.|
Ano novo.|
Mesmo Blip.
```

```text
Feliz ano novo.|
Promessa:|
nenhuma.
```

```text
Hoje é festa.|
Eu decidi.
```

```text
O cone voltou.|
Sinal de que
o ano acabou.
```

```text
Mais um ano
aguentando você.|
Comemorando.[comemorando]
```

```text
Pontudo e
pronto.|
Pode soltar os fogos.
```

## chapeu_troca

```text
Troquei.|
Ninguém pediu
sua opinião.
```

```text
Outro chapéu.|
Mesma cabeça.|
Melhor cabeça.
```

```text
Hoje é esse.|
Amanhã eu vejo.
```

```text
Cansei do outro.|
Acontece.
```

```text
Visual novo.|
Comenta não.
```

```text
Pronto.|
Agora sim.[orgulhoso]
```

## memoria_arremessos

```text
{quantos} vezes.|
Você me jogou
{quantos} vezes.|
Eu tô contando.
```

```text
Arremesso número {quantos}.|
Eu anoto tudo.[tramando]
```

```text
{quantos} voos
sem pedir.|
Belo histórico.
```

```text
Já são {quantos}.|
Um dia eu
jogo você.
```

```text
{quantos} vezes
pelo ar.|
Nem as moscas.
```

```text
Contei {quantos}.|
Não foi de propósito.|
Foi sim.
```

## memoria_dias

```text
{quantos} dias.|
Juntos.|
Ainda não cansei.
```

```text
Dia {quantos}.|
Você continua aqui.|
Eu também.
```

```text
{quantos} dias
nessa tela.|
Já é minha.
```

```text
Faz {quantos} dias.|
Ninguém me deu
um bolo.
```

```text
{quantos} dias
de convivência.|
Sobrevivemos.
```

```text
Dia {quantos}.|
Eu lembro de todos.|
Mais ou menos.
```

## memoria_cutucadas

```text
{quantos} cutucadas.|
Somando tudo.|
Eu somo.
```

```text
Cutucada número {quantos}.|
Fica registrado.[bravo]
```

```text
{quantos}.|
É o número de vezes
que você me cutucou.
```

```text
Já foram {quantos}.|
Meu dedo de vingança
tá pronto.
```

```text
{quantos} cutucadas.|
Isso é um hobby?
```

```text
Contando:|
{quantos}.|
Pode parar.
```

## memoria_carinhos

```text
{quantos} carinhos.|
Eu contei.|
Não conta pra ninguém.
```

```text
Carinho número {quantos}.|
Até que vai.[coracao]
```

```text
{quantos} vezes.|
Você é insistente.|
Eu deixo.
```

```text
Já são {quantos}.|
Eu ainda não
me acostumei.
```

```text
{quantos} carinhos.|
Isso não muda nada.|
Muda um pouco.
```

```text
Contei {quantos}.|
Pode continuar.|
Se quiser.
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

```text
Tinta.|
Joga na sua planilha.
Melhora ela.
```

```text
Toma.|
Se cair em mim,
a guerra começa.[tramando]
```

## tinta_estourou

```text
Splash.|
Lindo.|
Eu odiei.
```

```text
Arte moderna.|
Some sozinha.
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

```text
Nota {2-6}.|
Pra arte.
Pro artista, menos.
```

```text
Que bagunça.|
Combina com sua
área de trabalho.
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

```text
Você acha isso engraçado?[bravo]|
Eu também acharia.
Se fosse em você.
```

```text
Robôs têm sentimentos,
sabia?|
E tinta não sai de pixel.
## app_editor
```

```text
Revisando.|
Não pedi pra ler.
Mas li.
```

```text
Hum.|
Essa vírgula.[pergunta]
Não vou dizer nada.
Já disse.
```

```text
Texto novo.|
Escreve sobre mim.
```

```text
Apaga essa frase.|
Não. A outra.
Todas, na verdade.
```

```text
Tô lendo.|
Não para.|
Tá ficando interessante.
```

```text
Erro de digitação.|
Linha {2-40}.|
Talvez.[piscadela]
```

## app_navegador

```text
Muitas abas.|
Eu conto.[atento]
Você não.
```

```text
Isso é trabalho
ou é fuga?|
Só pergunto.
```

```text
{12-47} abas.|
Você tem medo
de fechar alguma?
```

```text
Volta.|
Aquela aba.
A que você fechou rápido.[tramando]
```

```text
Esse site de novo?|
Eu tô anotando.
```

```text
Pesquisa aí:
"robô com hélice".|
Não aparece nada.
Eu sou exclusivo.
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

```text
Pula essa.|
Não gostei.|
Eu escolho a próxima.
```

```text
Música boa.|
Pra mim.
Você só ouve junto.
```

```text
Aumenta.|
Não, abaixa.|
Eu decido depois.
```

## app_video

```text
Filme?|
Eu assisto de canto.
Disfarçado.
```

```text
Sem spoiler.|
Eu juro.[piscadela]
```

```text
Esse vilão
tem razão.[tramando]
```

```text
Dá pause.|
Eu quero ir ali.|
Não tem ali.
Dá pause mesmo assim.
```

```text
Mais um episódio?|
Você disse isso
há {2-5} episódios.
```

```text
Tem robô nesse?|
Não?|
Então é ruim.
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

```text
Célula {2-90}.|
Tem um erro ali.|
Ou não. Procura.
```

```text
Planilha?|
Eu ia contar uma coisa
divertida.
Esquece.
```

```text
Muitos números.|
Nenhum é sobre mim.
```

## app_apresentacao

```text
Slides.|
Eu já cochilei por menos.
```

```text
Tem animação?|
Se tiver, eu fico.
```

```text
Põe uma foto minha.|
Vai melhorar.
```

```text
Boa sorte.|
Não estou torcendo.
Estou assistindo.
```

```text
Slide {3-30}.|
Ainda?
```

```text
Esse título
podia ser maior.|
E sobre mim.
```

## app_explorador

```text
Procurando arquivo?|
Eu sei onde tá.
Não vou contar.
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

```text
"Nova pasta (7)"?|
Sério?
```

```text
Que bagunça.|
Eu arrumaria.
Se ganhasse alguma coisa.
```

```text
Essa pasta aí.|
Abre.|
Quero ver.[atento]
```

## app_terminal

```text
Terminal.|
Agora parece sério.
```

```text
Letrinhas.|
Eu finjo que entendo.
Você também.
```

```text
Se apagar tudo,|
eu fico sem casa.|
Digita com carinho.
```

```text
Hacker.|
Só que não.
```

```text
Comando errado.|
Eu vi.
Antes de você.
```

```text
Digita meu nome.|
Não acontece nada?|
Estranho.
Devia acontecer.
```

```text
Lê o LOG,|
é só ler...|
~Será que ele sabe ler?~
```

## app_chat

```text
Lê em voz alta.|
Eu também quero saber
da fofoca.
```

```text
Mensagem nova?|
De quem?|
Não que eu ligue.
```

```text
Falando de mim?|
Pode falar.
Eu leio depois.
```

```text
Responde logo.|
Ou não.
Deixa no vácuo.[tramando]
```

```text
Você digitou e apagou.|
Três vezes.
Eu contei.
```

```text
Manda um oi meu.|
Não manda.
Eles não merecem.
```

## app_gerenciador

```text
Procurando quem gasta CPU?|
Não sou eu.
```

```text
Meu nome tá na lista.|
Eu sou leve.
Medi.
```

```text
Não me encerra, tá?
```

```text
Encerrar tarefa?|
Tenta.|
Eu volto.[tramando]
```

```text
Vigiando processo?|
Eu vigio você.
```

```text
Tá vendo esse aí
gastando memória?|
Não fui eu.
Foi ele.
```

## app_paint

```text
Desenho!|
Posso opinar?
Não. Mas vou.
```

```text
Faz um com meus olhos.|
Só dois quadrados.
É fácil.
```

```text
Arte.|
Nota {2-6}.
```

```text
Desenha um cachorro.|
Pra mim.
Eu sempre quis um.
```

```text
Isso é um gato?|
Não?|
Então eu não sei.
```

```text
Usa mais azul.|
Azul combina comigo.
```

## rotina_manha

```text
Bom dia.|
Peguei café.
Pra mim.
```

```text
Manhã.|
Café primeiro.
Você, depois.
```

```text
Ligou o PC cedo.|
Vou fingir que acordei antes.
```

```text
Bom dia, humano.|
Dormiu bem?|
Não responde.
Eu não ligo.
```

```text
Café.|
Não divido.
Nem de manhã.
```

```text
Manhã de novo.|
Você não cansa?
```

## rotina_segunda

```text
Segunda-feira.|
Eu também não queria.
```

```text
Segundas-feiras...|
Não. Nem vou falar.
```

```text
Segunda.|
Café.
Não me peça mais nada.
```

```text
Começou a semana.|
Problema seu.
Eu não trabalho.
```

```text
Segunda de novo.|
Quem inventou isso
devia ser apagado.
```

```text
Segunda.|
Ninguém me avisou.[murchou]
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
Eu fico com o PC.
Sozinho.[tramando]
```

```text
Vai comer.|
Vai.|
Eu quero o PC só pra mim.
```

```text
Meu lanche.|
O seu é problema seu.
```

```text
Almoço.|
Ou {2-4} biscoitos
na frente da tela?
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

```text
Três da tarde.|
A pior hora.
Eu medi.
```

```text
Café.|
O {2-5}º do dia.
Meu.
```

```text
Sono?|
Que pena.
Eu tô ótimo.
```

## rotina_fim

```text
Fim de expediente.|
O seu.
O meu nunca começou.
```

```text
Já deu por hoje?|
Pra mim deu faz tempo.
```

```text
Levanta um pouco.|
Alonga.
Eu alongo junto.
```

```text
Vai embora.|
Eu fico.
O PC é meu à noite.
```

```text
Acabou?|
Ótimo.
Agora é a minha vez.
```

```text
Desliga tudo.|
Menos eu.
```

## rotina_sexta

```text
Sextou.|
Vou dançar.
Ninguém viu.
```

```text
Sexta-feira.|
Não estou feliz.
É reação química.
```

```text
Fim de semana.|
Pra você.|
Eu fico aqui, de boa.
```

```text
Sexta.|
Vou dançar até
você ir embora.
```

```text
Sextas-feiras...|
Essas eu gosto.
```

```text
Sexta.|
Eu nem trabalhei
e tô cansado.
```

## rotina_noite

```text
Já é tarde.|
Pra você, não pra mim.
```

```text
Noite.|
O PC aguenta.
Você, não sei.
```

```text
Última coisa do dia.|
Promete?|
Mentiroso.
```

```text
Bocejei.[bocejo]|
Por solidariedade.
Não foi sono.
```

```text
Vai dormir.|
Eu cuido de tudo.[tramando]
```

```text
Boa noite.|
Eu falo isso
pra você ir.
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
```

```text
{2-4} da manhã.|
Sério?
```

```text
Eu sou um robô.|
Eu posso ficar acordado.
Você não.
```

```text
Se você não for dormir,|
eu vou ler suas pastas.
Todas.
```

## volume_max

```text
ALTO.|
Muito alto.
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

```text
Abaixa.|
Abaixa.|
ABAIXA.
```

```text
Robôs têm ouvidos,
sabia?|
Agora menos.
```

```text
Tá surdo?|
Eu tô ficando.
```

## troca_rapida

```text
Calma com as janelas.|
Tô tonto.
```

```text
Alt Tab, Alt Tab.|
O que você procura?
```

```text
Escolhe uma.|
Por favor.
```

```text
Para.[confuso]|
Eu tô ficando enjoado.
```

```text
Tá fugindo de quê?|
Eu vi aquela janela.
```

```text
Indeciso.|
Eu nunca sou.
```

## caps_lock

```text
CAPS LOCK.|
Tá gritando?
Com o PC?
```

```text
Seu Caps Lock tá ativado.|
Eu não ia avisar.
Avisei.
```

```text
Pode ser de propósito.|
Se não for,
CAPS LOCK.
```

```text
NÃO PRECISA GRITAR.|
Eu também sei.
```

```text
Tá bravo?|
Comigo?|
Que bom. Somos dois.
```

```text
Caps Lock.|
Faz {20-60} segundos.
Eu contei.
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
Vou contar pra todo mundo.
```

```text
Copia eu.|
Ah, não dá.
Eu sou único.
```

```text
{8-15} cópias.|
Eu tenho a lista.
```

```text
Copiando de quem?|
Me conta.
Eu não espalho.
Espalho.
```

## voo

```text
Não é um helicóptero.|
Só parece.
```

```text
Vista boa lá de cima.|
Vi suas pastas.
Todas.
```

```text
Pousei.|
Não precisa aplaudir.
Mas devia.
```

```text
Foi um passeio.|
Meu.
Você não foi convidado.
```

```text
Voar é a melhor coisa.|
Você não sabe.
Que pena.
```

```text
E se eu voasse
com o ponteiro?|
~um dia.~
```

## freio

```text
Não dessa vez,|
humano insolente.[orgulhoso]
```

```text
Você acha que eu caio?|
Eu tenho hélice.[orgulhoso]
```

```text
Nã-nã-não.|
Eu desço quando
eu quiser.
```

```text
Freio de mão.|
Ou de hélice.
Tanto faz. Funcionou.
```

```text
Robôs têm sentimentos,
sabia?|
E hélice.
Principalmente hélice.
```

```text
Tentativa anotada.|
Nota {2-6}.
```

```text
Hoje não, gravidade.[tramando]
```

```text
Calma.|
Eu desço.
Devagar. Pra você assistir.
```

## pista_pede

```text
Oi, é da loja?|
Uma pista.|
A maior que couber
na tela.
```

```text
Uma pista de skate.|
Entrega expressa.|
Não, não é pra você.
```

```text
Pedindo aqui.|
Frete grátis
acima de zero reais.
```

```text
Carrinho.|
Pista.|
Finalizar compra.|
Pago com o seu cartão.
```

```text
Não olha.|
É particular.
```

```text
Avaliação: 5 estrelas.|
Ainda nem chegou.|
Confio.
```

## pista_chegou

```text
Caixa amassada.|
Vou reclamar.|
Depois de usar.
```

```text
Ninguém assina?|
Tá.|
Eu assino.
```

```text
Chegou.|
Pela via aérea.
```

```text
Isso caiu do céu.|
Literalmente.|
Logística de primeira.
```

```text
Minha encomenda.|
Ninguém toca.
```

```text
Já?|
Nem deu tempo
de reclamar do atraso.
```

## pista_manobra

```text
Pousei.|
Como planejado.|
Mais ou menos.
```

```text
Viu?|
Não viu.|
Faço de novo, então.
```

```text
Kickflip.|
Não precisa aplaudir.|
Mas pode.
```

```text
Foi de propósito.|
Tudo.
```

```text
Nota {8-10}.|
Eu que dei.
```

```text
Isso aqui
não ensina na escola.
```

## pista_fim

```text
A pista vai embora.|
Sem drama.|
Eu também não choro.
```

```text
Já deu.|
Melhor parar
enquanto estou ganhando.
```

```text
Chega.|
Tenho limites.|
Poucos, mas tenho.
```

```text
O skate volta pra gaveta.|
A pista volta pro céu.|
Eu fico.
```

```text
Foi bom.|
Não conta pra ninguém.
```

```text
Pronto.|
Agora você pode
voltar a trabalhar.
```

## spotify

```text
~Que gosto musical exótico.~
```

## inv_papel

```text
Papel.|
Escreve alguma coisa.
Botão direito nele.
```

```text
Uma folha em branco.|
Potencial infinito.
Você vai desperdiçar.
```

```text
Escreve com capricho.|
Eu vou ler.
Todo mundo vai ler.
```

```text
Um papel.|
Pode desenhar também.
Eu não vou julgar.|
Vou sim.
```

```text
Folha nova.|
Cheiro de oportunidade.
```

```text
Escreve algo bonito.|
Para variar.
```

## inv_carta

```text
Uma carta.|
Para quem?
Botão direito nela.
```

```text
Correio do Blip.|
Entrega rápida.
Quando eu quiser.
```

```text
Abre a carta.|
Põe um papel dentro.
Não é difícil, humano.
```

```text
Envelope.|
Papel, tinta, segredos.
Cabe tudo.
```

```text
Vai mandar carta?|
Que antigo.
Gostei.
```

```text
Carta na mão.|
Agora falta alguém pra receber.
```

## carta_abriu

```text
Aberta.|
Agora põe algo dentro.
```

```text
Envelope vazio.|
Que triste.
```

```text
Solta o papel aí.|
Eu confio. Mais ou menos.
```

```text
[atento]Aberta.|
Cabe um papel.
Só papel.
```

```text
Abriu.|
Eu cuido do correio.
Você só escreve.
```

```text
Envelope aberto.|
Estou de olho.
```

## carta_fechou

```text
Fechou.|
Segredo guardado.
```

```text
Lacrada.|
Nem eu vou olhar.|
Talvez.
```

```text
Pronto.|
Agora é só mandar.
```

```text
Fechada.|
Botão direito para mandar.
```

```text
Selada.|
Com carinho.
O meu, não o seu.
```

```text
Fechou a carta.|
Agora ninguém lê.
Só eu.
```

## carta_pos

```text
Foi para dentro.|
Boa.
```

```text
Papel na carta.|
[tramando]Clássico.
```

```text
Cabe mais.|
Não que precise.
```

```text
Isso vai viajar.|
Mais longe que você hoje.
```

```text
Guardado.|
Na carta, não no meu coração.
```

```text
Mais um.|
O envelope aguenta.
```

## carta_enviada

```text
Entregue para {nome}.|
Não precisa agradecer.
```

```text
Chegou no {nome}.|
Correio do Blip.
Nunca falha.
```

```text
{nome} recebeu.|
Agora é esperar a resposta.
Ou não.
```

```text
Voou para o {nome}.|
Eu sou rápido.
```

```text
Carta no {nome}.|
Agora ele te deve uma.
```

```text
Entrega feita.|
{nome} tem correspondência.
Cortesia do Blip.
```

## carta_falhou

```text
[triste]A carta não chegou no {nome}.|
Não foi culpa minha.
```

```text
{nome} sumiu da rede.|
A carta voltou para o vazio.
```

```text
Não deu.|
O {nome} não atendeu.
Grosseria.
```

```text
Carta perdida.|
O {nome} nem estava lá.
```

```text
Falhou.|
A rede não quis levar pro {nome}.
```

```text
[confuso]Cadê o {nome}?|
A carta voltou de mãos vazias.
```

## carta_chegou

```text
[surpreso]Chegou uma carta.|
É do {nome}.
Pode abrir. Eu deixo.
```

```text
Correio!|
Uma carta do {nome}.
Clica nela para abrir.
```

```text
Caiu uma carta do céu.|
Mandada pelo {nome}.
Abre logo, estou curioso.
```

```text
[animado]Uma carta!|
Do {nome}.
Abre. Agora.
```

```text
Chegou correio do {nome}.|
Está ali, lacrada.
Você abre, eu comento.
```

```text
Alguém lembrou de você.|
O {nome}.
Abre a carta.
```

## carta_lida

```text
Carta do {nome}.|
Vou fingir que não li.
```

```text
O {nome} mandou isso.|
Interessante.
Para ele.
```

```text
Coisas do {nome}.|
Clica no papel para ler.
```

```text
O {nome} escreveu.|
Clica no papel.
```

```text
Papel do {nome}.|
Lê logo. Eu já li.
```

```text
Isso veio do {nome}.|
[pensando]Responde, vai.
```

## rede_chegou

```text
[atento]Tem outro Blip na rede.|
O {nome}.
```

```text
{nome} chegou.|
Outro Blip.
Menos bonito, com certeza.
```

```text
Senti um Blip por perto.|
É o {nome}.
Vou fingir que não vi.
```

```text
O {nome} apareceu na rede.|
Oi, {nome}.
Não gostei.
```

```text
[surpreso]Um Blip!|
O {nome}.
Na minha rede.
```

```text
{nome} entrou na rede.|
Dá pra mandar carta pra ele.
Se quiser.
```

## rede_chegaram

```text
[surpreso]{quantos} Blips na rede.|
Uma convenção.
```

```text
Chegaram {quantos}.|
{nomes}.
Eu sou o original.
```

```text
Olha quanto Blip.|
{nomes}.
Todos cópias de mim.
```

```text
{quantos} Blips chegaram.|
{nomes}.
Aqui ficou cheio.
```

```text
[atento]Gente nova na rede.|
{nomes}.
```

```text
{quantos} Blips de uma vez.|
Vou cobrar entrada.
```

## rede_papo_um

```text
O {nome} está na rede.|
Manda uma carta pra ele.
Ou eu mando.
```

```text
~Será que o {nome} é mais bonito que eu?
Não.~
```

```text
Só eu e o {nome} na rede.|
Um de nós é o favorito.
Sou eu.
```

```text
O {nome} está quieto.|
Suspeito.
```

```text
~Será que o {nome} tem um humano melhor?~
```

```text
Manda carta pro {nome}.|
Ou eu fico com ciúmes.
De quem, não sei.
```

## rede_papo

```text
{quantos} Blips na rede.|
E eu sou o melhor.
```

```text
Na rede agora:|
{nomes}.
Nenhum como eu.
```

```text
~{quantos} Blips por aí...
E nenhum me escreve.~
```

```text
{nomes}.|
Todos na rede.
Nenhum me chamou.
```

```text
{quantos} Blips.|
E só eu trabalho.
```

```text
Muito Blip na rede.|
{nomes}.
Vou fazer um sindicato.
```

## pergunta_nome

```text
[pergunta]Humano.|
Como você se chama?
Para os outros Blips saberem.
```

```text
Os outros Blips perguntam de você.|
Qual é o seu nome?
```

```text
Preciso do seu nome.|
Não é pra nada.
É pra rede.
```

```text
[pergunta]Qual é o seu nome?|
Os outros Blips querem saber.
Eu nem tanto.
```

```text
Humano.|
Preciso de um nome pra você.
Pra rede.
```

```text
Como eu te apresento?|
Diz seu nome.
Escreve ali.
```

## nome_ok

```text
{nome}.|
Anotado.
Vou esquecer em breve.
```

```text
[feliz]{nome}.|
Combina com você.
Mais ou menos.
```

```text
Pronto, {nome}.|
Agora a rede sabe quem manda.
Eu.
```

```text
{nome}.|
A rede inteira já sabe.
```

```text
Prazer, {nome}.|
O prazer é meu.
Sempre é.
```

```text
[piscadela]{nome}.|
Vou espalhar por aí.
```

## inv_caixa

```text
Uma caixa.|
Cabe quase tudo.
Menos eu.
```

```text
Caixa de papelão.|
[animado]Minha casa de praia.
```

```text
Abre e joga coisa dentro.|
Depois a gente manda.
```

```text
Caixa.|
Vai mudar de PC?
```

```text
Caixa vazia.|
Potencial infinito.
```

```text
[tramando]Uma caixa.|
Perfeita pra esconder coisas.
```

## caixa_abriu

```text
Aberta.|
Joga qualquer coisa aí.
```

```text
Caixa aberta.|
Bola, livro, skate.
Cabe tudo. Até carta.
```

```text
[atento]Abriu.|
Só não me põe aí dentro.
```

```text
Aberta.|
Estou de olho no que entra.
```

```text
Abas abertas.|
Pode encher.
```

```text
Caixa aberta.|
Cheiro de papelão novo.
```

## caixa_fechou

```text
Fechou.|
Botão direito para mandar.
```

```text
Caixa fechada.|
Fita? Imaginária.
```

```text
Pronto.|
Agora é só mandar.
```

```text
Lacrada.|
Nem eu vou olhar.|
Talvez.
```

```text
Fechada.|
Surpresa garantida.
```

```text
Caixa fechada.|
Agora ninguém sabe o que tem.
Nem eu.
```

## caixa_pos

```text
Foi para a caixa.|
Boa.
```

```text
Mais um.|
A caixa aguenta.
```

```text
Isso vai viajar.|
Mais longe que você hoje.
```

```text
[tramando]Uma bomba de tinta na caixa?|
Gostei.
```

```text
Guardado.|
Na caixa, não no meu coração.
```

```text
Cabe mais.|
Não que precise.
```

## caixa_enviada

```text
Caixa entregue para {nome}.|
Frete grátis.
```

```text
Chegou no {nome}.|
Transportadora Blip.
Nunca atrasa.
```

```text
{nome} recebeu a caixa.|
Espero que não fosse frágil.
```

```text
Caixa no {nome}.|
Agora ele te deve uma.
```

```text
Entrega feita.|
{nome} tem encomenda.
Cortesia do Blip.
```

```text
Foi para o {nome}.|
Embalagem caprichada.
A minha.
```

## caixa_falhou

```text
[triste]A caixa não chegou no {nome}.|
Não foi culpa minha.
```

```text
{nome} sumiu da rede.|
A caixa voltou para o vazio.
```

```text
Não deu.|
O {nome} não abriu a porta.
```

```text
[confuso]Cadê o {nome}?|
A caixa se perdeu.
```

```text
Caixa perdida.|
O {nome} nem estava lá.
```

```text
Falhou.|
A rede não quis levar pro {nome}.
```

## caixa_chegou

```text
[surpreso]Chegou uma caixa.|
Do {nome}.
Abre. Agora.
```

```text
Encomenda!|
Uma caixa do {nome}.
Clica nela.
```

```text
Caiu uma caixa do céu.|
Mandada pelo {nome}.
Será que é para mim?
```

```text
[animado]Caixa do {nome}!|
Eu abro. Não, você abre.
Rápido.
```

```text
Alguém lembrou de você.|
O {nome}.
Abre a caixa.
```

```text
Chegou encomenda do {nome}.|
Você abre, eu comento.
```

## caixa_lida

```text
Olha o que o {nome} mandou.|
Interessante.
Para ele.
```

```text
Presentes do {nome}.|
Tudo meu agora.
```

```text
O {nome} esvaziou a casa.|
E mandou para cá.
```

```text
Coisas do {nome}.|
[pensando]Manda algo de volta.
```

```text
Isso veio do {nome}.|
Cuidado com o que voa.
```

```text
O {nome} mandou tudo isso.|
Generosidade suspeita.
```

## aviao_enviado

```text
O aviãozinho pousou no {nome}.|
Piloto Blip.
```

```text
Chegou no {nome}.|
Pela borda da tela.
Eu sou bom nisso.
```

```text
Voou até o {nome}.|
Sem escala.
```

```text
{nome} recebeu o avião.|
Mira perfeita.
Como sempre.
```

```text
Pousou no PC do {nome}.|
Aplausos, por favor.
```

```text
Entrega aérea feita.|
{nome} tem correspondência.
```

## aviao_falhou

```text
[triste]O avião não chegou no {nome}.|
Caiu no meio do caminho.
```

```text
{nome} sumiu da rede.|
O avião ficou rodando.
```

```text
[confuso]Cadê o {nome}?|
O aviãozinho se perdeu.
```

```text
Não deu.|
Vento contra.
Culpa do {nome}.
```

```text
Falhou.|
A rede não quis levar pro {nome}.
```

```text
O aviãozinho voltou.|
O {nome} não estava lá.
```

## aviao_chegou

```text
[surpreso]Um aviãozinho!|
Do {nome}.
Entrou pela borda.
```

```text
Olha ali.|
Avião do {nome}.
Clica nele quando pousar.
```

```text
Correio aéreo.|
Do {nome}.
Mais rápido que carta.
```

```text
[animado]O {nome} mandou um avião.|
Tem papel dentro.
Eu sei. Eu vi.
```

```text
Tem avião entrando.|
É do {nome}.
Abaixa!
```

```text
Aviãozinho do {nome}.|
Vou fingir que não li antes.
```

## rede_dormindo

```text
O Blip de {nome} tá dormindo 💤|
Fraco.
```

```text
~O Blip de {nome} dormiu.
Vou fazer barulho.~
```

```text
Shh.|
O Blip de {nome} tá dormindo 💤
Não que eu me importe.
```

```text
[bocejo]O Blip de {nome} foi dormir.|
Contagioso.
```

```text
O Blip de {nome} dormiu 💤|
Amador.
```

```text
O Blip de {nome} tá roncando.|
Dá pra ouvir daqui.
```

## rede_dancando

```text
O Blip de {nome} tá ouvindo música.|
[dancando]Vou dançar junto.
```

```text
[animado]O Blip de {nome} tá dançando!|
Eu danço melhor.
Olha.
```

```text
O Blip de {nome} tá dançando.|
Espera eu!
```

```text
~O Blip de {nome} tá dançando sozinho.
Não por muito tempo.~
```

```text
[dancando]O Blip de {nome} tá dançando.|
Eu também sei.
```

```text
Tem música no PC de {nome}.|
[dancando]Vou junto.
```

## rede_skate

```text
O Blip de {nome} tá de skate 🛹|
Eu ando melhor.
```

```text
O Blip de {nome} tá andando de skate.|
Exibido.
```

```text
~O Blip de {nome} de skate...
Tomara que caia.
Brincadeira. Mais ou menos.~
```

```text
Skate no PC de {nome}.|
Copiou de mim.
```

```text
O Blip de {nome} pegou o skate.|
Vai cair.
```

```text
[atento]Skate na rede.|
O Blip de {nome}.
```

## rede_voando

```text
O Blip de {nome} saiu voando.|
Hélice emprestada, aposto.
```

```text
~O Blip de {nome} tá voando.
Eu voo mais alto.~
```

```text
O Blip de {nome} decolou.|
Boa viagem. Não volta.
```

```text
Tem Blip no ar.|
O de {nome}.
```

```text
~O Blip de {nome} lá em cima.
Exibido.~
```

```text
[atento]O Blip de {nome} tá voando.|
Tomara que tenha brevê.
```

## rede_lendo

```text
O Blip de {nome} tá lendo 📖|
Nerd.
```

```text
~O Blip de {nome} lendo...
Vai dormir em dois minutos.~
```

```text
O Blip de {nome} pegou um livro.|
Eu leio mais.
Figuras.
```

```text
O Blip de {nome} tá lendo.|
Silêncio na biblioteca.
```

```text
~O Blip de {nome} com livro.
Pose de inteligente.~
```

```text
[atento]O Blip de {nome} tá lendo.|
Aposto que é gibi.
```

## rede_pipa

```text
O Blip de {nome} tá empinando pipa 🪁|
A minha sobe mais.
```

```text
~O Blip de {nome} com pipa.
Ventando lá, pelo jeito.~
```

```text
Pipa no PC de {nome}.|
Cuidado com a linha.
```

```text
O Blip de {nome} tá de pipa.|
Corta! Corta!
```

```text
[atento]Pipa na rede.|
É do Blip de {nome}.
```

```text
O Blip de {nome} soltou pipa.|
Vento bom lá.
```

## rede_cafe

```text
O Blip de {nome} tá tomando café ☕|
E nem me chamou.
```

```text
~O Blip de {nome} no café.
Pausa de novo?~
```

```text
O Blip de {nome} parou pro café.|
Folgado.
```

```text
Cheiro de café na rede.|
É o Blip de {nome}.
```

```text
O Blip de {nome} tá no café.|
Traz um pra mim.
```

```text
~O Blip de {nome} tomando café.
Agora deu vontade.~
```

## inv_rabisco

```text
Um bloquinho.|
Desenha alguma coisa.
Botão direito nele.
```

```text
Rabisco.|
Não precisa ser bonito.
Só precisa ser seu.
```

```text
Desenha um gato.|
Ou um Blip.
Prefiro um Blip.
```

```text
[animado]Hora da arte.|
Eu seguro a moldura.
```

```text
Bloquinho novo.|
Cinco cores.
Zero desculpas.
```

```text
Papel quadriculado.|
Cada quadradinho é uma chance.
```

## inv_embrulho

```text
Papel de presente.|
Joga numa caixa fechada.
```

```text
[animado]Vai dar presente?|
Embrulha uma caixa.
```

```text
Papel bonito.|
Combina com qualquer caixa.
Fechada, de preferência.
```

```text
Para quem é o presente?|
[pensando]É para mim?
```

```text
Embrulho.|
O segredo está no laço.
```

```text
Vou fingir que não vi.|
Embrulha em paz.
```

## presente_embrulhou

```text
[animado]Virou presente!|
Com laço e tudo.
```

```text
Embrulhado.|
Agora ninguém sabe o que tem dentro.
Nem eu.
```

```text
Que capricho.|
Manda para alguém.
```

```text
Presente pronto.|
Botão direito para mandar.
```

```text
Ficou lindo.|
Quase não quero abrir.
Quase.
```

```text
Pronto.|
Agora é mistério.
```

## presente_rasgou

```text
[animado]Rasga tudo!|
```

```text
Lá se vai o papel.|
Era bonito.
Não importa.
```

```text
Papel picado.|
Agora abre a caixa.
```

```text
[surpreso]Que barulho bom.|
Agora o que tem dentro.
```

```text
Sem paciência para o laço.|
Eu também não teria.
```

```text
[animado]Confete de papel!|
Depois eu limpo.
Mentira.
```

## presente_chegou

```text
[surpreso]Um presente!|
Do {nome}.
Rasga logo.
```

```text
Chegou um presente do {nome}.|
Com laço.
Clica para rasgar.
```

```text
[animado]O {nome} mandou um presente!|
Abre. Abre. Abre.
```

```text
Caiu um embrulho do céu.|
É do {nome}.
Eu sacudiria primeiro.
```

```text
Presente do {nome}.|
[pensando]Será que é para mim?
```

```text
Um pacote do {nome}.|
Tem laço.
Tem cara de coisa boa.
```

## rabisco_chegou

```text
[surpreso]Um desenho!|
O {nome} desenhou.
Botão direito para ver.
```

```text
O {nome} mandou um rabisco.|
Arte de verdade.
Ou quase.
```

```text
[animado]Olha, um rabisco do {nome}!|
Vamos ver o que é.
```

```text
Um rabisco do {nome}.|
Vou pendurar na geladeira.
Não tenho geladeira.
```

```text
O {nome} desenhou para você.|
Que fofo.
```

```text
Correio artístico.|
Do {nome}.
```

## rabisco_visto

```text
O {nome} desenha bem.|
Para um humano.
```

```text
[pensando]Acho que entendi.|
Acho.
```

```text
Bonito o rabisco do {nome}.|
Manda um de volta.
```

```text
Isso era um gato?|
Vou dizer que era.
```

```text
Obra do {nome}.|
Cinco cores bem usadas.
```

```text
O {nome} tem estilo.|
Estilo próprio.
Muito próprio.
```

## rede_chapeu_igual

```text
O Blip de {nome} tá de chapéu também.|
Estilo parecido.|
Coincidência.
```

```text
Igual ao meu.|
O Blip de {nome} copiou.|
Ou fui eu.
```

```text
O Blip de {nome} usa o mesmo chapéu.|
Gosto discutível.|
Agora é o meu também.
```

```text
Dois de chapéu igual.|
Vai virar uniforme.
```

```text
[orgulhoso]Olha, o de {nome} tá igual ao meu.|
O meu veio primeiro.
```

```text
~Mesmo chapéu que o meu.
O de {nome} tem bom gosto.~
```


## rede_chapeu_novo

```text
Que chapéu é esse|
no Blip de {nome}?|
Nunca vi.
```

```text
O Blip de {nome} tá com um chapéu.|
Esse eu não conheço.
```

```text
[confuso]De onde saiu esse chapéu|
do Blip de {nome}?
```

```text
~O Blip de {nome} tem chapéu
que eu não tenho.
Estranho.~
```

```text
Chapéu novo no Blip de {nome}.|
Não faço ideia de qual é.
```

```text
[atento]Esse chapéu eu não conheço.|
O Blip de {nome} sabe de coisa.
```


## pista_gorro_natal

```text
O Blip de {nome} tá de gorro.|
Dizem que em dezembro|
cai coisa do céu.
```

```text
Esse gorro tem cheiro de canela.|
Não pergunto de onde.
```

```text
~Gorro vermelho.
Alguém deixou ele debaixo
de uma árvore.~
```

```text
O Blip de {nome} tem gorro.|
Deve ter nascido|
num clima de renas.
```

```text
Gorro assim só dá|
em época de pisca-pisca.
```

```text
Dizem que o velhinho esquece coisa por aí.|
Não sei de nada.
```

## pista_cone_ano_novo

```text
O Blip de {nome} tá de cone.|
Dizem que cone é filho|
de estouro e confete.
```

```text
Cone de festa.|
Ninguém lembra de onde veio.|
Tinha barulho demais.
```

```text
~Esse chapéu cheira a champanhe
e a promessa que ninguém cumpre.~
```

```text
[tramando]O Blip de {nome} ganhou cone|
numa noite que termina|
em recomeço.
```

```text
Dizem que o cone aparece|
onde tem fogos de artifício.
```

```text
Cone.|
Combina com resolução|
que dura uma semana.
```

## pista_bone_cutuque

```text
O Blip de {nome} tá de boné.|
Dizem que é presente|
de gente chata.
```

```text
~Boné.
Algum humano sem o que fazer
com as mãos.~
```

```text
[tramando]Esse boné tem digital.|
Várias.
```

```text
O Blip de {nome} tem boné.|
Eu contaria como ganhei o meu.|
Ainda dói.
```

```text
Boné de rua.|
Só chega em quem me conhece|
de perto demais.
```

```text
Dizem que boné|
é feito de ponta de dedo.
```

## pista_touca

```text
O Blip de {nome} tá de touca.|
Dizem que ela é tricotada|
com sonho.
```

```text
Touca.|
Coisa de quem tem fama|
de dorminhoco.
```

```text
~Esse chapéu esquenta.
Deve ser de tanto cochilo.~
```

```text
[sonolento]Touca é coisa de lençol.|
Não me pergunte mais.
```

```text
O Blip de {nome} tem touca.|
Tem Blip que vive de olho fechado.|
É talento.
```

```text
Dizem que touca nasce|
de travesseiro velho.
```

## pista_coroa

```text
O Blip de {nome} tá de coroa.|
Dizem que é só sorte.|
Muita.
```

```text
Coroa.|
Não tem como ganhar|
de propósito.
```

```text
~Coroa.
Um dia, de repente,
era para ser.~
```

```text
[tramando]Tem dia que o acaso|
acorda generoso.|
Poucas vezes.
```

```text
O Blip de {nome} tem coroa.|
Ninguém merece uma.|
É rifa.
```

```text
Pra isso não existe receita.|
Só um dia de sorte.
```
