# Análise crítica: visual, comportamento e falas do Blip

Feita em 2026-12-11 (depois de `da5342c`), só leitura, sem mudar código. Quatro frentes em
paralelo: arte e animação (com as imagens renderizadas pela `folha.py` em 64 px reais e em 5
fundos), comportamento (com 1 h simulada headless, semente fixa), falas e pesquisa externa
(desktop pets, Clippy, tecnologia calma, interrupções). Os números de comportamento citados
abaixo foram conferidos no código.

## Veredito

O Blip tem duas qualidades raras: o **conceito visual** (visor escuro com olhos-pílula, que
passa no teste do chefe e lê até em 36 px) e a **voz seca** da Bíblia. O que deixa ele cru é
outra coisa:

1. **Ele se mexe demais, e na hora errada.** A fala está domada pelo fôlego, mas o
   movimento não tem orçamento. O diretor lê "mouse parado" como "a pessoa está livre",
   quando no escritório isso quer dizer "a pessoa está digitando".
2. **Ele parece um sorteador de eventos, não alguém.** Muitas cenas e muitas caras, pouca
   continuidade, nada muda entre o dia 1 e o dia 30.
3. **Acabamento visual de protótipo.** Some no fundo claro, o idle é um seno eterno, o balão
   de vidro suja no branco e chapéus e adereços estão num estilo diferente do dele.
4. **Algumas falas soam como vigilância ou insulto.** No PC do trabalho, isso faz a pessoa
   desinstalar.

A pesquisa externa aponta na mesma direção. Quem durou (Neko, Bongo Cat) é discreto e leve.
Quem morreu (Clippy, Desktop Goose como companhia diária, BonziBuddy) interrompia, fiscalizava
ou passava desconfiança. O que puxa o olho é o **começo** de um movimento (Abrams & Christ,
2003). Por isso o problema do Blip não é ele estar vivo, e sim começar coisas demais.

---

## 1. Comportamento

| # | Achado | Gravidade | Ação |
|---|---|---|---|
| C1 | O diretor só usa `mouse_parado_s` (`comportamento.py:514`, `diretor.py` `MEXENDO_S/OLHANDO_S`) e ignora o teclado. Na simulação, ~70% dos atos e 10 de 12 falas saíram **com a pessoa digitando**. A fala sozinho tem o mesmo erro (`QUIETO_PRA_FALAR_S`, `comportamento.py:2255`). | Alta | **Mudar.** Criar o estado `foco` (teclado ativo nos últimos ~10 s): só micro discreto, sem balão e sem deslocamento. Atos e falas ficam para as pausas de verdade e para o momento em que a pessoa volta. |
| C2 | O voo próprio fica **fora do diretor e da cota**: a cada 100–240 s, "mesmo com o mouse mexendo" (`comportamento.py:66-67`, `_voo_passo` em `:1330`). Somado ao `PASSEIO_VOANDO` com peso 45 (o maior do catálogo) e ao `VOO_CURTO` nos micro, dá ~20 travessias de tela por hora (13% do tempo de hélice). Os testes desligam o voo, então isso nunca foi medido. | Alta | **Mudar.** Pôr o voo dentro da cota com peso ~10, tirar o voo dos micro e criar um teste de orçamento: ≤ 3 travessias/h no normal, ≤ 1/h no calmo. |
| C3 | "Calmo" quase não muda nada. O intervalo dos micro (6–20 s) não escala com a agitação e "Silenciar" só tira o balão. Não existe "me deixa em paz por 1 h". | Alta | **Mudar.** A agitação passa a controlar micro, deslocamento e voo. Criar **"Sossegar 1 h"** na bandeja e no clique direito. Calmo é o padrão nos primeiros dias, e ele ganha espaço conforme a pessoa interage. |
| C4 | As ocasiões comentam o programa 6 s depois de ele entrar na frente (`ocasioes.py:66`). Abriu o Word, ele pega a lupa: justo quando a pessoa começa a trabalhar. | Alta | **Mudar.** Comentar só numa pausa, no máximo ~1 por hora. Parte das ocasiões vira só gesto, sem balão. |
| C5 | O estado que vai pela rede ("o Blip de Ana tá dormindo") funciona como sensor de presença para o colega e para o chefe. | Alta | **Mudar.** Não mandar o "dormindo"; partilhar estado vira opção separada, desligada. |
| C6 | O atualizador procura no GitHub sozinho, ligado por padrão, o que fere "nada sai do PC sem ligar" (§2). | Média | Pedir na primeira abertura; na Steam, cortar. |
| C7 | Cenas chamativas sem a pessoa pedir: a **pista de skate** cai do céu até 3×/h e ele usa "celular" (fere a Bíblia), **caçar o cursor** com o cursor parado (comum com a mão no teclado), **outro monitor** (~40 s cruzando a tela). | Média | **Pista: remover do sorteio**, só quando a pessoa entrega o skate. Caçar o cursor e outro monitor: só com ociosidade real, e outro monitor no máximo 1×/dia. |
| C8 | Sem intenção nem continuidade: um micro a cada ~14 s tirado de 9 opções. Ignorar ou fazer carinho não muda nada amanhã. A `Memoria` só conta. | Média | **Melhorar.** Usar **blocos de humor de 10–20 min** (lendo, cochilando, curioso, arrumando) com micro coerentes dentro de cada um. Guardar o **afeto** (quanto ele chega perto, a cara ao reencontrar). Seguir o **ritmo da pessoa** ("voltou do almoço"). |
| C9 | Progressão rasa: os 10 itens já vêm no dia 1, há 4 segredos e a coroa tem chance de 1/1000 por dia (`segredos.py:14`, ~2,7 anos). | Média | Soltar itens por dias de convivência e pausas feitas junto; coroa em ~1/60. Correio, rabisco e aviãozinho em LAN: **congelar** até existirem os amigos da Steam. |
| C10 | A primeira abertura pergunta privacidade mas não **quanto ele se mexe**, nem mostra o Ctrl+Alt+B. | Média | Três escolhas visuais (Discreto / Normal / Animado), o atalho e "clique nele para acalmar". |
| C11 | Clicar no meio de uma cena só segura o próximo ato por 10 s (`CLIQUE_SEGURA_S`). | Baixa | O clique numa cena vale como "agora não" e espaça os atos uns 10 min. |

