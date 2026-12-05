# Chapéus, segredos e memória — design

Data: 2026-12-04

## Por quê

O Blip é uma **companhia diária para o trabalho**. Quem tem que ter a graça de descobrir as coisas
é a **pessoa dona do PC**, aos poucos, enquanto trabalha, sem ninguém explicar nada. Os
**chapéus** são o prêmio dessa descoberta: cada segredo achado (uma data especial, uma coisa feita
muitas vezes, um acaso) dá um chapéu, que fica na cabeça dele e aparece para os outros Blips da
rede. A **memória** (contadores que ficam guardados entre um dia e outro) é o que torna os
segredos possíveis e dá assunto a ele ("já é a 50ª vez que você me joga").

No caderno (`ideias.md`), a ordem combinada era conquistas → chapéus, e ficava aberta a
pergunta "como a coleção é vivida". Resposta: **descobrir aos poucos**.

## Objetivos

- Chapéu com **capricho físico**: acompanha o achatar/esticar e a inclinação da cabeça, quica com
  atraso de mola, cai quando o Blip é jogado para cima e é recolhido depois.
- **Coleção pequena, que cresce nas atualizações.** A primeira versão traz 5 chapéus; os outros
  saem em versões novas (o Blip já se atualiza sozinho, então chapéu novo também é surpresa).
- **Memória** de contadores que persiste no `config.json` e rende comentários em marcos.
- **Segredos** numa tabela em código: cada um tem uma condição pura e um prêmio. O prêmio é
  genérico (hoje só chapéu; depois, itens raros das conquistas).
- **Datas especiais** com um chapéu cada (nesta versão, Natal e Ano Novo).
- **Rede**: o chapéu vai no anúncio; o Blip repara no chapéu dos vizinhos e, quando é um que ele
  não tem, solta uma **pista torta** de como se ganha.

## Não-objetivos

- Lista de conquistas, tela de troféus, porcentagem de coleção, "???" dos que faltam.
- Chapéus ou segredos definidos em arquivo editável (ver Abordagens).
- Trocar chapéus pela rede como moeda; mandar chapéu de presente fica para depois.
- Mais de um acessório ao mesmo tempo (óculos, cachecol...).
- As outras datas (Carnaval, Páscoa, Festa Junina, Dia das Crianças, Halloween, aniversário do
  Blip) e os outros segredos da lista: ficam para as próximas versões (ver Roteiro).

## Anti-objetivos (seria um fracasso mesmo funcionando)

- **Estragar a surpresa**: o Blip anunciar o que falta, explicar como se ganha, ou o dono
  conseguir ler a lista de segredos num arquivo ao lado do .exe.
- **Atrapalhar o trabalho**: comemoração em tela cheia, balão quando está silenciado, chapéu
  aumentando a área clicável a ponto de roubar cliques do que está atrás.
- **Chapéu com cara de adesivo**: parado enquanto a cabeça achata, inclina ou pula.
- Perder a coleção ou os contadores por config antiga, campo estranho ou arquivo corrompido
  (cada campo é conferido sozinho, como hoje).
- Dado de rede malformado (chapéu gigante, id estranho) travar ou desenhar lixo.

## Como é hoje (o que isto toca)

- `corpo.desenhar_blip(p, q, lado, na_mao)`: desenha em unidades `u` (quadro 26×26). As antenas
  saem do topo da cabeça (`base_antena`/`ponta_antena`); com `q.helice > 0` a hélice toma o lugar
  delas. A cabeça vem de `_geo_cabeca(R)` (achatar/esticar ancorado em `CAB_BASE`, `R.virar`).
- `animacao.Quadro`: o que o desenho recebe por quadro (rosto, mãos, bob, helice...).
- `mola.py`: `Mola` + `mola_passo` (oscilador amortecido estável).
- `aderecos.py`: `FABRICAS` é o inventário, na ordem do carrossel; `_Pegavel`/`_Assenta` são as
  físicas; `desenho_aderecos.py` tem um `_nome(p, estado)` por adereço.
- `comportamento.py`: entrega de item solto devagar perto dele (`ENTREGA_MAX`, `_entregar_*`);
  arremesso (`JOGADA_FORTE`, fala `jogado`, freio de hélice `FREIO_CHANCE`); cutucadas
  (`_cutucadas`, a 7ª diz `easter`); sono (`_sono`); `estado_rede`; cena `GUARDAR` recolhe o
  esquecido no chão há 40 s.
- `mundo.py`: `voar_para` (voo livre), saída pelo topo (atualização), estado `"helice"`.
- `cenas.py`: `PASSEIO_VOANDO`, `GUARDAR`, cena de atualização (sobe pelo topo e volta na caixa).
- `ocasioes.py`: `ROTINA` (faixas do dia, uma vez por dia, lembradas em `config.rotina`).
- `config.py`: `Config` + `carregar_config` que confere campo a campo.
- `rede.py`: `montar_anuncio`/`ler_anuncio` (id, nome, pc, porta, estado); `Par`;
  `comp.definir_rede([(id, rótulo, estado)])`; falas `rede_<estado>`.
