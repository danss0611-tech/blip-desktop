# Entradas do dia e primeira vez — plano

> Para quem vai aplicar: este plano está pronto para ser aplicado **de uma vez, sem pausa**.
> As perguntas já foram decididas (seção "Decisões"). Não pare para perguntar: quando algo do
> código não bater com o que está escrito aqui, escolha o caminho mais simples que cumpra as
> regras do `CLAUDE.md` e a seção "Como não ficar chato", anote em
> `docs/superpowers/decisoes-repaginacao.md` (o quê — por quê — o que custa se estiver errado)
> e siga. Em cada tarefa: teste que falha primeiro (com semente), depois a mudança,
> `python -m pytest tests -q` verde e um commit pequeno em português. Mudança visual: conferir
> com `ferramentas/folha.py` (GIF) antes do commit.

**Origem:** conversa de 2026-12-13 ("Abertura do blip"). Ideias anotadas em
`docs/superpowers/ideias.md`, seção "Entradas e primeira vez". Retoma o C10 da
`docs/analise-experiencia.md` (a primeira abertura não pergunta quanto ele se mexe nem mostra o
Ctrl+Alt+B) e a linha "Primeira abertura do dia" da seção "Rotina: o que falta".

**Pré-requisitos e ordem com os outros planos:**
- Continuidade, Task 1 (fases, `fase.py`) **commitada** antes de começar. Ela mexe em
  `comportamento.py` e `diretor.py`, que este plano também toca.
- Este plano pode rodar **antes** das Tasks 2–6 da continuidade. Ele deixa dois ganchos para
  ela (ver "Ganchos com a continuidade"): itens liberados pela progressão e a fala de
  reencontro depois de dias fora.

---

## O problema de hoje (conferido em 2026-12-13)

- **A caixa cai toda vez que o app abre.** `app.py:666` chama `comp.abrir_caixa()` sempre.
  `caixa.py`: ela cai do alto, quica, começa a se mexer aos 2 s e abre sozinha aos 7 s
  (`MEXER_S`, `ABRIR_S`), espalhando isopor rosa. Num PC de escritório o Blip abre todo dia com
  o Windows: na segunda semana é a mesma cena de 7 s pela 10ª vez, na hora em que a pessoa está
  abrindo o trabalho.
- **A entrada não muda nunca.** Mesma cena, mesma duração, mesmo lugar (centro da área,
  `comportamento.py:1947`). Ele parece um programa abrindo, não um bicho chegando.
- **A primeira vez é um formulário.** `janela_primeira_vez.py`: janela comum do Windows com 2
  perguntas (programa e rede), mais idioma se houver mais de um. Não mostra o Ctrl+Alt+B, não
  pergunta quanto ele se mexe (`Config.agitacao`: calmo, normal, agitado) e aparece **junto**
  com a caixa caindo, competindo com ela.
- **A caixa perde o sentido.** Ela já é usada para coisa nova (pista do skate, item que vai
  chegar pela progressão, versão nova: `atualizou`). Caindo todo dia, deixa de ser notícia.

## O que este plano faz

**Parte 1 — base das entradas**
1. `entradas.py`: o sorteio da entrada de cada abertura, com histórico salvo (Task 1).
2. As 4 entradas normais e a troca da caixa diária por elas (Task 2).
3. Quieto, clique que pula e reabertura rápida (Task 3).

**Parte 2 — primeira vez**
4. A caixa da primeira vez com ele desligado dentro (Task 4).
5. Ligar e projetar: logo, apresentação e configurações (Task 5).
6. Recolher a projeção e acordar (Task 6).

**Parte 3 — especiais, lote 1** (só peças que já existem, mais o cobertor)
7. De fininho, tropeção, aquecimento (Task 7).
8. Varrendo, perícia com a lupa, lendo e andando (Task 8).
9. Cobertor + café de manhã, turno da noite (Task 9).

**Parte 4 — especiais, lote 2** (peças novas ou mais arriscadas)
10. Batendo ponto (Task 10).
11. Atrasado de skate, pendurado na pipa, descendo de balão (Task 11).
12. Avião de papel gigante cruzando os monitores (Task 12).
13. A caixa só em ocasião (Task 13).
14. Conferência (Task 14).

---

## Como não ficar chato (vale para toda decisão daqui)

Pedido da pessoa, com as palavras dela: **"não pode ser chato, deve haver variedade e não
repetição, deve parecer orgânico e não automatizado. Nunca repetir 2 vezes seguidas uma
entrada. Fazer uma entrada normal para que as legais sejam mais interessantes de ver."**

1. **Nunca a mesma entrada duas aberturas seguidas.** Vale para todas, normais incluídas: as
   normais são 4 variações justamente para isso. É invariante, com teste de propriedade (Task 1).
2. **A normal é a base.** A maioria das aberturas (uns 60–70%) é normal: curta (1,5–3 s) e
   discreta. É ela que faz a especial ser notícia. Especial todo dia vira rotina de novo.
