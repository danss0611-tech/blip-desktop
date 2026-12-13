# Falas de vigilância, insulto e coerência — plano de ajuste

> Para quem vai aplicar: siga as tarefas em ordem. Em cada uma, primeiro o teste que falha
> (em `tests/test_falas_coerencia.py`, que já tem a estrutura), depois a reescrita no
> `falas_desktop.md`, depois `python -m pytest tests -q` verde e um commit pequeno em português.
> Passos com caixinha (`- [ ]`).

**Origem:** `docs/analise-experiencia.md`, itens F1, F2 e F3 (e o Spotify do F9).

**Objetivo:** nenhuma fala do Blip pode soar como espionagem, fiscal de produtividade ou
insulto a quem a pessoa é. Num compartilhamento de tela com o chefe, tudo o que ele diz tem
que passar. De quebra, corrigir as falas que contradizem a hora, a cara ou o momento
(regra 4.1).

**A regra que vale para toda reescrita** (vai para a Bíblia na Task 1):
> Sobre o que a pessoa faz no PC, ele pode **imaginar**, **perguntar**, **apostar** ou **fingir
> que não liga**, nunca **constatar**. Nada de "eu vi", "eu li", "anotei", "tenho a lista",
> "eu vigio", e nada de número inventado dito como fato ("{12-47} abas", "Linha {2-40}"). Sobre
> o que fazem **com ele** (arremessar, arrastar, mirar tinta nele, cutucar), pode constatar e
> "anotar" à vontade: ali ele viu de verdade.

**Como reescrever:**
- A voz é a da Bíblia: seco, curto, egoísta, curioso, veredito no fim, até 4 linhas curtas.
- Zoa o que a pessoa faz, nunca quem ela é.
- Cada gatilho fica com **pelo menos** o mesmo número de falas que tinha. Os gatilhos `app_*`
  já repetem demais, então reescrever, não apagar sem pôr outra no lugar.
- Usar como régua as falas boas da análise: "Caí de pé.| Eu não tenho pé.| Caí de mim.",
  "Não tenho emoções.| Tenho opiniões. É pior.", "Bocejei.| Por solidariedade.".
- Não usar personagem, marca ou frase famosa de terceiros.
- Cara (`[nome]`) só das que existem (lista no topo do `falas_desktop.md`) e combinando com o
  sentido.

**Fora deste plano** (ficam para depois, estão na análise): gênero e artigo com `{nome}` (F6),
bordões repetidos e mais variedade nos `app_*` (F4), voz de tutorial e emoji no correio e na
rede (F5), camada de afeto (F7) e preparação para tradução (F8).

**Tech stack:** só texto (`falas_desktop.md`) e testes. Uma linha de código na Task 4.

---

## Task 1: a regra entra na Bíblia e no teste

**Files:** `falas_desktop.md` (topo), `tests/test_falas_coerencia.py`.

- [ ] Na Bíblia (parágrafo "Voz", no topo do `falas_desktop.md`), acrescentar a regra acima
  em duas ou três frases secas, no estilo do arquivo.
- [ ] No teste, criar três tabelas novas ao lado de `LEITURA_AFIRMADA`:

  ```python
  # gatilhos em que ele comenta o PC da pessoa (o que ela faz, não o que fazem com ele)
  OLHA_O_PC = ("app_*", "copiou_muito", "caps_lock", "voo", "pousou_longe", "lupa",
               "carta_lida", "aviao_chegou", "spotify", "easter", "papo")

  # nesses: constatar o que a pessoa faz é proibido
  CONSTATA = re.compile(r"\beu (vi|li|leio|vigio|anoto|anotei|conto|contei|sei onde)\b"
                        r"|\bt[ôo] (lendo|anotando)\b|\btenho a lista\b|\bj[áa] li\b"
                        r"|\bvi su[as]\b|\beu vejo tudo\b|\bsua cara\b|\bsuas abas\b")

  # em nenhum gatilho: zoar quem a pessoa é ou cobrar produtividade
  CONTRA_A_PESSOA = ["você continua igual", "diferente de você", "nada dura com você",
                     "mentiroso", "sabe ler", "só que não", "ou é fuga"]
  ```

  E três testes:
  - `test_nao_constata_o_que_a_pessoa_faz`: nas falas de `OLHA_O_PC`, `CONSTATA` não acha nada
    (texto normalizado como em `test_nenhuma_fala_afirma_que_leu`: minúsculas, sem `|`,
    linhas juntadas com " / ").
  - `test_sem_numero_inventado_sobre_o_pc`: nos `app_*`, em `copiou_muito` e em `caps_lock`,
    nenhuma fala tem `{` (número sorteado dito como fato). Os contadores de verdade
    (`{quantos}` da memória) estão em outros gatilhos e não entram.
  - `test_nao_zoa_quem_a_pessoa_e`: `CONTRA_A_PESSOA` em todas as falas.