**Manter:** o clique que atravessa o transparente, o `recolhimento` (reunião) com "Sobreviveu?",
o `folego` (que é o modelo a copiar para o movimento), o sono ciente do teclado, a rotina do
dia uma vez por dia, "arrumar a bagunça" (passa intenção e cuidado) e a lógica pura, que
deixa simular 1 h em segundos.

## 2. Visual e animação

| # | Achado | Gravidade | Ação |
|---|---|---|---|
| V1 | **A silhueta some.** O aro claro (`corpo.py:19`) não tem contorno: no branco ou no claro do Win11 sobra "um retângulo preto com olhos", que lê como widget. No escuro, as antenas, as mãos e os pés cinza (`corpo.py:20,23`) somem. | Alta | **Melhorar.** Contorno externo escuro de ~1 px a 64 px em tudo, aro em dois tons e membros mais claros. |
| V2 | **26 caras, muitas iguais a 64 px.** Grupos que não se distinguem: entediado/sonolento/indisposto; surpreso/pego/animado/brilho/encantado; orgulhoso/recusando; atento ≈ normal. Triste lê como bravo invertido. | Alta | **Mudar.** Ficar com 10–12 humores que diferem por **forma** (olho, antenas, compressão da cabeça), não por décimos. Testar a 48 px. |
| V3 | **Idle mecânico.** Respiração em seno puro de 1,9 s, antenas em seno ±5° e LED pulsando, para sempre (`animacao.py:353-375, 461`). A periferia capta a luz pulsando e a periodicidade exata denuncia o "programa". | Alta | **Melhorar.** Respiração assimétrica com pausa e período sorteado (~1 px), **LED fixo em repouso**, antenas só por inércia. De quebra, menos quadros parado (regra 5). |
| V4 | **Balão de vidro** (`VIDRO_ALFA 0.72`, `balao.py:37`): no fundo claro vira cinza lamacento, com o texto da janela de trás aparecendo; o pensamento em itálico cinza tem pouco contraste. Parece tooltip de 2010. | Alta | **Mudar.** Balão opaco e liso, variante clara automática no tema claro, contraste ≥ 4,5:1, sombra curta. O movimento do balão (pop, fade das letras, atraso elástico) é ótimo: manter. |
| V5 | **Dois estilos de arte.** Ele é flat e sem contorno; chapéus são "adesivos" com degradê, brilho e contorno grosso; adereços têm linha fina que o antialias borra. Lado a lado, a coroa parece de outro jogo. | Média | **Mudar.** Guia de estilo de uma página (um peso de contorno, um modelo de luz, uma paleta-mãe) aplicado a tudo. |
| V6 | **Mãos** são bolinhas cinza de ~7 px: parecem rodinhas, no aceno viram um ponto solto atravessando o visor, a caneca fica ao lado da mão. | Média | Mão maior, clara, com contorno, encostando no objeto. Aceno com arco largo, antecipação e cara feliz. |
| V7 | **Pulo e passo sem princípios de animação.** Pulo = `sin(h·π)` sem agachar nem esticar nem achatar; passo = `abs(sin)` uniforme. O squash existe no rosto, mas não no corpo. | Média | Antecipação (~80 ms), esticar na subida, achatar no pouso com mola, passo com contato. |
| V8 | **ERRO** com X vermelho e LED vermelho piscando a 4 Hz (`corpo.py:212`, `animacao.py:452`) diz "seu PC quebrou" para quem vê a tela compartilhada. O **boné com X vermelho** lê como botão de fechar ou alerta. **Dança com LED arco-íris** (`animacao.py:336`) é o efeito mais chamativo do app. | Média | **Mudar.** Tonto vira olhos em espiral ou assimétricos na cor dele; tirar o X do boné; dança com brilho na cor própria. |
| V9 | Sem sombra de contato: ele flutua sobre a barra. | Média | Elipse sutil (alfa ~0,15) que encolhe no pulo. |
| V10 | Adereços: a bola com faixa branca parece placa de "proibido"; a lupa some no escuro; o fio do balão e o vapor somem no branco; a bola tem ~8 px. | Média | Redesenhar dentro do guia (V5). |
| V11 | O rubor parece boca; fonte de 6,5 pt no inventário; "SKATE" escrito em 3 px na caixa (ilegível e string no desenho, fere a regra 4). | Baixa | Rubor mais alto e para os lados; fonte de 8 pt ou mais; trocar o texto por ícone. |