3. **Sem padrão que dê para prever.** Nada de alternar normal/especial, nada de "toda
   segunda". A chance de especial **sobe** a cada normal seguida e volta ao início depois de uma
   especial: não há seca longa nem enxurrada.
4. **Especial não volta cedo.** Fora as 3 últimas especiais, e cada uma tem um intervalo mínimo
   em dias. A que a pessoa **ainda não viu** pesa mais, até todas terem saído uma vez.
5. **Combina com o momento.** O que pode sair depende da hora (manhã, tarde, noite), da
   agitação escolhida, de quantos monitores há e dos itens que a pessoa já tem. Cobertor só de
   manhã; nada agitado no "calmo".
6. **Variação dentro da mesma entrada.** Lado da tela, velocidade, pausas e olhares sorteados;
   a fala é sorteada entre várias do gatilho, e **1 em 3 vezes ele não fala nada** (onde a cena
   permitir). Duas vezes a mesma especial nunca são idênticas.
7. **Cabe no dia.** No máximo 2 especiais por dia. Abriu de novo menos de 30 min depois
   (reinício, atualização, travou): entrada rápida, sem cena.
8. **Nunca atrapalha.** Tela cheia, reunião, apresentação, "Não incomodar", Sossegar ou
   "silenciado": sem cena e sem balão, ele só aparece. Isso **não** gasta a especial (ela não
   entra no histórico). Clicar nele durante a entrada pula para o fim, limpo.

## Decisões

Registrar cada uma em `decisoes-repaginacao.md` ao aplicar.

1. **A caixa deixa de ser a entrada do dia.** Fica para a primeira vez e para ocasiões: versão
   nova, 14+ dias sem abrir, aniversário da instalação. — Repetida, ela perde a graça e o
   sentido de "chegou coisa nova". — Custo se errado: a pessoa sente falta; aí ela vira mais
   uma especial rara, com o mesmo intervalo das outras.
2. **Histórico no `config.json`, campo novo `entradas` (dict)**, validado como o `rotina`: as
   últimas 8 entradas (`id`, dia), o instante da última abertura, os ids já vistos, quantas
   especiais hoje. Não na `Memoria`, que só guarda inteiros. — Custo se errado: nenhum; valor
   inválido vira o padrão.
3. **Chance de especial:** base por agitação (calmo 0,20, normal 0,33, agitado 0,45), +0,12
   por normal seguida desde a última especial, teto 0,80. — Com "normal", dá ~1 especial a
   cada 3 aberturas, sem passar de 4 normais seguidas quase nunca. — Custo se errado: só gosto;
   são 4 números. Conferir com o simulador da Task 1.
4. **Peso da especial:** peso base da tabela × 3 se ainda não vista × (1 + dias desde a última
   vez / 7, até 2). Fora: as 3 últimas especiais e as que estão no intervalo mínimo.
5. **Sorteio próprio**, semeado do estado do rng compartilhado sem gastá-lo, como `fase.py` e
   `piscada.py` (outra constante de mistura). — A entrada não muda a sequência do diretor, das
   cenas e das falas; `test_rng_estavel.py` não pode mudar.
6. **Cenas de entrada são `Evento`s fora do `CATALOGO`**, registradas com `@cena`, como a
   `PISTA`. O diretor nunca as sorteia. Ficam num arquivo novo, `cenas_entrada.py`, para o
   `cenas.py` não crescer; ele é importado onde o `cenas.py` é, para registrar.
7. **Entrada com item só se a pessoa já tem o item.** Skate, pipa e balão entram no sorteio só
   se estão liberados (gancho com a progressão). Não pode estragar a descoberta de um item.
8. **Primeira vez espera o momento.** Se o app abrir pela primeira vez em tela cheia ou
   reunião, a caixa não cai até isso acabar. Antes de decidir qualquer entrada, esperar a
   primeira leitura dos sinais e da tela (até 1,5 s): hoje eles chegam 1×/s.
9. **Configurações da primeira vez com padrão seguro.** Fechar, Esc ou "Pular" nas
   configurações vale o que está marcado, e o marcado já é o seguro: rede desligada, programa
   ligado (como hoje), agitação normal. **Procurar versão nova** entra como opção nova
   (`procurar_versao`), **desligada** para quem instala agora (§2: nada sai do PC sem a pessoa
   ligar) e **ligada** para quem já usa (migração: campo ausente + `primeira_vez_feita` = ligado,
   para ninguém perder atualização). — Custo se errado: quem instala agora fica sem
   atualização automática até ligar; o texto da opção tem que deixar isso claro.
10. **A projeção é uma janela Qt de verdade** (sem borda, fundo translúcido, desenho de luz),
    com campos Qt de verdade dentro: Tab, Enter, Esc e leitor de tela funcionam. Ela pode pegar
    o foco: foi a pessoa que clicou para ligá-lo. Todo texto no `pt-BR.json`.

---

## Parte 1 — base das entradas

### Task 0: linha de base