- [ ] Acrescentar à `CONSTATA` o trecho `|\bfingir que não li\b`. "Vou fingir que não li"
  diz que leu. Não incluir `não li` sozinho: "Não li nada." é justamente a reescrita boa.
- [ ] Rodar e **confirmar que falham**. A regex pega as falas mecânicas da tabela da Task 2
  ("eu vi", "tô anotando", "tenho a lista", "sua cara"...). As de interpretação ("Essa
  vírgula.", "Tem um erro ali.", "Seus arquivos são suspeitos.", "Copiando de quem?") o teste
  não pega: elas entram pela tabela. Se a regex achar alguma fala fora da tabela, ela entra na
  reescrita, ou a regex é estreitada se a fala for sobre o que fazem com ele.
- [ ] Ainda sem commit: o commit sai junto com a Task 2, quando o teste fica verde.

## Task 2: reescrever as falas de vigilância

**Files:** `falas_desktop.md`.

Ids conforme `carregar_falas` hoje (o número é a ordem dentro do gatilho). A coluna "Por quê"
é para guiar a reescrita, não para copiar.

| Fala | Hoje | Por quê |
|---|---|---|
| `app_editor-2` | "Hum.\| Essa vírgula. Não vou dizer nada. Já disse." | Afirma que leu o texto |
| `app_editor-4` | "Apaga essa frase.\| Não. A outra. Todas, na verdade." | Idem |
| `app_editor-5` | "Tô lendo.\| Não para.\| Tá ficando interessante." | Idem, no presente |
| `app_editor-6` | "Erro de digitação.\| Linha {2-40}.\| Talvez." | Número inventado sobre o conteúdo |
| `app_navegador-1` | "Muitas abas.\| Eu conto. Você não." | Diz que conta o que não vê |
| `app_navegador-3` | "{12-47} abas.\| Você tem medo de fechar alguma?" | Número inventado (a pergunta é boa: manter) |
| `app_navegador-5` | "Esse site de novo?\| Eu tô anotando." | A pior do arquivo: histórico vigiado |
| `app_planilha-4` | "Célula {2-90}.\| Tem um erro ali.\| Ou não. Procura." | Sabotagem na frente do chefe |
| `app_chat-3` | "Falando de mim?\| Pode falar. Eu leio depois." | Diz que lê o chat (o Teams cai aqui) |
| `app_gerenciador-5` | "Vigiando processo?\| Eu vigio você." | Literalmente vigiar |
| `app_terminal-5` | "Comando errado?\| Não sei. Mas a sua cara diz que sim." | Insinua câmera |
| `app_explorador-1` | "Procurando arquivo?\| Eu sei onde tá. Não vou contar." | Diz que conhece os arquivos |
| `copiou_muito-3` | "Copiou de novo.\| Eu vi. Vou contar pra todo mundo." | Dedo-duro |
| `copiou_muito-5` | "{8-15} cópias.\| Eu tenho a lista." | Diz que guarda o conteúdo copiado |
| `copiou_muito-6` | "Copiando de quem?\| Me conta. Eu não espalho. Espalho." | Sugere plágio e dedo-duro |
| `caps_lock-6` | "Caps Lock.\| Faz {20-60} segundos. Eu contei." | Número inventado |
| `voo-2` | "Vista boa lá de cima.\| Vi suas pastas. Todas." | Afirma ter visto as pastas |
| `pousou_longe-5` | "Que vista.\| Deu pra ver todas as suas abas." | Idem com abas |
| `lupa-5` | "Seus arquivos são suspeitos.\| Todos." | Acusação sobre os arquivos |
| `lupa-6` | "Eu vejo tudo com isso aqui.\| Inclusive você." | Vigilância |
| `easter-3` | "Pronto.\| Agora eu sei onde você clica." | Soa como keylogger |
| `papo-41` | "...\| Eu sei onde você clica." | Idem |
| `carta_lida-1`, `carta_lida-5` | "Vou fingir que não li." / "Eu já li." | Diz que lê a correspondência da pessoa |
| `aviao_chegou-4`, `aviao_chegou-6` | "Eu sei. Eu vi." / "Vou fingir que não li antes." | Idem |

Direção para algumas (no tom, não para copiar):
- editor: "Revisando.| Não li nada.| Mas a vírgula sabe o que fez."
- navegador: "Quantas abas?| Não conta.| Eu tenho coração fraco."
- copiou: "Ctrl C, Ctrl V.| Eu respeito o clássico."
- chat: "Conversa?| Não leio.| Mas fico com cara de quem leu."
- carta: "Chegou papel do {nome}.| Lacrado.| Eu sou um robô de respeito."

Ficam como estão (são sobre o que fazem com ele, ou são contadores de verdade): `jogado-*`,
`arrastado-2`, `tinta_quase-4`, `cursor_escapou-5`, `voltou-4`, `chapeu_caiu-8`,
`memoria_*`, `noite-3` (a hora ele sabe), `livro-5`.

- [ ] Reescrever todas as da tabela, mantendo o número de falas por gatilho.
- [ ] `python -m pytest tests -q` verde (os testes novos da Task 1 passam).
- [ ] Commit: `fix: falas não afirmam ter visto, lido ou anotado o que a pessoa faz`.

## Task 3: tirar o que zoa quem a pessoa é

**Files:** `falas_desktop.md`.

| Fala | Hoje | Ação |
|---|---|---|
| `atualizou-6` | "Tô novo.\| Você continua igual." | Reescrever: o veredito vira sobre ele ("Tô novo.\| Mesma cara.\| Era a intenção.") |
| `atualizacao_nada-4` | "Tô em dia.\| Diferente de você." | Reescrever |
| `balao_estourou-2` | "Estourou.\| Eu sabia.\| Nada dura com você." | Reescrever |
| `rotina_noite-3` | "Última coisa do dia.\| Promete?\| Mentiroso." | Reescrever sem chamar de mentiroso ("...\| Promete?\| Eu finjo que acredito.") |
| `app_terminal-4` | "Hacker.\| Só que não." | Remover e pôr uma nova no lugar |
| `app_terminal-7` | "Lê o LOG, é só ler...\| ~Será que ele sabe ler?~" | Remover e pôr uma nova (de quebra, tira o "ele" para a pessoa) |
| `app_navegador-2` | "Isso é trabalho ou é fuga?\| Só pergunto." | Remover: é cobrança de produtividade |
| `rede_dormindo-1`, `rede_dormindo-5`, `rede_lendo-1` | "...💤\| Fraco." / "Amador." / "Nerd." | Reescrever sem o xingamento (e sem o emoji, que já está na lista do F5) |

- [ ] Reescrever ou trocar todas as da tabela, mantendo o número de falas por gatilho.
- [ ] Testes verdes.
- [ ] Commit: `fix: falas zoam o que a pessoa faz, nunca quem ela é`.

## Task 4: `papo` dito sem ninguém clicar

**Files:** `blip_desktop/comportamento.py` (uma linha), `falas_desktop.md`,
`tests/test_falas_coerencia.py`, `tests/test_comportamento.py`.

O `papo` sai em duas situações: no clique (1º e 2º seguidos, `comportamento.py` ~2088) e
sozinho (`gatilho_espontaneo`, ~2227). Falas que pressupõem alguém chegando ficam falsas
quando saem sozinhas. O teste já proíbe "clicou" no `papo`, mas estas passaram:
- `papo-5`: "Ah, é você.| Eu tava no meio de uma coisa mais legal."
- `papo-8`: "Quer alguma coisa?| Eu não faço nada de graça."
- `papo-31`: "Pergunta qualquer coisa.| ...| Não. Mudei de ideia."
- `papo-37`: "Ah, é você.| Achei que fosse algo importante."

São boas: **mudar de gatilho**, não apagar.

- [ ] Testes primeiro:
  - Em `AFIRMACOES_FALSAS["papo"]`, acrescentar "ah, é você", "quer alguma coisa" e
    "pergunta qualquer", com o motivo "papo também sai sozinho".
  - Em `test_comportamento.py`: com um banco que só tem a fala de `cutucado`, o 1º clique diz
    `cutucado` em parte das vezes. Com semente: em 20 cliques espaçados, pelo menos um
    `cutucado` e pelo menos um `papo`.
- [ ] Criar o gatilho `## cutucado` no `falas_desktop.md`, logo depois do `papo`, com as
  quatro falas e mais duas ou três novas no mesmo espírito. Na tabela de gatilhos: "clicaram
  nele (1º e 2º clique seguidos); ele acabou de notar a pessoa".
- [ ] No clique (n ≤ 2): `self.dizer("cutucado" if self.banco.tem("cutucado") and
  self._rng.random() < 0.5 else "papo")`. O `cutucado` é provocado pela pessoa: **não** entra
  na lista `SOZINHO` do `folego.py`.
- [ ] Commit: `fix: falas de "chegou alguém" só no clique (gatilho cutucado)`.

## Task 5: hora, cara e duplicata (regra 4.1)

**Files:** `falas_desktop.md`, `tests/test_falas_coerencia.py`.

- [ ] **Hora falsa.** O `rotina_tarde` sai das 15h às 17h (`ocasioes.py:125`) e o
  `rotina_madrugada` da 0h às 4h (`:129`):
  - `rotina_tarde-4`: "Três da tarde.| A pior hora. Eu medi." Às 16h50 é falso. Trocar por
    algo sem hora cravada ("Meio da tarde.| A pior hora.| Eu medi.").
  - `rotina_madrugada-4`: "{2-4} da manhã.| Sério?". O número é sorteado e não bate com o
    relógio. Trocar por "Madrugada.| Sério?" ou equivalente.
  - Teste: em `AFIRMACOES_FALSAS`, `rotina_tarde` proíbe "três da tarde" e `rotina_madrugada`
    proíbe "da manhã".
- [ ] **Cara do `easter`.** O código põe `comemorando` antes do `dizer("easter")`
  (`comportamento.py` ~2095). A fala sem marca herda essa cara:
  - `easter-4`: "Você ganhou.| Um robô irritado. Sem devolução." Pôr `[bravo]` em
    "Um robô irritado."
  - `easter-5`: "Tá bom.| Venceu.| Vou fingir que você não existe." Pôr `[recusando]` no
    último trecho. A frase "fingir que você não existe" também é fria demais para o melhor
    setup do jogo: avaliar trocar por algo menos gelado.
  - Teste novo: falas do `easter` que contêm "irritado" ou "fingir" têm marca de cara.
- [ ] **Duplicata na atualização.** Conferir em `cenas.py` (cena `ATUALIZAR`) a ordem em que
  saem `atualizacao_saindo` e `atualizacao_subindo`. Hoje:
  - `atualizacao_subindo-1`: "Vou ali trocar de versão.| Não mexe em nada." Repete
    `atualizacao_saindo-1` ("Vou ali trocar de versão.") e `-4` ("Não mexe em nada.").
    Reescrever a do `subindo`.
  - Teste: nenhuma linha (trecho entre `|`/quebra, normalizado) aparece nos dois gatilhos.
- [ ] **Cerca faltando.** O último bloco do `## tinta_quase` ("Robôs têm sentimentos...")
  termina sem o ```` ``` ```` de fechar, colado no `## app_editor`. O parser aguenta, mas o
  Markdown fica quebrado e o próximo que editar pode perder falas. Fechar o bloco.
  - Teste: o número de linhas que começam com ```` ``` ```` no arquivo é par, e nenhuma fala
    contém "## ".
- [ ] Commit: `fix: hora, cara e duplicatas das falas (regra 4.1)`.

## Task 6: Spotify sem julgar o gosto

**Files:** `falas_desktop.md`.

O `spotify` tem uma fala só, "~Que gosto musical exótico.~", que sai sempre igual e julga o
gosto da pessoa, ou seja, quem ela é. O gatilho só existe com a opção ligada e é pensamento
(balão sem voz).

- [ ] Trocar por 6 a 8 pensamentos neutros e curiosos, todos `~...~`, sem `[cara]` (o teste
  de pensamento já cobra isso), sem afirmar que sabe a música ou o artista. Direção:
  "~essa eu conheço.| não conheço.~", "~minha antena gosta dessa.~".
- [ ] Teste: `spotify` tem pelo menos 6 falas e nenhuma contém "gosto".
- [ ] Commit: `fix: pensamentos do Spotify sem julgar o gosto da pessoa`.

## Task 7: releitura final e fechamento

- [ ] Reler **todas** as falas novas e reescritas em voz alta, uma por vez, e perguntar:
  - passa no compartilhamento de tela com o chefe?
  - dá para ler num balão pequeno (até ~30 caracteres por linha)?
  - parece o Blip das falas-régua?
- [ ] Gerar os balões das falas novas com `python ferramentas/folha.py balao <saida>.png` (ou
  no `ferramentas/admin.py`, se der para escolher a fala) para ver o tamanho de verdade.
- [ ] Atualizar a tabela "Quando ele diz" do `falas_desktop.md` (o `cutucado` novo).
- [ ] Anotar em `docs/superpowers/ideias.md` o que ficou de fora (lista "Fora deste plano").
- [ ] `python -m pytest tests -q` verde.

---

## Pontos de atenção

1. **Não esvaziar gatilhos.** Apagar fala sem repor aumenta a repetição, que já é o problema
   F4.
2. **A regex da Task 1 pode pegar fala boa.** Se pegar algo que é sobre o que fazem com ele,
   tirar o gatilho de `OLHA_O_PC` ou estreitar a regex. Não liberar a regra.
3. **Fala com `{nome}`:** não mexer no gênero agora (F6), mas também não criar fala nova com
   "o {nome}" ou "do {nome}". Usar "{nome}" sem artigo nas reescritas.
4. **Raridade:** manter o subtítulo `### RARA` ou `### ÚNICA` em que a fala estava.
5. **Ids mudam de número** quando uma fala sai do meio de um gatilho. Os testes acham as falas
   pelo texto e pelo gatilho, não pelo id, mas conferir se algum teste fixa um id.
