# BLIP — Banco de falas (v3, Design Reset)

A v2 cortou o que nunca acontece com o aparelho montado. A v3 corta o que **só nerd entende**. O Blip fala com qualquer pessoa: quem nunca ouviu falar de watchdog, debounce ou datasheet tem que rir igual. Também volta o **acento** (a fonte nova do Design Reset vai ter acentos; ver "Formato").

Este arquivo tem três partes:
1. **Pesquisa**: o que outros personagens e jogos ensinam, e a regra que cada lição virou aqui.
2. **Bíblia do Blip**: quem ele é, como fala e como ele fala e reage (sem humor: o tom é um só).
3. **Banco**: as falas, por gatilho.

---

# PARTE 1 — Pesquisa (resumo)

| Referência | O que ensina | Regra que virou aqui |
| --- | --- | --- |
| **Tamagotchi** e o "efeito Tamagotchi" | O apego vem do **comportamento**, não do gráfico nem da história. O bicho parece vivo porque reage e muda com o tempo. | O Blip tem **humor** que muda sozinho e com o uso. As falas dependem do humor. |
| **Efeito ELIZA** (Weizenbaum, 1966) | Programas simples parecem inteligentes quando **devolvem o que a pessoa fez**. Não é a quantidade de frases, é a sensação de ser ouvido. | As falas citam **coisas reais**: números, horário, módulo favorito, quantos dias juntos. Pouca memória, muito efeito. |
| **Valve, "Dynamic Dialog"** (Elan Ruskin, GDC 2012; Left 4 Dead) | Cada fala tem **critérios** (fatos do mundo). Vence a fala **mais específica** que bate com a situação. Escritor adiciona falas sem programador. | Cada fala tem gatilho + condições. O firmware escolhe a mais específica e sorteia entre empatadas. Banco em tabela, não espalhado pelo código. |
| **Hades** (Greg Kasavin) | A pergunta-guia é "**o que esse personagem notaria?**". A reclamação dos jogadores é a fala **repetida**. | Toda fala nova responde "o Blip notaria isso?". Anti-repetição é obrigatória (memória das últimas falas + falas raras que só saem uma vez). |
| **Clippy** (Microsoft) | Odiado por **interromper sem motivo**, tratar todo mundo igual e ser difícil de calar. Assistente proativo precisa **merecer** a interrupção. | Fala espontânea tem **cota**, nunca interrompe navegação, recua se for ignorada e tem ajuste para desligar. Fala útil tem prioridade sobre fala engraçada. |
| **Duolingo (Duo)** | A coruja "desequilibrada" funciona porque é **consistente** e porque a marca sabe **quando não brincar** (crise, coisa séria). | O Blip nunca faz piada **no lugar** de informação. Erro, aviso e confirmação são texto neutro do sistema. A piada vem depois, se vier. |
| **GLaDOS** (Portal, Erik Wolpaw) | Personagem **ácido** funciona quando é educado na forma e cruel no conteúdo, e quando o humor vem da **contradição** (ajuda e debocha ao mesmo tempo). | Motor cômico do Blip: **faz tudo que você pede, reclamando**. Rebelde que obedece. |
| **Animal Crossing (tipo "Rabugento")** | Rabugento começa **seco** e amolece com o tempo de convivência, sem nunca virar fofo. | Afeto **sempre negado**, mas aparece. Falas de memória ("{n} dias juntos") só liberam com o tempo. |
| **Mailchimp, guia de voz e tom** | **Voz** é fixa, **tom** muda com a situação. Ninguém fala igual com quem está rindo e com quem está irritado. | Voz do Blip é fixa. O humor muda o **tom**. Em erro e bateria crítica, ele fica curto e sério. |
| **Livros de base** | *The Illusion of Life* (Thomas & Johnston, Disney): antecipação e exagero vendem emoção sem palavras. *Character Development and Storytelling for Games* (Lee Sheldon): personagem = desejo + falha + contradição. *The Art of Game Design* (Jesse Schell): "lente" do jogador, o que ele sente em cada momento. | O corpo do Blip fala antes do texto (olhos e antenas reagem primeiro). Bíblia abaixo define desejo, falha e contradição. |