- [x] `python -m pytest tests -q` e anotar o número. (1357 passando.)
- [x] Gerar o GIF de hoje da abertura com a `folha.py` (a caixa caindo), para comparar.
  (`folha.py entrada SAIDA.gif caixa`, modo novo; `ferramentas/saida/entradas/antes_caixa.gif`.)

### Task 1: `entradas.py` (o sorteio, sem Qt)

**Files:** criar `blip_desktop/entradas.py` e `tests/test_entradas.py`; mexer em
`blip_desktop/config.py` (campo `entradas` e validação) e `tests/test_config.py`.

```python
@dataclass(frozen=True)
class Entrada:
    id: str
    tipo: str                    # "normal" | "especial" | "ocasiao"
    periodos: frozenset          # {"manha", "tarde", "noite", "madrugada"}; vazio = qualquer
    agitacoes: frozenset         # em quais agitações pode sair
    peso: float = 1.0
    intervalo_dias: int = 0      # mínimo entre duas vezes (especiais)
    precisa: frozenset = frozenset()   # {"2_monitores", "item:skate", ...}

@dataclass
class Contexto:
    agora: float; hora: int; dia: int
    agitacao: str; quieto: bool; monitores: int
    liberados: frozenset         # itens que a pessoa já tem
    versao_nova: bool; dias_fora: int; aniversario: bool

class Entradas:
    def __init__(self, rng, dados: dict): ...
    def escolher(self, ctx: Contexto) -> str     # id; grava no histórico (menos quieto)
    def dados(self) -> dict                      # para salvar no config
```

**Ordem do `escolher`:**
1. `quieto` → `"aparecer"` (sem cena, sem fala). Não grava no histórico.
2. Ocasiões (Task 13): versão nova → `caixa_versao`; `dias_fora` ≥ 14 → `caixa_correio`;
   aniversário → `caixa_aniversario`. Até a Task 13, a versão nova continua como hoje.
3. Última abertura há menos de 30 min → `"rapida"` (normal curtinha: só aparece no lugar com
   uma piscada). Conta como normal para a regra 1: se a anterior foi `rapida`, usa outra
   normal.
4. Sorteia especial com a chance da Decisão 3, se ainda não saíram 2 hoje e há candidata.
5. Senão, normal: sorteio entre as 4, menos a da abertura anterior.

**Período:** manhã 5–12h, tarde 12–18h, noite 18–23h, madrugada 23–5h.

- [x] Testes primeiro (todos com semente):
  - **invariante:** 2.000 aberturas simuladas (horas, agitações e intervalos variados) e
    nenhuma entrada igual à anterior;
  - quieto devolve `aparecer` e não mexe no histórico;
  - especial não volta dentro das 3 últimas especiais nem do intervalo mínimo;
  - nunca mais de 2 especiais no mesmo dia;
  - 6 normais seguidas são raras (< 2% das sequências em 2.000 aberturas, agitação normal);
  - a não vista sai antes: em 60 dias simulados com 2 aberturas por dia, todas as especiais
    possíveis saem pelo menos uma vez;
  - período e agitação respeitados (cobertor nunca à tarde; nada `agitado` no calmo);
  - item não liberado nunca sai;
  - reabrir em 10 min dá `rapida`;
  - salvar e carregar preserva o histórico; dado corrompido vira o padrão;
  - criar `Entradas` e escolher não muda a sequência do rng compartilhado.
- [x] Acrescentar ao `ferramentas/simular.py` um modo `--entradas DIAS` que imprime a
  sequência e a contagem por id (sementes 1–3). Guardar a saída do "depois" na Task 14.
- [x] Commit: `feat: sorteio das entradas (variedade, sem repetir, histórico salvo)`.

A tabela de entradas começa só com as normais e `aparecer`/`rapida`; cada especial entra na
tabela na Task em que a cena dela fica pronta.

### Task 2: as 4 entradas normais

**Files:** criar `blip_desktop/cenas_entrada.py` e `tests/test_cenas_entrada.py`; mexer em
`blip_desktop/diretor.py` (só os `Evento`s novos, fora do `CATALOGO`),
`blip_desktop/comportamento.py` (trocar o `abrir_caixa` por `abrir(ctx)`), `blip_desktop/app.py`
(montar o `Contexto` e salvar `entradas`), `falas_desktop.md` e testes da abertura.

| id | O que acontece | Duração | Fala |
|---|---|---|---|
| `subir` | sobe pela borda de baixo, como o `_chegar("abrir")` de hoje, em x sorteado no terço do meio | ~1,5 s | `abrir`, 1 em 2 |
| `acordar` | já está no lugar, sentado com a cara `DORMINDO`; o LED acende, pisca devagar, ele se espreguiça e levanta | ~3 s | `entrada_acordar`, 1 em 3 |
| `espiar` | espia da borda lateral (lado sorteado) e entra andando até um x sorteado | ~2,5 s | nenhuma |
| `descer` | desce de hélice do alto, devagar, e pousa | ~2,5 s | `entrada_descer`, 1 em 3 |