- `falas_desktop.md`: grupos `## nome`; raridades em `falas.py` (`EASTER_EGG`, `RARA`...).

## Abordagens consideradas

- **1. Chapéu no corpo, segredos em tabela no código (escolhida).** Desenho em
  `corpo.desenhar_blip` logo depois da cabeça, com mola própria; chapéu solto é um adereço comum;
  `memoria.py`, `datas.py` e `segredos.py` em Python puro e testável; chapéu no anúncio da rede.
  Chapéus novos saem em atualizações, que já são automáticas.
- **2. Chapéus e segredos em arquivo (SVG + tabela editável).** Descartada: o arquivo fica ao
  lado do .exe e entrega todos os segredos; SVG destoa do traço desenhado em código; e, como os
  chapéus saem em atualizações, não há ganho.
- **3. Chapéu como item que gruda na cabeça.** Descartada: não acompanha achatar/esticar nem
  resolve as antenas — vira adesivo, contra o capricho do resto do Blip.

## O primeiro lote

| Chapéu (`id`) | Como se ganha | Exercita |
|---|---|---|
| Gorro de Natal (`gorro_natal`) | Estar com o Blip aberto entre 24 e 26/12 | data |
| Cone de Ano Novo (`cone_ano_novo`) | Estar com o Blip aberto em 31/12 ou 1/1 | data |
| Boné "não me cutuque" (`bone_cutuque`) | A 7ª cutucada seguida (o easter egg que já existe) | evento único |
| Touca de dormir (`touca`) | Ele dormir 30 min seguidos em 5 dias diferentes | tempo, vários dias |
| Coroa dourada (`coroa`) | 1 em 1000, sorteado uma vez por dia | sorte |

## O chapéu no corpo

### Desenho
- `desenho_chapeus.py`: um desenho por chapéu, em `u`, com a origem no **topo central da
  cabeça**. Cada um precisa ler bem no tamanho Pequeno (48 px).
- `corpo.desenhar_blip` desenha o chapéu **depois da cabeça e antes do adereço na mão**, dentro
  do mesmo transform: acompanha `R.sx`/`R.sy` (achatar/esticar ancorado em `CAB_BASE`), `R.virar`
  e o `bob`.
- **Antenas**: com chapéu, ficam escondidas debaixo dele. Quando o chapéu sai, elas saltam de
  volta com uma mola (um "boing").
- **Hélice**: nunca aparece junto com o chapéu na cabeça (ver Voo).

### Física na cabeça
- Uma mola vertical e uma de inclinação (`mola.py`) fazem o chapéu atrasar e quicar: no pulo, ao
  pousar, no susto. O deslocamento é pequeno (o chapéu não sai do lugar com isso).
- Dormindo, o chapéu escorrega um pouco para a frente.
- A área clicável do Blip ganha a área do chapéu (para dar para puxá-lo), mas só ela, sem margem
  além do desenho.

### Cair e ser recolhido
- **Jogado para cima** (arremesso com velocidade vertical para cima acima de um limite, a definir
  no plano junto com `JOGADA_FORTE`): o chapéu se solta no começo do voo, vira um adereço
  **Chapéu** com a velocidade do arremesso e cai pela física de `_Assenta`. As antenas saltam.
- Depois que o Blip volta ao chão e se recompõe (alguns segundos, sem cena ativa), ele **vai até o
  chapéu, pega e põe de novo**. Usa a mesma mecânica de andar até o objeto e pegar da cena
  `GUARDAR`, mas sem esperar os 40 s, e o final é vestir, não guardar.
- **Puxado pelo dono**: arrastar a partir do chapéu tira o chapéu, que vira o adereço na mão do
  cursor. Solto longe dele, cai no chão; vale a regra de recolher só se não houver outro chapéu
  na cabeça.

### Voo
- **Voo por vontade própria** (`PASSEIO_VOANDO`, outros voos livres de cena): antes da hélice
  aparecer, ele **tira o chapéu com a mão** e segura durante o voo (desenhado pelo caminho de
  `na_mao`). Ao pousar, põe de volta e a hélice dá lugar às antenas (escondidas pelo chapéu).
- **Freio de hélice depois de um arremesso**: o chapéu já caiu, nada a fazer.
- **Subida da atualização**: segura o chapéu como no voo; volta na caixa já de chapéu.

## Escolher e ganhar chapéus