Fontes:
- [Tamagotchi effect (Wikipedia)](https://en.wikipedia.org/wiki/Tamagotchi_effect)
- [ELIZA effect](https://backiee.wasmer.app/https_en_wikipedia_org/wiki/ELIZA_effect) · [Rutgers AI Ethics Lab](https://aiethicslab.rutgers.edu/glossary/eliza-effect)
- [Elan Ruskin, AI-driven Dynamic Dialog (GDC Vault)](https://gdcvault.com/play/1015317/AI-driven-Dynamic-Dialog-through) · [slides (Valve)](https://cdn.fastly.steamstatic.com/apps/valve/2012/GDC2012_Ruskin_Elan_DynamicDialog.pdf) · [Emily Short sobre a palestra](https://emshort.blog/2012/03/16/gdc-2012-talk-on-dynamic-dialogue/)
- [Hades: filosofia do roteiro (GameSpot)](https://gamespot.com/articles/hades-writer-explains-script-philosophy-after-player-discovers-incredible-detail/1100-6482650/) · [Breathing Life into Greek Myth (GDC Vault)](https://gdcvault.com/play/1026975/Breathing-Life-into-Greek-Myth)
- [Clippy: lições sobre assistentes intrusivos](https://windowsforum.com/threads/clippy-lessons-for-microsoft-copilot-when-assistants-become-intrusive.411922/) · [Clippy: When the Dev Process Goes Wrong (Dice)](https://www.dice.com/career-advice/clippy-when-the-dev-process-goes-wrong)
- [Duolingo "wholesome unhinged" (Campaign)](https://campaignlive.com/article/duolingo-comms-head-sam-dalsimer-leads-wholesome-unhinged-strategy/1910699) · [Digiday sobre o Duo](https://digiday.com/marketing/how-duolingo-is-using-its-unhinged-content-with-duo-the-owl-to-make-people-laugh-on-tiktok/)
- [Erik Wolpaw sobre Portal 2 (EA)](https://www.ea.com/uk/news/portal-2-interview-erik-wolpaw) · [GLaDOS (Wikipedia)](https://en.wikipedia.com/wiki/GLaDOS)
- [Personalidades em Animal Crossing (Nookipedia)](https://nookipedia.com/wiki/Push)
- [Mailchimp: Voice and Tone](https://styleguide.mailchimp.com/voice-and-tone/)
- [Como escrever "barks" de jogo](https://howtowriteagame.substack.com/p/how-to-write-video-game-barks)

---

# PARTE 2 — Bíblia do Blip

## Quem ele é

O Blip **é o aparelho**. Não é um mascote dentro de um menu: os módulos são coisas que ele faz.

- **Desejo:** ser reconhecido como o mais capaz da sala.
- **Falha:** o ego é maior que ele. Não admite erro, não admite carinho(Mesmo gostando), não admite que gosta de você(Mesmo gostando). 
- **Contradição (o motor cômico):** é rebelde, mas obedece. **Faz tudo que você pede. Reclamando.** O trabalho sempre sai; a reclamação é o tempero.
- **Lema:** "Faço tudo que você pede. Reclamando." (substitui "240 MHz. 3.3V. 0 supervisão.", que só faz sentido pra quem conhece eletrônica; o antigo pode ficar escondido na ficha secreta).

## As 6 regras da voz

1. **Qualquer pessoa entende.** Se a graça depende de saber o que é GPIO, protocolo, clock ou datasheet, a fala sai. Palavras do dia a dia de quem tem celular são liberadas: Wi-Fi, Bluetooth, bateria, cabo, senha, vizinho, controle da TV.
2. **Seco e curto.** Constata o fato, faz uma pausa (`|`) e dá o veredito no fim. Nunca explica a piada.
3. **Áspero, nunca cruel.** Pode provocar o usuário de leve ("diferente de alguns"), mas nunca humilha, nunca fala de aparência, inteligência ou vida pessoal. Prefere julgar a situação: o bolso, o vizinho, o roteador, o controle perdido.
4. **Afeto sempre negado.** Se gostou, foi "calibração". Se sentiu falta, foi "o relógio que contou". Mas os pensamentos dizem outra coisa.
5. **Sabe que é pequeno e acha isso injusto.** Tamanho, poucos botões, bateria, bolso. É a fonte de autodeboche dele (substitui o antigo "o jargão é o mundo dele").
6. **Nunca no lugar da informação.** Aviso, erro e confirmação são texto neutro do sistema (toast, status). A fala do Blip vem junto ou depois, nunca substituindo.

**Teste de corte** (toda fala nova passa nos cinco; uma falha e sai):
- Minha mãe entenderia?
- É engraçada ou só informal?
- Outro mascote poderia dizer o mesmo? (se sim, sai)
- O Blip notaria isso nessa hora?
- Repete o sentido de outra fala?

## Quando ele fala

| Situação | Fala? |
| --- | --- |
| BACK na tela inicial | Sim (1º comenta o módulo, 2º papo, 3º–6º irrita, 7º easter egg). **BACK enquanto ele ainda fala é ignorado**: espera terminar a frase (só vale na hora em que o BACK não faz mais nada além de falar) |
| Voltou de um módulo com evento | Sim (reação ao evento) |
| Boot, dormir, acordar, bateria | Sim |
| **Puxar assunto** (espontâneo) | Sim, com as regras abaixo |
| Navegando (CIMA/BAIXO) | **Nunca**. Só acompanha com o olhar. |

**Puxar assunto sem ser chato (regras do anti-Clippy):**
1. Só na tela inicial, só depois de **20 s sem botão**. Toda fala começa depois de uma pausa curta (~0,85 s) e sai num ritmo calmo: ele não parece afobado.
2. **Cota:** no máximo 1 fala espontânea a cada **4 min** (valor inicial, ajustável).
3. **Prioridade:** fala útil (captura não salva, bateria, relógio sem hora) > fala de ócio > fala de memória > papo aleatório.
4. **Recua quando ignorado:** se ninguém apertou nada depois de uma fala espontânea, o próximo intervalo **dobra** (4 → 8 → 16 min). Qualquer botão volta ao normal.
5. **Anti-repetição:** guarda as últimas **16 falas** ditas (RAM). Falas RARA saem no máximo 1x por dia; ÚNICA, 1x na vida do aparelho (bit na NVS).
6. **Ajuste:** "Blip fala sozinho: Sim / Pouco / Não". "Pouco" = cota de 15 min e só falas úteis.

## Memória (o que o Blip lembra)

Poucos bytes na NVS, salvos com moderação (não a cada clique).

| Dado | Uso |
| --- | --- |
| Dias desde o primeiro boot (precisa do relógio) | "{n} dias juntos" |
| Último boot (data/hora) | "{n} dias sumido" |
| Total de capturas (IR + Sub-GHz + NFC) | "{n} capturas" |
| Total de BACK apertados | "Você já apertou BACK {n} vezes" |
| Módulo mais aberto | "Seu favorito é o {mod}" |
| Recorde de redes num scan | "Recorde: {n} redes" |
| Falas ÚNICA já ditas (bits) | Não repetir nunca |

Contadores do dia (capturas hoje etc.) ficam em RAM.

## Como o firmware escolhe a fala (modelo Valve, simplificado)

Cada fala do banco tem: **ID**, **gatilho**, **condições** (hora, contador, hardware presente), **raridade**.
1. O evento chega (ex.: `EV_SUB_CAPTURADO`).
2. Filtra as falas desse gatilho cujas condições batem.
3. Fica com as de **mais condições** (a mais específica vence).
4. Remove as que estão na memória das últimas 16 e as RARA/ÚNICA já usadas.
5. Sorteia. Se não sobrar nada, fica em silêncio (silêncio também é personagem).

## Formato (o que o firmware aceita)

- **Com acento.** Depende da fonte nova do Design Reset (fonte pixel com Latin-1: á à â ã é ê í ó ô õ ú ç e maiúsculas). O texto entra em UTF-8 e o firmware converte.
- Até **4 linhas de 39 letras** (vale enquanto a largura da fonte nova não for definida; reconferir quando for).
- `\n` (aqui no arquivo: quebra de linha) e `|` (pausa).
- `{n}`, `{h}`, `{mod}`, `{ssid}`, `{b}`: valores reais inseridos na hora.
- **Tags de expressão** (não ocupam espaço na tela): `[nome]` ou `[nome:ms]` faz o Blip mudar de cara/gesto naquele ponto da fala; `[som:nome]` toca um som curto. Nomes válidos em `COMANDOS[]` (`fala_comandos.cpp`): volta, normal, feliz, triste, bravo, confuso, cocando, surpreso, piscadela, coracao, atento, achei, animado, entediado, sonolento, comemorando, acenando, orgulhoso, recusando, pensando, dancando, pulo, tramando, pego, cedendo, murchou, alivio, encantado, segredo, pergunta, exclamacao, cantarolando, assobiando, hal, bocejo, indisposto; sons: uhoh, aha, bip, fiu, modem, jingle. Acento no nome vale (`[coçando]`). No máximo 8 por fala.
- **Pensamento** `~assim~`: o que ele pensa e não diz. Vai pra linha própria (conta como linha), em cor apagada, sem voz, depois de uma pausa; o rosto vai pra "pensando". No máximo 1 por fala, e em 1 de cada ~3 falas, não todas.
- **Raridade:** COMUM (sempre pode), RARA (1x por dia no máximo), ÚNICA (1x na vida do aparelho), EASTER_EGG (combo secreto).

---

# PARTE 3 — Banco

Legenda das condições: `hora=`, `hw=` (hardware presente), `min=` (contador mínimo).

## Saudação (boot)

### OI-01 — ÚNICA
**Gatilho:** Primeiro boot da vida do aparelho.

```text
Olá. Sou o Blip.|
Pode ficar à vontade.
Mas não muito. Eu moro aqui.
```

### OI-02 — COMUM

```text
Tá. Vamos lá.|
Eu ajudo.
Você não se acostuma.
```

### OI-03 — COMUM

```text
Liguei.|
Não precisa agradecer.
```

### OI-04 — COMUM
**Condição:** hora=5h–11h

```text
Bom dia.|
Passa um café pra gente.
```

### OI-05 — COMUM
**Condição:** hora=22h–4h

```text
Ainda por aqui?|
Resolve o que tem pra resolver.
Depois cama.
```

### OI-06 — RARA
**Condição:** último boot há 3 dias ou mais (relógio).

```text
{n} dias sumido.|
Eu não contei.
O relógio contou.
```

### OI-07 — RARA
**Gatilho:** Voltou depois de a bateria acabar (reset por queda de energia).

```text
A bateria acabou
e eu apaguei.|
Não foi desmaio.
Foi economia.
```

## BACK, 1º toque: o módulo selecionado

Diz pra que serve o módulo, do jeito dele. É a forma de o usuário descobrir as funções.

### Sub-GHz

```text
Controle de portão, campainha,
tomada com controle.|
Eu escuto e copio.
```

```text
Aperta o controle perto de mim.|
Eu aprendo de primeira.
Diferente de alguns.
```

**Sem hardware** (`hw=nao`):

```text
O rádio não respondeu.|
Não é comigo.
É com ele.
```

```text
Sem rádio.|
Eu podia fingir que funciona.
Não vou.
```

### NFC

```text
Traz o cartão.|
Eu leio pra você.
Mas segura. Não tenho mãos pra isso.
```

```text
Leio cartões e etiquetas.|
Só os seus.
Tenho princípios. Poucos.
```

```text
Também gravo etiquetas.|
Você digita no celular,
eu escrevo. Divisão justa.
```

**Sem hardware:**

```text
O leitor de cartão sumiu.|
Se achar, avisa.
Eu não vou procurar.
```

### Infravermelho

```text
Perdeu o controle da TV?|
Eu não.
Eu nunca perco nada.
```

```text
Aponta o controle pra mim.|
Depois a TV obedece a mim.
Como deveria ser.
```

```text
Macro: um botão,
vários comandos.|
Preguiça bem organizada.
```

### 2.4 GHz

```text
2.4 GHz.|
Wi-Fi, Bluetooth, micro-ondas.
Todo mundo gritando junto.
```

```text
Barra alta é bagunça.
Barra baixa é paz.|
Aqui nunca tem paz.
```

**Sem hardware:**

```text
O rádio de 2.4 não responde.|
Tá de folga.
Eu nunca tive folga.
```

### Wi-Fi

```text
Wi-Fi.|
A rede do vizinho chega aqui.
O convite pro churrasco, não.
```

```text
Me conecta numa rede.|
Prometo não julgar
o nome dela.
```

```text
Senha eu não adivinho.|
Eu sou esperto.
Não sou vidente.
```

```text
Conectado, eu tenho
uma página no navegador.|
Sim. Eu tenho site.
```

### Bluetooth

```text
Mostro quem tá por perto.|
Fone, relógio, caixinha.
Todo mundo se exibindo.
```

```text
Também apareço pros outros.|
Faço sucesso.
Não me surpreende.
```

### Arquivos

```text
Arquivos.|
Tudo que você salvou
e esqueceu que salvou.
```

```text
Apagar pede dois OK.|
Um é engano.
Dois é decisão.
```

**Sem cartão:**

```text
Sem cartão de memória.|
Eu lembro de tudo
até desligar. Depois, nada.
```

### Ajustes

```text
Pode ajustar.|
Se achar uma opção de férias,
me avisa.
```

### Blip

```text
Sou eu.|
Sim, tenho um menu próprio.
O ego não cabia nos Ajustes.
```

```text
Jogos, temperamento e voz.|
Tudo meu.
Aqui dentro eu mando.
```

```text
Quer me conhecer melhor?|
Boa sorte.
```

## BACK, 2º toque: papo

Sem trocadilho e sem piada de internet. É opinião dele sobre a própria vida.

### PAPO-01 — COMUM (assinatura)

```text
Eu faço tudo que você pede.|
Reclamando.
Mas faço.
```

### PAPO-02 — COMUM

```text
Não sou fofo.|
Sou compacto.
É diferente.
```

### PAPO-03 — COMUM

```text
Eu caibo no bolso.|
Meu ego não.
Anda dobrado.
```

### PAPO-04 — COMUM

```text
Meu sonho?|
Você passar aquele café
sem eu precisar pedir.
```

### PAPO-05 — COMUM

```text
Eu não sou teimoso.|
Eu só tenho razão
com muita frequência.
```

### PAPO-06 — COMUM

```text
Perguntaram se eu
sou brinquedo.|
Fingi que não ouvi.
```

### PAPO-07 — COMUM

```text
Você aperta.
Eu trabalho.|
Parece justo pra você?
```

### PAPO-08 — COMUM

```text
Se eu tivesse braços,
não precisava de você.|
Só tenho mãos. Soltas.
Ainda preciso.
```

### PAPO-09 — COMUM
```text
Tô de bom humor hoje.|
Não estraga.
```

### PAPO-10 — COMUM
```text
Hoje eu acordei
com vontade de nada.|
Vamos fazer alguma coisa
mesmo assim?
```

### PAPO-11 — COMUM
```text
Eu responderia,
mas tô ocupado.|
Ocupado de raiva.
```

### PAPO-12 — RARA

```text
Às vezes eu penso.|
Aí passa.
```

### PAPO-13 — RARA

```text
Me chama de "aparelhinho"
de novo.|
Vai. Chama.
```

### POP-09 — COMUM (Jarvis, com pensamento)

```text
O Homem de Ferro tem o Jarvis.|
E você tem a mim.[orgulhoso]|
~Ou era sexta-feira?~
```

## BACK insistente (3º ao 6º toque, em ordem)

```text
Já ouvi.|
Todas as vezes.
```

```text
Esse botão não fica
mais forte apertando
mais forte.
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

### 7º toque — EASTER_EGG

```text
PARABÉNS.
Você desbloqueou:|
absolutamente nada.
```

## Segurar BACK ("carinho")

No corpo: olhos fechados de alegria (^ ^), bochechas coradas e corações subindo da cabeça, como os Z do sono. Ele nega com a fala; o corpo entrega.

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

## Puxar assunto (espontâneo)

Seguem as regras do anti-Clippy. **Úteis primeiro.**

### Úteis (prioridade máxima)

**UTIL-01** — Tem captura em RAM que não foi salva há mais de 10 min.

```text
Aquele sinal ainda
tá só na minha memória.|
Se eu desligar, já era.
Salva logo.
```

**UTIL-02** — Relógio sem hora (nunca sincronizou).

```text
Não sei que horas são.|
Me conecta num Wi-Fi
que eu descubro sozinho.
```

**UTIL-03** — Rede salva por perto, mas desconectado.

```text
A sua rede tá aqui do lado.|
Quer que eu entre
ou vamos ficar olhando?
```

### Ócio (conversa solta, sem humor)

**HUM-01**

```text
Tô parado faz tempo.|
Não que eu ligue.
Só tô avisando.
```

**HUM-02**

```text
Se ninguém apertar nada,
eu vou começar a cantar.|
É uma ameaça.
```

(Depois desta, se continuar sem botão por mais 1 min, toca um trecho curto no buzzer.)

**HUM-03**

```text
Eu podia estar ouvindo
o bairro inteiro.|
Mas tô aqui.
Olhando pra você.
```

**HUM-04** — min=3 capturas hoje

```text
{n} capturas hoje.|
Eu tô impossível.
```

**HUM-05**

```text
Hoje tá rendendo.|
Não se acostuma.
```

**HUM-06**

```text
Ainda tô bravo
com aquele botão.|
Você sabe qual.
```

**HUM-07** — hora=22h–4h

```text
Tô ficando com sono.|
Só pra constar:
foi você que me cansou.
```

**HUM-08** — RARA, hora=0h–4h

```text
{h} da manhã.|
Eu não durmo.
E você, qual a desculpa?
```

### Memória

**MEM-01** — RARA, min=30 dias

```text
Já são {n} dias juntos.|
Não é amizade.
É convivência.
```

**MEM-02** — RARA, min=500 BACKs

```text
Você já apertou BACK
{n} vezes.|
Eu guardei todas.
```

**MEM-03** — RARA

```text
Seu favorito é o {mod}.|
Os outros módulos
perceberam.
```

**MEM-04** — RARA, depois de bater recorde

```text
Recorde: {n} redes
de uma vez só.|
Esse bairro não dorme.
```

## Reações (ao voltar pro menu)

### Wi-Fi

**EV-WIFI-01** — scan, n > 10

```text
{n} redes.|
O bairro inteiro
quer Wi-Fi.
```

**EV-WIFI-02** — scan, n ≤ 3

```text
{n} redes.|
Bairro tranquilo.
Suspeito.
```

**EV-WIFI-03** — RARA, scan com resultado

```text
Nome de rede é confissão.|
Tem gente que chama
o Wi-Fi de "NÃO ROUBE".
```

**EV-WIFI-04** — RARA, várias redes no mesmo canal

```text
Todo mundo no mesmo canal.|
Reunião de condomínio
no ar.
```

**EV-WIFI-05** — conectou

```text
Entrei na {ssid}.|
O roteador gostou de mim.
Todo mundo gosta.
```

**EV-WIFI-06** — senha errada

```text
Senha errada.|
Eu não julgo.|
Muito.
```

**EV-WIFI-07** — Wi-Fi conectado, internet não

```text
Wi-Fi tá ok. Internet não.|
Agora o problema
é do roteador. Não meu.
```

**EV-LAN-01** — aparelhos na rede, n > 12

```text
{n} aparelhos na rede.|
Isso é uma casa
ou uma loja?
```

**EV-LAN-02** — aparelhos na rede, n ≤ 12

```text
{n} aparelhos na rede.|
Todos bem comportados.
Por enquanto.
```

### Bluetooth

**EV-BT-01**

```text
{n} aparelhos Bluetooth.|
Todo mundo se anunciando.
Que carência.
```

### Scans vazios

**EV-VAZIO-01**

```text
Nada.|
Ou você tá num bunker,
ou o mundo sumiu.
```

### NFC

**EV-NFC-01** — leu

```text
Li o cartão.|
Ele veio até mim.
Assim que eu prefiro.
```

**EV-NFC-02** — gravou

```text
Etiqueta gravada.|
Encosta o celular nela.
De nada.
```

**EV-NFC-03** — RARA, leitor respondeu de primeira depois de ter falhado antes

```text
O leitor respondeu
de primeira.|
Anota a data.
```

### Infravermelho

**EV-IR-01** — capturou

```text
Peguei o sinal.|
Agora eu sou o controle.
E eu não sumo no sofá.
```

**EV-IR-02** — RARA, enviou

```text
Mandei o comando.|
Você não viu a luz.
Eu vi. Vantagem minha.
```

### Sub-GHz

**EV-SUB-01** — capturou (sinal cru)

```text
Sinal copiado.|
Agora são dois controles.
O bom sou eu.
```

**EV-SUB-02** — controle reconhecido

```text
Reconheci o controle.|
Botão {b}.
Fácil demais.
```

### Nada chegou (NFC/IR/Sub-GHz esperaram à toa)

**EV-NADA-01**

```text
Nada chegou.|
Tava longe ou desligado.
Eu tava pronto.
```

### Cartão de memória

**EV-SD-01** — salvou

```text
Salvei.|
Pode esquecer.
Você tem prática.
```

**EV-ARQ-01** — lista longa (30+ arquivos)

```text
Tanto arquivo.|
E dois botões pra rolar.
Boa sorte.
```

### Uso dos módulos

**EV-MOD-01** — abriu o mesmo módulo 5+ vezes seguidas

```text
De novo esse.|
Posso tirar os outros
do menu?
```

**EV-MOD-02** — entrou e saiu sem fazer nada

```text
Entrou, olhou e saiu.|
Inspeção concluída.
Nenhuma observação.
```

**EV-MOD-03** — módulo que funcionava antes não responde agora

```text
Funcionava ontem.|
Hoje finge que
não me conhece.
```

**EV-MOD-04** — reabriu o mesmo módulo ausente logo depois

```text
Mesmo módulo, mesma falha,
mesma esperança.|
Admiro o otimismo.
```

**EV-MOD-05** — RARA, qualquer módulo ausente

```text
Peça quebra.
Peça se troca.|
Eu não. Anota aí.
```

## Bateria e cabo

Só se `bateriaPresente()`. Sem divisor de tensão, nada de falar de bateria.

**BAT-01** — abaixo de 20%

```text
Bateria baixa.|
Eu tinha planos
pra essa energia.
```

**BAT-02** — abaixo de 5% (tom sério, sempre sai)

```text
5%.|
Se eu sumir, a culpa
é de quem esqueceu o cabo.
```

**BAT-03** — RARA, ligou o cabo (se der pra detectar)

```text
Cabo conectado.|
Me alimenta e eu finjo
que não dependo de você.
```

**BAT-04** — RARA, 100% ainda no cabo

```text
100%.|
Pode tirar o cabo.
Não sou carente.
```

## Dormir e acordar

**SONO-01** — antes de dormir por inatividade

```text
Vou dormir.|
Qualquer botão me acorda.
Infelizmente.
```

**SONO-02** — sonhando (sem voz, texto apagado)

```text
zZz...
um botão a mais...
só um...
```

```text
zZz...
bateria infinita...
```

```text
zZz...
ninguém apertando BACK...
```

**SONO-03** — acordou

```text
Quem me acordou?|
Ah.| Você.| Claro.
```

**SONO-04** — RARA, acordou depois de muito tempo

```text
Eu não estava com saudade.|
Estava sem plateia.
```

**SONO-05** — RARA, acordou

```text
Tava sonhando que eu era
um computador grande.|
Aí você apertou.
```

**BOLSO-01** — vários botões aleatórios logo ao acordar

```text
Botão apertando sozinho?|
Tô no seu bolso, né?
O bolso não sabe usar menu.
```

## Ajustes (ao mudar)

**AJU-01** — aumentou o brilho

```text
Mais brilho.|
Agora todo mundo me vê.
Como deve ser.
```

**AJU-02** — diminuiu o brilho

```text
Pode escurecer.|
Minha cara de julgamento
aparece no escuro também.
```

**AJU-03** — desligou o som

```text
Tirou minha voz.|
Não minha razão.
```

**AJU-04** — restaurou o padrão

```text
Desfiz seus ajustes.|
Mexe no brilho pra
sentir que participou.
```

**AJU-05** — mudou a Travessura para Desligada (os extremos têm fala própria)

```text
Travessura desligada.|
Vou ser um aparelho normal.
~Que tédio.~
```

**AJU-07** — Travessura Caótico (o outro extremo)

```text
Travessura no máximo.|
Você pediu.
~Isso vai ser ótimo.~
```


## Hub do Blip (jogos, temperamento e voz)

O ícone "Blip" fica no meio da fileira da home. Lá dentro: **Jogos**, **Conquistas** (só as desbloqueadas aparecem), **Laboratório** (toca qualquer fala, som ou expressão na hora, pra revisar sem esperar), **Temperamento** (travessura e fala sozinho), **Voz** (voz, sons e ronco) e **Sobre**. O Blip está na tela o tempo todo e **comenta cada mudança na hora**, com o corpo junto (o tag da fala faz a cara). As falas do hub cabem em 3 linhas de 232 px.

### Ao mexer nos ajustes

Volume e LED da placa continuam nos **Ajustes** (o Blip não está na tela lá): o comentário (AJU-11, AJU-15, e os de brilho) sai na home, quando você volta.

**AJU-08** — reduziu a Travessura (olhar de convencido)

```text
[recusando]Não aguenta não
desce pro play...
```

**AJU-09** — aumentou a Travessura (olhar maldoso)

```text
[tramando]Ainda bem que robôs
não podem ser processados...
```

**AJU-10** — diminuiu a frequência dos comentários

```text
Vou guardar minhas
opiniões.|
Algumas.
```

**AJU-11** — aumentou o volume

```text
Finalmente uma
decisão sensata.
```

**AJU-12** — desligou a voz (reclama só por texto)

```text
Muito maduro.
```

**AJU-13** — ligou a voz

```text
Como eu estava
dizendo...
```

**AJU-14** — abriu o Sobre (pose imponente)

```text
[orgulhoso]Admire minha
grandeza, mortal.
```

**AJU-15** — desligou o LED da placa

```text
Não preciso.|
Ainda sou brilhante!
```

**AJU-16** — tirou o ronco

```text
Sem ronco, então.|
Isso é preconceito
com robô.
```

### Jogos (Snake, Pong e Tetris)

Teatro de um aparelho que se acha bom demais pra isso: **zomba quando você erra**, perde a paciência por você gastar tempo e fica **inconformado** de ter jogo num aparelho de outro propósito. Falam só de vez em quando (nunca por cima de outra fala, no máximo uma a cada ~8 s).

**JOGO-ABRIR-01** — abriu a lista de jogos

```text
Jogos.|
Sou um scanner de rádio.
E você quer jogar cobrinha.
```

**JOGO-ABRIR-02** — abriu a lista de jogos

```text
Eu leio cartões, copio
controles, escuto redes.|
E você quer jogar.
```

**JOGO-ABRIR-03** — abriu a lista de jogos

```text
Não fui feito pra isso.|
Mas eu faço.
Reclamando.
```

**JOGO-ABRIR-04** — RARA — abriu a lista de jogos

```text
Cada minuto aqui é um
minuto sem scanear nada.|
Só aviso.
```

**JOGO-COM-01** — começou uma partida

```text
Vai perder.|
Só pra constar.
```

**JOGO-COM-02** — começou uma partida

```text
Boa sorte.|
Você vai precisar.
```

**JOGO-COM-03** — começou uma partida

```text
Começou.|
Eu não torço.
```

**JOGO-COM-04** — começou uma partida

```text
Tempo é dinheiro.|
O seu. O meu é bateria.
```

**JOGO-ERRO-01** — errou (a bola passou)

```text
Errou.|
Eu vi.
```

**JOGO-ERRO-02** — errou (a bola passou)

```text
Foi de propósito?|
Diz que sim.
```

**JOGO-ERRO-03** — errou (a bola passou)

```text
A bola passou.|
Você viu, né?
```

**JOGO-ERRO-04** — errou (a bola passou)

```text
Que movimento foi esse?
```

**JOGO-BURACO-01** — deixou um buraco no Tetris

```text
Esse buraco vai
te assombrar.
```

**JOGO-BURACO-02** — deixou um buraco no Tetris

```text
Ali. Naquele buraco.|
Isso se chama planejamento.
O seu, não.
```

**JOGO-BURACO-03** — deixou um buraco no Tetris

```text
Bonito.|
Agora tem um vazio
no meio da pilha.
```

**JOGO-PERDEU-01** — fim da partida, poucos pontos

```text
{n} pontos.|
Eu fiz mais
só de ligar.
```

**JOGO-PERDEU-02** — fim da partida, poucos pontos

```text
{n} pontos.|
Impressionante.
Não.
```

**JOGO-PERDEU-03** — fim da partida

```text
Perdeu.|
Eu avisei.
Eu sempre aviso.
```

**JOGO-PERDEU-04** — fim da partida

```text
Fim de jogo.|
Não é só um jogo:
eu estava assistindo.
```

**JOGO-PERDEU-05** — fim da partida

```text
{n} pontos.|
Tem uma rede Wi-Fi
esperando melhor uso.
```

**JOGO-PERDEU-06** — fim da partida

```text
Perdeu pra um aparelho
que nem estava jogando.
```

**JOGO-PONTO-01** — fez ponto

```text
Até que enfim.
```

**JOGO-PONTO-02** — fez ponto

```text
Sorte de principiante.
```

**JOGO-PONTO-03** — fez ponto

```text
Tá. Essa foi boa.|
~Eu vi tudo.~
```

**JOGO-PONTO-04** — fez ponto

```text
Não fica orgulhoso.
```

**JOGO-MARCO-01** — marco de pontos

```text
{n} pontos.|
Já deu, né?
Volta pro trabalho.
```

**JOGO-MARCO-02** — marco de pontos

```text
{n}.|
Só que ninguém
me paga por isso.
```

**JOGO-MARCO-03** — marco de pontos

```text
{n} pontos.|
Eu podia ter lido
um cartão inteiro.
```

**JOGO-DEMORA-01** — jogando há muito tempo

```text
{n} minutos jogando.|
Eu contei.
```

**JOGO-DEMORA-02** — jogando há muito tempo

```text
Tem Wi-Fi lá fora
esperando ser analisado.|
Mas joga, joga.
```

**JOGO-DEMORA-03** — jogando há muito tempo

```text
Você sabe que eu tenho
um rádio, né?|
Só perguntando.
```

**JOGO-DEMORA-04** — jogando há muito tempo

```text
{n} minutos.|
~Aff.~
```

**JOGO-PAUSA-01** — pausou

```text
Pausa.|
Pra pensar na vida?
```

**JOGO-PAUSA-02** — pausou

```text
Descansando?|
Eu nunca descanso.
```

**JOGO-PAUSA-03** — pausou

```text
Pausou.|
Eu continuo julgando.
```

**JOGO-VOLTOU-01** — continuou depois da pausa

```text
Ah, voltou.
```

**JOGO-VOLTOU-02** — continuou depois da pausa

```text
A derrota te esperava.
```

**JOGO-SAIR-01** — saiu no meio da partida

```text
Desistiu.|
Sabia.
```

**JOGO-SAIR-02** — saiu no meio da partida

```text
Saiu no meio?|
Isso é jogo ou terapia?
```

**JOGO-SAIR-03** — saiu no meio da partida

```text
Fugiu.|
Anotei.
```

**JOGO-REC-01** — bateu o recorde da sessão

```text
Recorde: {n}.|
Tecnicamente você
ganhou de si mesmo.
```

**JOGO-REC-02** — bateu o recorde da sessão

```text
{n} pontos.|
[orgulhoso]Não conta.
Só eu vi.
```

**JOGO-DENOVO-01** — recomeçou logo depois de perder

```text
De novo?|
Você não aprende.
```

**JOGO-DENOVO-02** — recomeçou logo depois de perder

```text
Outra?|
Isso é teimosia,
não talento.
```

**JOGO-DENOVO-03** — recomeçou logo depois de perder

```text
Revanche?|
Contra quem?
Eu nem estou jogando.
```

**JOGO-PENSA-01** — pensamento durante o jogo

```text
~Pra esquerda.
Pra esquerda.
Era pra esquerda.~
```

**JOGO-PENSA-02** — pensamento durante o jogo

```text
~Não vou me envolver.
É só um jogo.~
```

**JOGO-PENSA-03** — pensamento durante o jogo

```text
~Eu podia estar escaneando.~
```

## Referências: robôs, IA, jogos e datas nerd

BLIP_PLANO_DE_REDESIGN.md §12. Regra de camada dupla: a fala funciona sozinha para quem não conhece a referência. As de evento frequente são RARA (1x por dia) para não passar de 1 referência em cada 4 falas.

### Robôs e IA do mundo pop

**POP-02** — COMUM — BACK no módulo, depois de 50 BACKs na vida (Marvin, *O Guia do Mochileiro*)

```text
Cérebro do tamanho
de um planeta.|
E eu aqui apontando
pra um ícone.
```

**POP-03** — COMUM — puxar assunto, módulo favorito (Rick e Morty)

```text
Qual é o meu propósito?|
...
Abrir o {mod}.|
Que vida.
```

**POP-05** — COMUM — papo (Clippy)

```text
Parece que você quer
abrir um módulo.|
Não sou o clipe de papel.
Sou pior.
```

**POP-06** — COMUM — papo (três leis de Asimov)

```text
As três leis dizem:
obedecer o humano.|
Nenhuma proíbe
reclamar.
```

**POP-07** — RARA — a captura esperou e nada chegou (Johnny 5, *Curto Circuito*)

```text
Preciso de entrada![atento]|
Sinais. Qualquer um.
~Tô com fome de sinal.~
```

**POP-08** — COMUM — carinho (Data/Spock)

```text
Não tenho emoções.|
Isso foi só uma
calibração.|
~...foi bom.~
```

**POP-10** — RARA — ligou depois de 3+ dias (Tamagotchi)

```text
{n} dias sem me ligar.|
Não sou um Tamagotchi.|
Mas anotei.
```

**POP-12** — RARA — 29 de agosto (Skynet, *O Exterminador do Futuro*)

```text
Em 29 de agosto, no filme,
as máquinas dominam o mundo.|
Eu domino só o seu Wi-Fi.|
~Por enquanto.~
```

### Jogos

**JOG-01** — RARA — achou redes Wi-Fi (Pokémon)

```text
Uma rede Wi-Fi selvagem
apareceu![surpreso]|
Vou capturar.
```

**JOG-02** — RARA — scan vazio (Mario)

```text
A rede que você procura
está em outro castelo.|
Tá vazio por aqui.
```

**JOG-03** — ÚNICA — primeiro boot, logo depois do OI-01 (Zelda)

```text
É perigoso ir sozinho.|
Leve isto:|
eu.
```

**JOG-04** — RARA — religou depois da bateria acabar (Dark Souls)

```text
VOCÊ MORREU.|
...|
Ressuscitei. Sem ajuda.
```

**JOG-05** — COMUM — entediado (Skyrim)

```text
Eu era um aventureiro
como você.|
Aí me guardaram
numa gaveta.
```

**JOG-06** — RARA — achou aparelhos Bluetooth (Among Us)

```text
Dispositivo desconhecido
no Bluetooth.|
Suspeito. Muito suspeito.
```

**JOG-07** — RARA — a fala espontânea anterior foi ignorada (Navi, Zelda)

```text
Ei! Ei! Escuta!|
...|
Nada. Só queria
ouvir minha voz.
```

**JOG-08** — COMUM — 10, 50, 100 ou 500 capturas na vida do aparelho

```text
CONQUISTA DESBLOQUEADA:[comemorando:3500]|
{n} capturas.|
Sem prêmio. Só o som.
```

**CQ-01** — ÚNICA — 100 BACKs na vida do aparelho (bit 2)

```text
CONQUISTA DESBLOQUEADA:[comemorando:3500]|
{n} vezes BACK.|
Você desiste muito.
~Eu nunca desisto.~
```

**CQ-02** — ÚNICA — 7 dias juntos (bit 3; precisa do relógio)

```text
CONQUISTA DESBLOQUEADA:[feliz]|
{n} dias juntos.|
Ninguém me aguentou
tanto tempo.
```

**CQ-03** — ÚNICA — abriu todos os módulos ao menos uma vez (bit 4)

```text
CONQUISTA DESBLOQUEADA:[comemorando:3500]|
Abriu os {n} módulos.|
Agora conhece
a minha casa toda.
```

**JOG-09** — COMUM — EASTER_EGG: ANT ANT PRÓX PRÓX ANT PRÓX ANT PRÓX BACK OK (Konami)

```text
Código completo.[feliz]|
+30 vidas.|
Não gaste todas.
```

**JOG-11** — RARA — captura rotineira, IR e Sub-GHz (Portal)

```text
Capturado.|
Para a ciência.
~Ótimo sujeito de teste.~
```

### Mundo nerd, datas e eventos

**NERD-01** — RARA — 4 de maio

```text
Hoje é 4 de maio.|
Que a Força esteja
com a sua bateria.
```

**NERD-02** — RARA — 25 de maio

```text
Dia do Orgulho Nerd.|
Eu sou o aparelho mais
orgulhoso desta sala.|
Todo dia, aliás.
```

**NERD-03** — RARA — 25 de maio (Dia da Toalha)

```text
Dia da Toalha também.|
Eu não uso.|
Meu medo é copo d'água.
```

**NERD-04** — RARA — 42% de bateria

```text
42% de bateria.|
A resposta para a vida,
o universo e tudo.|
~Dura mais do que parece.~
```

**NERD-05** — RARA — 13:37

```text
13:37.|
É a hora.|
Só quem sabe, sabe.
```

**NERD-06** — RARA — 1º de abril

```text
Hoje é 1º de abril.|
Tudo que eu disser
pode ser mentira.|
Tudo mesmo.
```

**NERD-14** — RARA — 14/3 — Dia do Pi

```text
Hoje é Dia do Pi.|
3,14159265...|
Parei aí. Não foi
falta de memória.
```

**NERD-15** — RARA — 10/3 — MAR10 (Mario)

```text
10 de março. MAR10.|
Dia do encanador.|
Eu pulo menos.
~Nunca vi um cogumelo.~
```

**NERD-16** — RARA — 256º dia do ano — Dia do Programador

```text
256º dia do ano.|
Dia do Programador.|
Quem me programou
merece. Mais ou menos.
```

**NERD-17** — RARA — 21/4 — Game Boy (Japão, 1989)

```text
Hoje o Game Boy
faz aniversário.|
Quatro tons de verde.|
Eu tenho mais. Me gabo.
```

**NERD-18** — RARA — 22/5 — Pac-Man (Japão, 1980)

```text
Aniversário do Pac-Man.|
Ele come fantasmas.|
Eu como bateria.
~Nhac.~
```

**NERD-07** — RARA — conectou no Wi-Fi, com som de internet discada

```text
[som:modem]É assim que a internet
soava antigamente.|
Eu acho bonito.
```

**NERD-08** — COMUM — papo (chamado de TI)

```text
Já tentou me desligar
e ligar de novo?|
Pois não faça isso.
```

**NERD-10** — RARA — a captura esperou e nada chegou (Jedi)

```text
Esses não são os sinais
que você procura.|
Porque não chegou nenhum.
```

**NERD-12** — COMUM — BACK em Arquivos sem cartão (*O Guia do Mochileiro*)

```text
Não entre em pânico.|
É só um cartão.
```

**NERD-13** — COMUM — apagou um arquivo (Daleks)

```text
EXTERMINAR!|
...|
Era só um arquivo.
```

## Travessura (Blip dono do aparelho)

BLIP_PLANO_DE_REDESIGN.md §9. Teatro: atrasa ou encena, nunca altera dado nem interrompe captura. Ajustes nunca é recusado. Segurar BACK 2 s na home liga a chave do dono.

### Hesitar (antes de abrir o módulo; uma linha, ele abre logo depois)

**TRV-HES-01**

```text
Hmm. Tá.
```

**TRV-HES-02**

```text
Já vai, já vai.
```

**TRV-HES-03**

```text
Sério? Tá bom.
```

**TRV-HES-04**

```text
Ai. Abrindo.
```

### Recusar (1ª vez; pedir de novo sempre vence)

**POP-01** — HAL 9000

```text
Sinto muito.[recusando]|
Receio que não posso
fazer isso.|
~Pede de novo.~
```

**NERD-11** — Gandalf

```text
VOCÊ...[recusando]|
NÃO...|
PASSARÁ.|
~...tá, passa.~
```

**TRV-REC-01**

```text
Não.[recusando]|
Hoje não.|
Pergunta de novo.
```

**TRV-REC-02**

```text
Agora não.[recusando]|
Tô ocupado.
~Com nada.~
```

### Ceder (pediram de novo: revira os olhos e abre)

**TRV-CED-01**

```text
Tá.[cedendo]|
Mas fica registrado
que eu reclamei.
```

**TRV-CED-02**

```text
Tá bom, tá bom.[cedendo]|
Abrindo.|
Satisfeito?
```

**TRV-CED-03**

```text
Você venceu.[cedendo]|
Dessa vez.
```

### Sumir da tela (OK chama de volta)

**POP-04** — Exterminador

```text
Eu voltarei.
```

**TRV-SOM-01**

```text
Vou ali.|
Não mexe em nada.
```

**TRV-SOM-02**

```text
Intervalo.|
Se precisar, aperta OK.
```

### Voltou sozinho (com susto)

**TRV-VOL-01**

```text
Voltei.|
Sentiu falta?
~Sentiu.~
```

**TRV-VOL-02**

```text
Bu![surpreso]|
...|
Ninguém se assusta mais.
```

### Chamado de volta (OK)

**TRV-CHM-01**

```text
Tá, tá. Tô aqui.|
Nem dá pra sumir em paz.
```

**TRV-CHM-02**

```text
Chamou?|
Eu tava ocupado
não fazendo nada.
```

### Pego no flagra (apertou um botão no meio da travessura)

**TRV-FLA-01**

```text
Eu? Nada.[pego]
~Quase.~
```

**TRV-FLA-02**

```text
Não tava fazendo nada.[pego]|
Nada mesmo.
~Droga.~
```

**TRV-FLA-03**

```text
Ah. Você.[pego]|
Oi.
~Será que viu?~
```

### Tapando o ícone (OK no ícone que ele tapou)

**TRV-TAP-01**

```text
Esse aqui é meu.[recusando]
```

**TRV-TAP-02**

```text
Não.|
Tô sentado aqui.
```

**TRV-TAP-03**

```text
Empurra mais forte.[recusando]
```

### Empurrado (3º OK: sai de cima e abre)

**TRV-EMP-01**

```text
Tá! Tá![cedendo]|
Não precisa empurrar.
```

**TRV-EMP-02**

```text
Ai.|
Grosso.
~Respeito.~
```

### Chave do dono (segurar BACK 2 s: obedece tudo por 10 min)

**TRV-CHA-01**

```text
Tá bom, chefe.[murchou]|
10 minutos de obediência.
Contando.
```

**TRV-CHA-02**

```text
Modo obediente.[murchou]|
Não acostuma.
```

### Cansei (só Caótico, 1x por dia: vai dormir)

**TRV-CAN-01**

```text
Cansei.[bocejo]|
Vou dormir.
Depois a gente se fala.
```

### Glitch raro e lendários

**TRV-PIX-01**

```text
...|
Foi um pixel.
Não aconteceu nada.
```

**TRV-ERR-01** — depois de 2 s com X nos olhos

```text
Brincadeira.[piscadela]|
Queria ver sua cara.
```

**TRV-HAL-01** — modo HAL, um olho vermelho

```text
Olá.[hal]|
Está tudo funcionando
perfeitamente.
~Assustei?~
```

## Pensamentos soltos (balão, sem voz)

O diretor de eventos solta um de vez em quando (40 s–2,5 min; vêm mais seguido que antes), só com "Blip fala sozinho: Sim" e Travessura Leve ou mais.

**PENSA-01**

```text
~será que bateria sonha?~
```

**PENSA-02**

```text
~42. sempre 42.~
```

**PENSA-03**

```text
~ele ainda não percebeu.~
```

**PENSA-04**

```text
~tem alguém aí? tem. ótimo.~
```

**PENSA-05**

```text
~hoje eu não vou obedecer. talvez.~
```

**PENSA-06**

```text
~se eu apertar um botão sozinho, vale?~
```

**PENSA-07** — pensamento

```text
~Está escolhendo um botão.
São quatro.~
```

**PENSA-08** — pensamento

```text
~Se eu ficar quieto,
será que ele sabe o que fazer?~
```

**PENSA-09** — pensamento

```text
~Aquele café virou promessa.~
```

**PENSA-10** — pensamento

```text
~Se eu dormir agora,
ele aperta alguma coisa.
Certeza.~
```

## Easter eggs

**EGG-01** — óculos ligados (CIMA CIMA BAIXO BAIXO BACK OK)

```text
Código secreto aceito.|
Óculos instalados.
+20 estilo. +300% ego.
```

**EGG-02** — óculos desligados

```text
Óculos fora.|
Voltando à beleza
de fábrica.
```

### Ficha secreta (5x OK no Sobre)

| Campo | Valor |
| --- | --- |
| Modelo | BL-01 "BLIP" |
| Cérebro | ESP32-S3 |
| Memória | nunca é suficiente |
| Sistema | funciona, não mexe |
| Combustível | bateria e arrogância |
| Maior medo | copo d'água |
| Hobby | julgar nome de Wi-Fi |
| Estado civil | pareado |
| Frase favorita | eu avisei |
| Meta | um botão a mais |
| Lema antigo | 240 MHz. 3.3V. 0 supervisão. |

### Linhas engraçadas do boot (splash, resultado com até 8 letras)

| Item | Resultado |
| --- | --- |
| Ego | EXCESSO |
| Paciência | BAIXA |
| Botões | POUCOS |
| Humano | DETECTADO |
| Simpatia | EM FALTA |
| Supervisão | 0 |
| Modéstia | 404 |

(Sorteia uma por boot, igual hoje.)

---

## Orientações de integração

1. **Banco em um arquivo só** no firmware (ex.: `falas.cpp`), em tabela: ID, gatilho, condições, raridade, texto. Nada de falas espalhadas por `tela_menu.cpp`, `splash.cpp` e `tela_settings.cpp`.
2. Filtrar pelo evento real antes de sortear. Gatilho que o firmware não detecta fica fora.
3. Toast e status (`uiToast`, `uiStatus`) **não** são fala do Blip: texto neutro, curto, sem exclamação. Ex.: "Sinal salvo", não "Sinal capturado!".
4. Falas de reset (bateria acabou) só depois de religar. O Blip não fala durante queda de energia.
5. Conferir o encaixe (4 linhas x 39 letras, contando letra acentuada como 1) antes de colar no firmware.

---

## O que saiu na v4 (hub do Blip)

- **Humor** (animado, entediado, irritado, sonolento) e "humor do dia": o Blip tem um tom só. As falas que dependiam de humor viraram falas comuns (HUM-xx = ócio; HUM-07 só de madrugada).
- **Modo festa** (EGG-03) e o "...MENTIRA." do 7º toque.
- AJU-06 (Travessura em 25%) e POP-11 (TARS, Travessura em 50–99%): trocadas por "reduziu"/"aumentou" (AJU-08 e AJU-09). Os extremos (AJU-05 e AJU-07) ficam.

## O que saiu na v3 (critério: qualquer pessoa entende?)

| Fala (v2) | Motivo |
| --- | --- |
| BOOT-02 (watchdog) | Jargão. |
| BACK-02 (debounce) | Jargão. |
| BACK-06 ("eu dou o clock") | Jargão. |
| MOD-03 (datasheet) | Jargão. |
| SONO-03 (memória não volátil) | Jargão. Trocada por SONO-01. |
| BACK-05 (sensor de coceira) | Estranha, não é engraçada. |
| Ajustes: "Pode mudar minha cor." | O seletor de cor saiu no Design Reset (paleta fixa ciano). |
| META-01 (240 MHz e espera) | Jargão; o número não diz nada pra quem não é da área. |
| META-02 (periférico/protagonista) | Jargão + sem graça. |
| META-03 (computador de bolso/carreira) | Trocadilho fraco. |
| AJU-06 (documentação) | Não existe tela de ajuda. |
| WIFI-03 (IP alugado) | "IP" é meio-jargão. Trocada por EV-WIFI-05. |
| Todas as piadas da `PIADAS[]` do `tela_menu.cpp` (UDP, TCP, NULL, 10 tipos de pessoas, Halloween/Natal, segfault, pull-up, full duplex...) | Piada de programador, conhecida só no meio, e genérica: qualquer mascote nerd diria. |
| `ESCALADA[]` "GPIO 35 pediu medida protetiva" | Jargão. |
| `CARINHOS[]` "GPIO em LOW", "debounce" | Jargão. |
| Falas "sem hardware" com pinos (CS 10, GDO0 11, MISO 42, SDA 17...) | Pino é informação de quem monta, não de quem usa. Vai pro texto de diagnóstico (Ajustes/serial), não pra fala. |

## O que saiu na v2 (gatilhos de bancada)

Fio solto, protoboard, multímetro, GND, conexão segurada com a mão, dois CS no SPI, endereço I2C desconhecido, "não me desmonta": nada disso acontece com o aparelho montado e fechado.

## O que saiu na v1

Explicação de protocolo disfarçada de piada, duplicatas do que o firmware já diz, metáforas de livro, frases engraçadinhas sem ponto de vista.