- **O `Comportamento` não cresce:** ele só ganha `abrir(entrada: str)`, que põe a cena da
  entrada para rodar (ou o `_chegar` de hoje, para `subir`), e o `_chegada` passa a valer
  enquanto a cena de entrada roda (para o diretor não sortear nada por cima). O sorteio e o
  histórico ficam no `Entradas`; o app monta o `Contexto`, chama `escolher` e salva.
- Se o `mundo` não deixa começar fora da área (para `espiar`), acrescentar `mundo.entrar(lado)`
  com teste, no mesmo commit.
- Falas novas na voz dele (Bíblia no topo do `falas_desktop.md`): seco, curto, egoísta; nada
  de "bom dia" fora do gatilho de manhã. Linha na tabela de gatilhos com o estado (cara, pose).
- [x] Testes primeiro: cada cena termina limpa (`test_cada_cena_termina` cobre as novas);
  `abrir` com cada id deixa ele no chão, visível, sem cena, em até 6 s; o diretor não sorteia
  nada durante a entrada; a abertura não cai mais na caixa (`caixa is None`).
- [x] GIF de cada uma com a `folha.py`.
- [x] Commit: `feat: entradas normais no lugar da caixa diária`.

### Task 3: quieto, clique que pula e reabertura

**Files:** `blip_desktop/comportamento.py` (só ligações), `blip_desktop/app.py`, testes.

- A decisão da entrada espera a primeira leitura de tela e sinais (até 1,5 s, Decisão 8).
  `quieto` = tela cheia, `recolhimento.quieto` (reunião, apresentação, "Não incomodar"),
  Sossegar ou silenciado.
- Se ficar quieto **no meio** de uma entrada (entrou em tela cheia): a cena cancela como as
  outras (`_esconder_tela_cheia`), sem fala.
- Clique nele durante a entrada: a cena cancela, os adereços somem com o "pop" de sempre e ele
  fica no chão. Sem fala de reclamação (foi a pessoa que quis pular).
- [x] Testes primeiro: abrir em tela cheia → `aparecer`, nenhuma fala; abrir com reunião →
  igual; clique no meio de cada entrada → fim limpo em até 0,5 s; reabrir em 10 min → `rapida`.
- [x] Commit: `feat: entrada respeita o quieto e o clique pula`.

---

## Parte 2 — primeira vez

Só roda com `primeira_vez_feita = False`. Quem já usa nunca vê. O `admin.py` (config
separada) ganha o comando "rever a primeira vez", que zera esse campo na config dele.

A lógica é um sistema próprio, `blip_desktop/primeira_vez.py` (sem Qt), uma máquina de
estados com `passo(dt, ...)` e avisos:

```
caixa_caindo → desligado → ligando → logo → apresentacao → opcoes → recolhendo → acordando → feito
```

A janela Qt (`janela_projecao.py`, no lugar da `janela_primeira_vez.py`) só desenha o estado e
devolve cliques e escolhas. A `JanelaPrimeiraVez` de hoje sai depois que a nova cobrir os
mesmos testes (`tests/test_janela_primeira_vez.py` migra).

### Task 4: a caixa com ele desligado

**Files:** criar `blip_desktop/primeira_vez.py` e `tests/test_primeira_vez.py`; mexer em
`blip_desktop/caixa.py` (modo "sem pulo": abre e não solta o Blip), `blip_desktop/rosto.py`
(`Humor.DESLIGADO`: visor apagado, sem olhos), `blip_desktop/corpo.py` ou `animacao.py`
(pose sentado e caído, LED apagado), `blip_desktop/comportamento.py` (ligação),
`blip_desktop/app.py`, `blip_desktop/bandeja.py` ("Ligar o Blip"), `pt-BR.json`.

- A caixa cai uma vez (a de hoje, `caixa.py`), abre sozinha ou no clique e, em vez de ele
  pular, ele aparece **sentado dentro, desligado**: visor apagado, LED apagado, sem respirar,
  sem piscar, sem micro, sem fala. O diretor, as ocasiões e o sono ficam parados até o `feito`.
- Sem clique por 15 s: o LED pisca devagar (1 vez a cada 3 s). Nada mais: sem balão, sem
  pulo, sem lembrete que cresce.
- A bandeja mostra "Ligar o Blip" no topo enquanto ele está desligado (faz o mesmo que o
  clique).
- [x] Testes primeiro: desligado não fala, não sorteia, não dorme e não anda em 10 min
  simulados; o LED só pisca depois de 15 s; o clique (ou a bandeja) vai para `ligando`; com
  `primeira_vez_feita = True` nada disso acontece.
- [x] GIF: caixa caindo, abrindo, ele desligado, LED piscando.
- [x] Commit: `feat: primeira vez, ele chega desligado na caixa`.

### Task 5: ligar e projetar

**Files:** `blip_desktop/primeira_vez.py`, criar `blip_desktop/janela_projecao.py`,
`blip_desktop/desenho_logo.py` (só desenho) e `tests/test_janela_projecao.py`; mexer em
`blip_desktop/config.py` (`procurar_versao`, Decisão 9), `blip_desktop/app.py`
(o atualizador respeita `procurar_versao`), `blip_desktop/janela_opcoes.py` (a mesma opção lá)
e `pt-BR.json`.