### Inventário
- Chapéus desbloqueados aparecem no carrossel **depois dos itens**, um por célula, com o
  desenho do chapéu. Os ainda trancados **não aparecem** (sem "???"; o total muda a cada versão).
- O chapéu na cabeça dele não aparece no inventário (é como um item que está "fora").
- **Dar um chapéu**: puxar do inventário e soltar devagar em cima dele (a regra de entrega que já
  existe). Ele veste; o que estava na cabeça volta para o inventário com um pop.
- Jogado com força, o chapéu só cai no chão como objeto. Esquecido no chão por 40 s: se ele está
  sem chapéu, recolhe vestindo; se está com outro, guarda (cena `GUARDAR` atual).

### O dono escolhe, com exceções
- No dia a dia ele usa **o chapéu que o dono deu por último** (`chapeu_dono`). Sem nenhum, fica
  sem chapéu.
- **Na data especial**, na primeira vez que fica livre no dia, ele aparece com o chapéu da data:
  troca escondida numa cena curta (comemora, o chapéu dá um pop na cabeça). Passada a data, volta
  para o `chapeu_dono`. Se o dono der outro chapéu durante a data, vale o do dono até o fim do dia.
- **De vez em quando ele troca sozinho** (evento raro, só com 2+ chapéus): tira o atual, guarda
  com um pop, veste outro e comenta. No dia seguinte volta ao `chapeu_dono`.

### Ganhar um chapéu
- **Cena de chapéu novo**: ele para, olha para cima, o chapéu cai do céu na cabeça (a coroa cai
  um pouco longe e ele vai buscar), comemora e diz uma fala enigmática do grupo
  `chapeu_novo_<id>` ("...tinha alguma coisa na minha cabeça?"). Nunca explica como ganhou.
- O chapéu novo passa a ser o que está na cabeça, mas não muda o `chapeu_dono` (no dia seguinte
  volta ao do dono, até o dono dar o novo).
- Respeita **tela cheia** (espera ela acabar) e **silenciado** (cena sem balão). Se o momento não
  dá (cena ativa, arrastado, dormindo), o prêmio fica **pendente** e a cena roda na próxima vez que
  ele estiver livre.

## Memória

### O que ele guarda
`memoria.py`, Python puro. Contadores no `config.json` (campo `memoria`, dicionário de
`str → int`; chave desconhecida é descartada, valor estranho volta a 0):

| Contador | Conta |
|---|---|
| `arremessos` | vezes que foi jogado (acima de `JOGADA_FORTE`) |
| `cutucadas` | cutucadas, somando todos os dias |
| `carinhos` | carinhos |
| `manobras` | manobras de skate (na pista e fora dela) |
| `dias` | dias diferentes em que o Blip abriu (com `ultimo_dia`, em ordinal da data) |
| `cartas` | cartas, caixas e aviõezinhos recebidos pela rede |
| `sono_seguido_s` | maior sono seguido, em segundos |
| `dias_sono_longo` | dias diferentes em que dormiu 30 min seguidos (com o dia do último, para contar cada dia uma vez) |

(`manobras` e `cartas` não ganham chapéu nesta versão, mas já contam, para os chapéus das
próximas não começarem do zero.)

### Ele comenta
- Em marcos (ex.: 10, 50, 100, 500 arremessos; 7, 30, 100, 365 dias), na próxima vez que ficar
  livre, ele comenta com uma fala do grupo `memoria_<contador>` que leva o número
  ("Quinquagésima vez que você me joga. Estou contando."). Um comentário de marco por vez, com
  folga entre eles.
- A lista de marcos fica numa tabela em `memoria.py`; um marco já comentado é lembrado (para não
  repetir depois de reabrir).

### Salvar
- Salva junto com o resto da config, sem escrever no disco a cada incremento: no máximo a cada
  poucos segundos com mudança, e ao fechar.

## Segredos

`segredos.py`, Python puro. Uma tabela de `Segredo(id, premio, condicao)`:
- `premio`: por enquanto `("chapeu", id_do_chapeu)`; o formato já admite outros tipos.
- `condicao(memoria, agora, evento) -> bool`: função pura. `agora` é a data e hora local
  injetada (para testar o Natal em qualquer dia); `evento` é o que acabou de acontecer (ex.:
  `"cutucada_7"`) ou `None` na checagem periódica.
- Checado quando um evento relevante acontece e uma vez por minuto. Segredo já ganho não é checado
  de novo.
- **Coroa**: o sorteio de 1 em 1000 acontece uma vez por dia, na primeira checagem do dia (o dia
  do último sorteio fica em `memoria`). Ganhar não depende de estar livre: se cair, vira pendente.

### Datas
`datas.py`, Python puro: `datas_de(dia) -> lista de datas especiais ativas`. Nesta versão, Natal
(24–26/12) e Ano Novo (31/12–1/1, cruzando o ano). O formato admite datas móveis (a Páscoa, e
com ela o Carnaval, entram na próxima versão).