**Manter:** visor com olhos-pílula e **sem boca**, troca de humor escondida na piscada com
molas, piscar com intervalo sorteado e piscada dupla rara, antenas com inércia, o movimento do
balão, o sono discreto, chapéus como peças (só precisam entrar no estilo), coordenadas
fracionárias e a paleta curta cinza-azulado + ciano.

Imagens: `fundos_1x.png`/`fundos_2x.png` (5 fundos), `caras.png`, `balao_claro_2x.png`,
`props2x_a.png`, `cr_ACENAR.png`, `cr_CAFE.png` no scratchpad da sessão (temporário).

## 3. Falas

| # | Achado | Gravidade | Ação |
|---|---|---|---|
| F1 | **Falas de vigilância**, que ferem §2 e §1.3: `app_editor` "Essa vírgula." / "Apaga essa frase."; `app_navegador` "Esse site de novo?\| Eu tô anotando." / "{12-47} abas."; `copiou_muito` "Eu vi. Vou contar pra todo mundo." / "Eu tenho a lista."; `app_chat` "Eu leio depois."; `app_gerenciador` "Eu vigio você."; `app_planilha` "Tem um erro ali."; `voo` "Vi suas pastas."; `carta_lida` "Eu já li." | Alta | **Mudar.** Ele pode imaginar, perguntar ou fingir que não liga, nunca constatar ("Revisando.\| Não li nada.\| Mas a vírgula sabe o que fez."). Criar um teste de palavras proibidas (vi, li, leio, anotei, vigio, lista, número sobre o conteúdo). |
| F2 | **Zoa quem a pessoa é:** `app_terminal` "Será que ele sabe ler?", `atualizou` "Você continua igual.", `atualizacao_nada` "Diferente de você.", `balao_estourou` "Nada dura com você.", `rotina_noite` "Mentiroso."; cobrança de produtividade em `app_navegador` "Isso é trabalho ou é fuga?". | Alta | **Remover.** |
| F3 | **Bugs de coerência (4.1):** a 1ª fala de `app_editor` é de `tinta_quase`; `papo` serve a clique **e** a fala espontânea ("Ah, é você. Quer alguma coisa?" sem ninguém clicar); hora falsa (`rotina_tarde` "Três da tarde." até 17h, `rotina_madrugada` sorteia "{2-4} da manhã"); `easter` com cara `comemorando` e texto bravo; frases duplicadas entre `atualizacao_saindo` e `atualizacao_subindo`; regras de vento que se contradizem na pipa. | Alta | Corrigir. Separar `papo_clique` e `papo_sozinho`, usar a hora real como variável. |
| F4 | **Repetição:** cada `app_*` pode sair a cada 25 min com só 6–7 falas, então cada fala sai 2–3×/dia. Muletas no arquivo: "Nota {x}" 16×, "humano" 11×, "anotado" 10×, "Caiu do céu" 9× (e idêntica em 4 chapéus), "Robôs têm sentimentos" 6×, ~14 piadas de careca. A memória anti-repetição é global (16 ids). | Alta | Levar os `app_*` a 15–20 falas ou trocar parte por gesto mudo, com no máximo 2–3 usos por bordão. Memória anti-repetição por gatilho e por dia. |
| F5 | **Voz de tutorial** no correio ("Botão direito para mandar.", "Clica no papel para ler."), gíria datada ("Sextou", "Deu ruim", "Só que não", "humano insolente") e emoji nas falas de rede. | Média | Instrução vira dica (tooltip) ou fala de 1ª vez; cortar gíria e emoji. |
| F6 | **Gênero:** "o {nome}" vira "no Ana"; "ele" para o usuário nos pensamentos; `{nome}` às vezes é o Blip, às vezes o dono. | Média | Usar "{nome}" sem artigo, "você" ou "o humano". |
| F7 | **Quase nenhum calor.** É só deboche. A pessoa quase nunca é chamada pelo nome, não há callbacks, e o "cachorro" (desejo recorrente) não vira arco. | Média | Camada RARA de apego, sempre desmentido ("Quando você desliga,\| fica escuro aqui.\| Só comentando."). Reencontro depois de dias fora, sem cobrar. ~1 em 10 falas com afeto. |
| F8 | Tradução: "Sextou", "vácuo", "cerol/Corta!", "gibi", "Nova pasta (7)"... | Média | Recriar por gatilho em inglês e anotar a *intenção* de cada gatilho para quem traduzir. |
| F9 | Textos de UI: "na rede" ≠ "na rede local"; "Silenciar" com dois rótulos; a opção do Spotify sem dica de privacidade; e a única fala do `spotify` julga o gosto da pessoa. | Baixa | Alinhar os rótulos, pôr a dica e dar 6 ou mais pensamentos neutros ao Spotify. |