- **Ligando (~1,2 s):** o LED acende, o visor mostra `Humor.CARREGANDO` (já existe), ele se
  ajeita sentado. Um feixe de luz sobe do LED e abre o painel acima dele.
- **Logo (até 2 s), desenhada em código, sem imagem nem vídeo:** a palavra **blip** em
  minúsculas, geométrica e arredondada. O pingo do **i** é o LED dele: acende primeiro, solta
  um anel de radar (o "blip"), e as letras aparecem da esquerda para a direita com uma escala
  leve; segura 0,6 s e dissolve. Cores e contorno seguem o `docs/estilo-visual.md`. Nada que
  lembre logo de terceiros. Botão "Pular" visível desde o começo.
- **Apresentação (3 telas curtas, na voz dele):** o texto aparece letra a letra, como no
  balão; "Avançar" e "Pular". Textos no `pt-BR.json` (`primeira.apresenta.1..3`), escritos
  seguindo a Bíblia do `falas_desktop.md`: ele se apresenta, diz que mora ali agora e que
  antes tem umas regras "suas, não minhas". Sem tom de tutorial, sem emoji.
- **Configurações (uma tela, sem rolagem):**
  - idioma (só com mais de um, como hoje);
  - "Posso ver que tipo de programa está na frente?" (`ler_programa`), com a dica de hoje;
  - "Quanto eu me mexo": três escolhas lado a lado, **Calmo / Normal / Agitado**
    (`agitacao`), cada uma com uma frase curta dele;
  - "Achar outros Blips na rede local" (`rede_ligada`, desmarcado);
  - "Procurar versão nova sozinho" (`procurar_versao`, desmarcado, Decisão 9);
  - duas dicas fixas embaixo: **Ctrl+Alt+B esconde e traz de volta** e **clique nele para
    acalmar**; e a linha de hoje: "Dá para mudar tudo depois em Opções".
  - "Pronto" (padrão do Enter). Fechar ou Esc: vale o marcado (seguro).
- Cada escolha passa pelo `Aplicador.mudar` de hoje (grava e aplica na hora).
- **Peso (§5):** a projeção só pinta enquanto anima; parada nas configurações, não redesenha.
- [x] Testes primeiro: a máquina passa logo → apresentação → opções com "Avançar" e salta
  com "Pular"; Esc nas opções grava o marcado e vai para `recolhendo`; cada campo chama o
  `ao_mudar`; `procurar_versao` desligado não deixa o atualizador procurar; migração: config
  antiga com `primeira_vez_feita` e sem `procurar_versao` fica ligada; todo texto da janela vem
  do `pt-BR.json` (teste que procura string visível no código Qt, se já existir um assim;
  senão, conferir na leitura).
- [x] GIF da logo e PNG de cada tela com a `folha.py` (acrescentar o modo, se faltar).
- [x] Commit: `feat: primeira vez, logo, apresentação e configurações na projeção`.

### Task 6: recolher e acordar

**Files:** `blip_desktop/primeira_vez.py`, `blip_desktop/janela_projecao.py`,
`blip_desktop/comportamento.py` (ligação), `falas_desktop.md`.

- O painel encolhe de volta para o LED (~0,6 s), o feixe some, a caixa some com o isopor
  (como hoje). Ele levanta, se espreguiça, pisca e diz `primeira_acordou` (cara `normal` ou
  `piscadela`; a fala bate com ele recém-ligado: nada de "bom dia" fixo, nada de "de novo").
- Só aqui grava `primeira_vez_feita = True`. Se o app fechar no meio, a próxima abertura
  começa a primeira vez de novo, do começo.
- A primeira entrada do dia seguinte já usa o `Entradas` normalmente; `acordar` não pode ser a
  primeira escolha depois da primeira vez (seria repetir o que ele acabou de fazer): gravar
  `primeira_vez` no histórico como uma entrada.
- [x] Testes primeiro: depois do `feito`, diretor e ocasiões voltam; fechar no meio não grava;
  a próxima abertura não é `acordar`.
- [x] Ver no app de verdade com `python ferramentas/admin.py` ("rever a primeira vez").
- [x] Commit: `feat: primeira vez, a projeção recolhe e ele acorda`.

---

## Parte 3 — especiais, lote 1

Cada especial: cena em `cenas_entrada.py`, linha na tabela do `entradas.py`, falas no
`falas_desktop.md` (gatilho próprio, linha na tabela de gatilhos com cara e pose), GIF na
`folha.py`, teste de fim limpo e de clique que pula. **Regra 4.1 do `CLAUDE.md`:** reler cada
fala contra o que o corpo, a cara e a tela mostram no instante do `dizer`.

Valores sugeridos (ajustar só se o simulador da Task 1 mostrar algo estranho):