### Onde fica o que foi ganho
`config.json`:
- `chapeus`: lista dos ids ganhos (id desconhecido para esta versão é mantido, para não perder
  nada se o dono voltar a uma versão antiga e depois atualizar);
- `chapeu_dono`: o que o dono deu por último (`""` = nenhum);
- `pendentes`: prêmios ganhos que ainda não tiveram a cena;
- `chapeu_cabeca` + `chapeu_cabeca_dia`: o chapéu que está na cabeça agora e o dia em que ele
  entrou lá (decisão minha). Ao reabrir **no mesmo dia**, ele volta com esse chapéu (o da data,
  o recém-ganho, o que ele trocou sozinho). Em **outro dia**, volta ao `chapeu_dono`, ou ao da
  data, se for uma data especial. A cena da data só roda uma vez por dia: o dia em que rodou fica
  em `memoria`, como a rotina.

### Tirar o chapéu de propósito
Decisão minha: o dono puxa o chapéu da cabeça e o **solta no inventário** → o chapéu volta para
o inventário e `chapeu_dono` vira `""` (o dono quer o Blip sem chapéu). Ele não recolhe nada. Já
um chapéu largado no chão segue as regras de recolher.

## Rede

- O anúncio ganha `"chapeu": "<id>"` (só se ele estiver de chapéu na cabeça). Conferido como texto
  curto (letras minúsculas, dígitos e `_`, até 24); fora disso é ignorado. Blip antigo ignora a
  chave.
- `Par` ganha `chapeu`. Quando o chapéu de um vizinho muda (ou aparece pela primeira vez), o Blip
  pode comentar, com a mesma chance e folga dos comentários `rede_<estado>`:
  - **um chapéu que ele também tem**: `rede_chapeu_igual` ("O Blip da Ana está de gorro também.");
  - **um chapéu conhecido que ele não tem**: a **pista** do grupo `pista_<id>`, torta e curta
    ("Dizem que em dezembro cai coisa do céu."). No máximo uma pista por chapéu por dia;
  - **um chapéu que esta versão não conhece**: `rede_chapeu_novo` ("Que chapéu é esse? Nunca
    vi."). Puxa a vontade de atualizar sem dizer isso.
- Só o id do chapéu viaja; nada da memória nem da lista de chapéus.

## Falas novas (`falas_desktop.md`)

`chapeu_novo_<id>`, `chapeu_caiu`, `chapeu_de_volta`, `chapeu_troca`, `chapeu_data_<id>`,
`memoria_<contador>` (com o número), `rede_chapeu_igual`, `rede_chapeu_novo`, `pista_<id>`.
As pistas ficam no arquivo editável. São tortas o bastante para não estragar a surpresa de quem
abre o arquivo por curiosidade.

## Roteiro (próximas versões, não nesta)

Datas: Carnaval (máscara com pluma), Páscoa (orelhas de coelho), Festa Junina (palha, junho todo),
Dia das Crianças (chapéu de jornal), Halloween (bruxa), aniversário do Blip (coroinha de festa).
Segredos: capacete (25 arremessos), boné para trás (50 manobras), cartola (30 dias), gorro de
pirata (3:33 da madrugada), laço (presente recebido pela rede), auréola (círculo em volta dele
com o rabisco). Mandar chapéu de presente pelo correio.

## Testes

- `memoria`, `segredos`, `datas`: funções puras com relógio injetado (Natal, virada do ano,
  coroa com sorteio injetado, sono de 30 min em 5 dias diferentes e dois sonos no mesmo dia
  contando um, 7ª cutucada).
- `config`: campos novos conferidos um a um; config antiga continua valendo; id desconhecido em
  `chapeus` é mantido.
- `rede`: anúncio com e sem chapéu, chapéu malformado ignorado, Blip antigo (sem a chave).
- `corpo`: desenhar com cada chapéu, com e sem achatar, sem erro (como os testes atuais).
- `comportamento`: arremesso para cima solta o chapéu; ele recolhe e veste; entrega de chapéu
  troca e devolve o antigo ao inventário; voo livre tira e repõe; prêmio pendente roda quando fica
  livre; data especial veste o chapéu da data e devolve o do dono no dia seguinte.

## Decisões deixadas para quem constrói

- Os números de física (molas do chapéu, limite do "jogado para cima", folgas dos comentários)
  e o desenho de cada chapéu.
- Como o inventário identifica os chapéus (uma fábrica por chapéu ou um `Chapeu` com o modelo no
  estado), desde que o desenho venha de `desenho_chapeus.py` nos dois lugares (cabeça e chão).
- Onde exatamente a checagem de segredos e o salvamento da memória se penduram no `app.py`.