**Manter como régua da voz:** "Caí de pé.\| Eu não tenho pé.\| Caí de mim.",
"Arremessado.\| Humilhado.\| Ileso.", "Essa hora só tem você, eu e o cooler.\| O cooler é o
mais legal.", "Não tenho emoções.\| Tenho opiniões. É pior.", "Ninguém assina?\| Tá.\| Eu
assino.", "Bocejei.\| Por solidariedade.", o `carinho` inteiro e a escada `insistente` →
`easter`.

## 4. Princípios externos que viram regra

1. **Interromper é o pecado, não ter cara** (Clippy: "disruptive mediator", Microsoft
   Research; Alan Cooper). O Blip enfeita o canto, não ajuda nem fiscaliza.
2. **Atenção mínima, na periferia** (Weiser & Brown; Amber Case). Parado ou quase parado é o
   normal, e cena é exceção.
3. **O começo do movimento é o que puxa o olho** (Abrams & Christ 2003). Espaçar os começos,
   entrar com ease-in, preferir lento e contínuo.
4. **Hora de interromper**: em pausa entre subtarefas custa menos (Iqbal, Bailey & Horvitz).
   Esta é a base do C1.
5. **Calar tem que ser óbvio** (Desktop Goose: o assunto número 1 dos comentários é como
   fazer parar).
6. **Leveza vende** (Bongo Cat: "minimal impact"; Shimeji e Desktop Mate punidos por peso).
7. **A vida vem de variação pequena e de um estado interno** (Perlin/Improv; a Elizabeth de
   BioShock Infinite com coisas para fazer no tempo livre; Tamagotchi pelo comportamento, não
   pelo gráfico).
8. **Fala certa no contexto > muitas falas** (Valve, dynamic dialog; Hades: o jogo "presta
   atenção").
9. **Recompensa sem cobrança**: o drop do Bongo Cat pausa se você não pega; nunca culpa estilo
   Tamagotchi.
10. **Conteúdo para a semana 1, o mês 1 e o mês 3** (Rusty's Retirement e VPet: a queixa é
    "acaba").
11. **Confiança** (BonziBuddy): na loja, dizer "não lê títulos nem texto, rede desligada".

Fontes nas notas da pesquisa: microsoft.com/en-us/research/?p=701935,
spectrum.ieee.org/calm-tech, pubmed.ncbi.nlm.nih.gov/12930472,
erichorvitz.com/CHI_2007_Iqbal_Horvitz.pdf, samperson.itch.io/desktop-goose/comments,
mrl.cs.nyu.edu/~perlin/improv-paper, gdcvault.com/play/1015528, insider-gaming.com/what-is-bongo-cat,
gamedeveloper.com (Animal Crossing GDC), howtogeek.com (BonziBuddy).

## 5. Ordem sugerida

1. **Orçamento de movimento + estado `foco`** (C1, C2, C3, C4): é o que mais pesa em "não
   atrapalhar".
2. **Falas de vigilância e insulto, e bugs de coerência** (F1–F3): barato e fecha um risco.
3. **Primeira impressão visual**: contorno, balão opaco com variante clara e idle sem LED
   pulsando (V1, V3, V4).
4. **Cortar caras e tirar o vermelho e o arco-íris** (V2, V8).
5. **Personagem com continuidade**: blocos de humor, afeto guardado, progressão por convivência
   (C8, C9, F7).
6. **Guia de estilo único** e mãos, adereços, squash (V5–V7, V9, V10).
7. Correio/LAN congelado; pista de skate fora do sorteio (C7, C9).