| id | Período | Agitação | Peso | Intervalo | Precisa |
|---|---|---|---|---|---|
| `fininho` | qualquer | todas | 1,2 | 3 dias | — |
| `tropecao` | qualquer | normal, agitado | 1,0 | 4 dias | — |
| `aquecimento` | manhã | todas | 1,0 | 4 dias | — |
| `varrendo` | qualquer | todas | 1,2 | 3 dias | — |
| `pericia` | tarde | todas | 1,0 | 4 dias | — |
| `lendo` | qualquer | todas | 1,0 | 4 dias | `item:livro` |
| `cobertor` | manhã | todas | 1,4 | 3 dias | — |
| `noite` | noite, madrugada | todas | 1,0 | 4 dias | — |

### Task 7: de fininho, tropeção, aquecimento

- **`fininho`:** entra pela lateral na ponta dos pés (passo lento, corpo baixo), olha para
  os dois lados, se ajeita no lugar e fica parado como se sempre estivesse ali. Pensamento
  `~Ninguém percebeu~` (`entrada_fininho`), 2 em 3. É a especial que serve ao "calmo".
- **`tropecao`:** entra andando normal, tropeça na borda de baixo (o mundo já tem o chão),
  cai de cara, levanta rápido, olha para o cursor: `entrada_tropecao` ("Não viu nada."), cara
  `atento`.
- **`aquecimento`:** sobe pela borda, alonga (o `_espreguicar` e mais dois movimentos),
  sacode os braços como quem vai pegar no pesado e senta. `entrada_aquecimento`: algo como
  "Pronto. Cansei." Fala só no fim, nunca antes de ele parar.
- [x] Commit: `feat: entradas especiais de fininho, tropeção e aquecimento`.

### Task 8: varrendo, perícia, lendo e andando

- **`varrendo`** (ideia da pessoa): entra do canto varrendo (o adereço da cena `_vassoura`),
  varre por 3–5 s, para, olha para o cursor (`_olhar_cursor`), volta a varrer e pensa
  `~Tudo eu nessa casa~` (`entrada_varrendo`). A vassoura some com "pop" no fim.
- **`pericia`:** entra e examina o chão com a lupa (adereço da `_lupa`), devagar, e pensa
  `~Alguém mexeu aqui~` (`entrada_pericia`). A fala **brinca**, não afirma que leu nada (§2).
- **`lendo`:** entra andando com o livro aberto na frente do rosto, bate na borda da área
  (lado sorteado), olha em volta, vira e continua lendo uns passos; guarda o livro. Sem fala ou
  `~...~` curto. Usa o adereço da cena, não o livro da pessoa.
- [x] Commit: `feat: entradas especiais varrendo, perícia e lendo`.

### Task 9: cobertor + café, turno da noite

- **`cobertor`** (ideia da pessoa): sai do canto (lado sorteado) **ou** desce de hélice do alto
  (sorteio), enrolado num cobertor, com o café na mão (o `segurar("cafe")` de hoje), cara
  `SONOLENTO`. Para no meio, olha para o cursor: `entrada_cobertor`, "Bom dia.| Não liga não,
  só tô passando." Aí **sai** pela borda do outro lado e volta sem cobertor e sem café, com a
  entrada `espiar`. A fala bate com a ação: ele estava mesmo só passando.
  - Desenho novo: o cobertor (camada sobre o corpo, no estilo do `docs/estilo-visual.md`;
    a cabeça e a antena ficam de fora; o chapéu do dia, se houver, fica por cima).
  - Fala só de manhã (o período garante; o teste confere).
- **`noite`:** entra devagar segurando a caneca, boceja, senta: `entrada_noite`, algo como
  "Turno da noite, é?| Tá." Nada de "você ainda aqui" (ele pode estar abrindo pela primeira
  vez naquela noite: regra 4.1, fala × ambiente). Não usa a touca, que é um chapéu da coleção.
- [x] Commit: `feat: entradas especiais com cobertor de manhã e turno da noite`.

---

## Parte 4 — especiais, lote 2

| id | Período | Agitação | Peso | Intervalo | Precisa |
|---|---|---|---|---|---|
| `ponto` | manhã | todas | 1,2 | 3 dias | — |
| `skate` | manhã | normal, agitado | 1,0 | 5 dias | `item:skate` |
| `pipa` | manhã, tarde | normal, agitado | 0,8 | 5 dias | `item:pipa` |
| `balao` | qualquer | todas | 0,8 | 5 dias | `item:balao` |
| `aviao` | qualquer | normal, agitado | 1,0 | 6 dias | — |

### Task 10: batendo ponto

- Um relógio de ponto aparece no canto do chão (adereço de cena, desenho novo, fora do
  inventário, como o `Chapeu` fora do `FABRICAS`). Ele entra, tira o cartão, enfia, *tec*
  (o relógio dá um tranco), guarda o cartão, e o relógio some com "pop".
  `entrada_ponto`: "Entrada registrada." (cara `orgulhoso`, 1 em 2 com fala).
- [x] Commit: `feat: entrada especial batendo ponto`.

### Task 11: skate, pipa, balão

- **`skate`:** entra de skate (adereço da cena, não o da pessoa) segurando o café, rápido;
  derrapa para frear, o café balança (sem derramar), desce do skate, que some.
  `entrada_skate`: "Não conta pra ninguém." Precisa do skate liberado (Decisão 7).
- **`pipa`:** desce pendurado na pipa, balançando, com cara `SONOLENTO`; pousa de cara no
  chão (cara `ERRO` rápido), levanta, a pipa some. `entrada_pipa`: "Era pra ser elegante."
- **`balao`:** desce devagar segurando o balão de festa; pousa, solta, e o balão sobe e some
  pelo alto. Sem fala, ou `~...~` olhando o balão ir.
- [x] Commit: `feat: entradas especiais de skate, pipa e balão`.

### Task 12: avião de papel gigante (a mais arriscada: por último)

- Ele atravessa de uma borda à outra **sentado dentro** de um avião de papel grande (uns 3
  lados de comprimento), com cara `FELIZ`/`ENCANTADO`, em ~3 s por monitor. Com 2 ou mais
  monitores lado a lado, passa por todos (ordem dos monitores; `mundo.saidas()` e
  `atravessar` dão o caminho). No fim, desce do avião perto do chão e o avião segue e sai pela
  borda.
- **Antes de desenhar, um teste de viabilidade (meio dia no máximo):** onde o avião é
  desenhado. Opções: a janela do Blip cresce durante a cena, ou o avião é um adereço com
  janela própria (`janela_adereco.py`) que acompanha o Blip. Escolher a que não pega clique
  fora do desenho (§1) e não faz a janela do Blip pular de tamanho. Anotar a escolha.
- Em agitação "calmo" não sai (tabela). Não sai em tela cheia (regra 8).
- `entrada_aviao`: opcional, `~Uhuu~`-tipo curto em pensamento, sem grito.
- [x] Commit: `feat: entrada especial no avião de papel gigante`.

### Task 13: a caixa só em ocasião

**Files:** `blip_desktop/entradas.py`, `blip_desktop/comportamento.py` (o `abrir_caixa` vira
uma entrada `ocasiao`), `blip_desktop/memoria.py` ou `config.py` (dia da instalação),
`falas_desktop.md`.

- **`caixa_versao`:** a abertura depois de uma atualização (o `anunciar_versao` de hoje)
  continua na caixa, com a fala `atualizou`.
- **`caixa_correio`:** 14+ dias sem abrir (pelo `ultimo_dia` da `Memoria`): a caixa cai como
  se ele tivesse sido mandado pelo correio. Fala `entrada_correio` (sem contar os dias como
  acusação: "estranhar pode, cobrar não", como na continuidade).
- **`caixa_aniversario`:** no dia em que faz 1 ano (e cada ano) da primeira vez: a caixa com um
  chapéu dentro, se houver um chapéu de aniversário na coleção; senão, só a caixa e a fala.
  Gravar o dia da primeira vez na Task 6 (`dia_instalado`); quem já usa ganha o `ultimo_dia`
  mais antigo que houver como aproximação (ou nada: sem aniversário até ter a data).
- Ocasião vence especial e normal, mas também não repete: se a última foi caixa, a ocasião de
  correio espera a próxima abertura.
- [x] Testes primeiro: versão nova → caixa; 15 dias fora → caixa; 5 dias fora → não; a caixa
  nunca sai num dia comum.
- [x] Commit: `feat: a caixa só em versão nova, muito tempo fora e aniversário`.

### Task 14: conferência

- [x] `python ferramentas/simular.py --entradas 60` nas sementes 1–3, agitações calmo,
  normal e agitado. Anotar abaixo, em "Números": % de normais, maior sequência de normais,
  dias até todas as especiais saírem, repetidas seguidas (tem que ser 0).
- [x] Peso (§5): abrir o app e medir a CPU durante cada entrada e 30 s depois; a projeção
  parada nas configurações não pode passar do teto do parado.
- [x] Ver no app de verdade com `python ferramentas/admin.py`: acrescentar "forçar entrada X"
  e "rever a primeira vez". Abrir e fechar 10 vezes e conferir que não repete e não cansa.
- [x] Reler todas as falas novas em voz alta (regra 4.1).
- [x] `LEIA-ME.md`: uma frase vaga ("cada dia ele chega de um jeito") sem estragar a
  descoberta; `docs/ARQUITETURA.md`: `entradas.py`, `primeira_vez.py`, `cenas_entrada.py`,
  `janela_projecao.py`, `desenho_logo.py`; `CHANGELOG.md`.
- [x] `ideias.md`: mover "Entradas e primeira vez" para "Feito" e anotar o que ficou de fora.
- [x] `python -m pytest tests -q` verde.

---

## Ganchos com a continuidade

- **Itens liberados:** o `Contexto.liberados` vem de uma função só. Até a progressão existir,
  ela devolve todos os itens do `FABRICAS`. Quando a Task 4 da continuidade entrar, ela passa a
  devolver os liberados. Nada mais muda aqui.
- **Dias fora:** a Task 3 da continuidade diz `reencontro_dias` "na subida". Com este plano, a
  subida é a entrada do dia: com 3–13 dias fora, a entrada é `acordar` (ou outra normal se a
  anterior foi `acordar`) e a fala dela é `reencontro_dias`, no lugar da `entrada_acordar`. Com
  14+, `caixa_correio` (Task 13).
- **Item chegando na caixa (Task 4 da continuidade):** é outra caixa, na pausa, não na
  abertura. Não passa pelo `Entradas`.
- **Vínculo:** depois dele, `apegado` pode pesar um pouco mais as especiais brincalhonas
  (×1,2). Fica anotado; não faz parte deste plano.

## Pontos de atenção

1. **O `Comportamento` não cresce.** Ganha `abrir(entrada)` e as ligações da primeira vez.
   O resto mora em `entradas.py`, `primeira_vez.py` e `cenas_entrada.py`.
2. **O rng compartilhado não muda.** `test_rng_estavel.py` verde em toda tarefa.
3. **Migração é sagrada.** Quem já usa não vê a primeira vez, não perde opção, não perde
   atualização automática. Testar com um `config.json` antigo de verdade (o do `admin.py`).
4. **Teste do escritório (§1) em cada especial:** não cobre o que a pessoa usa por mais que o
   tempo da cena, não pega clique fora dele, some em tela cheia e reunião, passa num
   compartilhamento de tela com o chefe.
5. **Nada de terceiros (§4):** logo, falas e caras originais.

## Números

(Preencher na Task 0 e na Task 14.)

**Task 0 (antes, 2026-12-13):** 1357 testes passando. A abertura é sempre a caixa: cai do alto
em ~0,6 s, quica, fica parada, mexe aos 2 s e abre aos 7 s; ele pula para fora e fala `caixa`
(ou `abrir`); a caixa some aos ~11,2 s. Da criação ao Blip livre: ~12 s, todas as aberturas.

**Task 14 (depois, 2026-12-13):** 1688 testes passando.

Simulador (`python ferramentas/simular.py --entradas 60`, 60 dias de escritório, todos os itens
liberados, 1 monitor):

| Agitação | Semente | Aberturas | Normais | Maior seq. de normais | Repetidas seguidas | Especiais/dia (máx) | Todas as especiais saíram |
|---|---|---|---|---|---|---|---|
| calmo | 1 | 95 | 66% | 5 | 0 | 2 | não (falta `noite`) |
| calmo | 2 | 84 | 63% | 5 | 0 | 2 | não (falta `noite`) |
| calmo | 3 | 85 | 64% | 4 | 0 | 2 | não (falta `noite`) |
| normal | 1 | 95 | 56% | 4 | 0 | 2 | dia 56 |
| normal | 2 | 84 | 56% | 4 | 0 | 2 | dia 37 |
| normal | 3 | 85 | 60% | 3 | 0 | 2 | não (falta `noite`) |
| agitado | 1 | 95 | 51% | 4 | 0 | 2 | dia 48 |
| agitado | 2 | 84 | 50% | 4 | 0 | 2 | dia 44 |
| agitado | 3 | 85 | 53% | 3 | 0 | 2 | não (falta `noite`) |

A `noite` só pode sair à noite ou de madrugada, e o perfil do simulador abre à noite em ~15%
dos dias. No "normal" a normal ficou um pouco abaixo da meta (60–70%): baixar a chance de base
para 0,28 deixava o "normal" em 60–61%, mas o teste de propriedade "a não vista sai antes"
(a `noite` em 60 dias) passava ou não conforme a semente; ficou a chance da Task 1 e a ideia em
`ideias.md`.

Peso (app de verdade, `time.process_time` do processo, % de um núcleo, cada entrada forçada em
sequência): durante as cenas, 3–10% (subir 7,8, acordar 6,2, espiar 8,8, descer 8,7, rápida
3,1, fininho 6,7, tropeção 7,1, aquecimento 5,4, varrendo 9,6, perícia 6,9, lendo 9,0,
cobertor 8,6, noite 8,4, ponto 8,1, skate 8,2, pipa 7,7, balão 8,9, avião 9,9; caixa do
correio 13,7, a caixa de antes). Parado 30 s depois: 4,7%. A projeção parada nas opções
mediu 15,6% (o motor a 60 q/s por causa da caixa e a janela da caixa redesenhando todo quadro);
corrigido (`fix: a caixa parada da primeira vez deixa o relógio descansar`): 4,8–5,6%.

App de verdade, 10 aberturas seguidas (sorteio de verdade, um dia por abertura, de manhã):
pipa, espiar, tropeção, descer, aquecimento, espiar, subir, espiar, avião, descer. Nenhuma
repetida seguida, 6 normais em 10, todas terminam com ele visível e livre. (Feito por script
com config separada, sem o painel do `admin.py`; o `admin.py` ganhou "Forçar entrada" e "Rever
a primeira vez" na Task 6.)
