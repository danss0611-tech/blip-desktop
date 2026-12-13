# Comportamento com continuidade (fases, vínculo, ritmo, progressão) — plano de ajuste

> Para quem vai aplicar: siga as tarefas em ordem. Cada sistema novo é um módulo de lógica
> pura (sem PySide6), com `passo(...)` e avisos de saída. O `Comportamento` só chama e junta
> (CLAUDE.md §3). Em cada tarefa: teste que falha primeiro (com semente), depois a mudança,
> `python -m pytest tests -q` verde e commit pequeno em português. Passos com caixinha.

**Origem:** `docs/analise-experiencia.md`, itens C8, C9 e F7. Retoma a ideia 8 do
`ideias.md` ("Humor que dura").

**Pré-requisitos:** já aplicados e commitados:
- `2026-12-11-orcamento-de-movimento.md`. Este plano usa o estado de **foco/pausa**, o
  `ferramentas/simular.py` e o orçamento de movimento.
- `2026-12-11-falas-vigilancia.md`. Os dois mexem no `falas_desktop.md`, e a regra "não
  constata o que a pessoa faz" vale para as falas novas daqui.

O plano visual pode correr em paralelo: ele mexe em outros arquivos. Só a Task 1 daqui
encosta em caras, e só por nome.

**O problema de hoje:**
- Ele é um sorteador: um micro a cada ~14 s, tirado ao acaso, sem "o que ele está fazendo
  nesta meia hora".
- O comportamento no dia 30 é igual ao do dia 1. Fazer carinho ou ignorar não muda nada
  amanhã.
- Os 12 itens já vêm todos no dia 1.
- A coroa tem chance de 1/1000 por dia (~2,7 anos).
- As falas são quase só deboche, sem nenhum apego.

**O que este plano faz:**
1. **Fases** (`fase.py`): blocos de 10–20 min com um jeito (curioso, preguiçoso, arrumado,
   brincalhão, leitor) que puxam o sorteio do diretor para coisas coerentes. Ele parece estar
   *fazendo algo*, não sorteando.
2. **Vínculo** (`vinculo.py`): um afeto que cresce com os dias de convivência e o carinho e
   fica salvo. Muda pouco e devagar: quanto ele chega perto do cursor, a cara ao reencontrar e
   as falas raras de apego.
3. **Ritmo da pessoa** (`ritmo.py`): repara na volta depois de uma pausa longa, do almoço e de
   dias fora, e em horas seguidas de foco (espreguiça **junto**, na próxima pausa). Nunca
   cobra, nunca interrompe.
4. **Progressão** (`progressao.py`): os itens chegam aos poucos (numa caixa, na pausa), contados
   por **dias de uso**, não de calendário. Coroa a 1/60.
5. **Falas de continuidade:** reencontro, apego raro (sempre desmentido), item chegando.

**Princípios** (valem para toda decisão daqui; vêm da pesquisa da análise):
- **Recompensa sem cobrança.** Nada se perde por faltar. Nunca culpa, fome, tristeza
  punitiva nem "você me abandonou" (lição do Tamagotchi).
- **Mudança lenta e sutil.** O afeto se sente em semanas, não em cliques. Não dá para
  "farmar" num dia.
- **Ignorar não é castigo.** Afeto baixo = um Blip mais independente e seco, não triste.
- **Tudo dentro do orçamento.** Fases e reencontros só escolhem *o quê*. *Quando* e *quanto*
  continuam com o foco/pausa e o orçamento de movimento.

**Fora deste plano:** novos segredos e chapéus do roteiro em `ideias.md`, mini-jogos,
bichinho que o segue e calmo como padrão nos primeiros dias. O último pode usar o vínculo
depois.

---

## Task 0: linha de base

- [x] `python -m pytest tests -q` e anotar. (1334 passando.)
- [x] `python ferramentas/simular.py --horas 2` com as sementes 1–3. Anotar a distribuição de
  eventos por grupo em blocos de 15 min (acrescentar essa saída ao `simular.py` se ainda não
  tiver: contagem por grupo do `CATALOGO` a cada 15 min). É o "antes" da Task 1.

## Task 1: fases (`fase.py`) e viés no diretor

**Files:** criar `blip_desktop/fase.py` e `tests/test_fase.py`; mexer em
`blip_desktop/diretor.py`, `tests/test_diretor.py` e `blip_desktop/comportamento.py` (passar o
viés).

Tabela final (conferida com o `CATALOGO` de 2026-12-12; a primeira versão deste plano não
conhecia os grupos `rosto`, `cuidado`, `som`, `tela` e `monitor` nem os micros da semana 1):

```python
FASES = {
  #  nome         peso base  viés nos eventos/grupos do CATALOGO (multiplica o peso; evento vence grupo)
  "curioso":     (3, {"olhar": 3, E.PENSAR: 2, E.LUPA: 3, E.ESPIAR_BORDA: 2, E.TRAMAR: 1.5,
                      "voo": 0.7}),
  "preguicoso":  (2, {E.BOCEJO: 3, E.ESPREGUICAR: 2.5, E.SUSPIRAR: 2.5, E.EMBALAR: 2, E.LIVRO: 2,
                      E.CAFE: 1.5, "olhar": 0.6, "gesto": 0.7, "voo": 0.3, "corpo": 0.6, "tela": 0.5}),
  "arrumado":    (2, {E.VASSOURA: 4, "cuidado": 4, E.OLHAR_ITEM: 2, E.LUPA: 1.5,
                      "travessura": 0.5, "glitch": 0.5}),
  "brincalhao":  (2, {E.BOLA: 3, E.AVIAO: 2.5, E.DANCAR: 2, E.SKATE: 2, "gesto": 2,
                      E.PISCADELA: 2, "som": 2, "travessura": 1.5}),
  "leitor":      (2, {E.LIVRO: 5, E.CAFE: 2, E.PENSAR: 2.5, "olhar": 0.5, "gesto": 0.7,
                      "voo": 0.3, "corpo": 0.5, "tela": 0.5, "som": 0.5}),
}
DURACAO_S = (600.0, 1200.0)
```

O que a fase puxa com ×2 ou mais escapa da regra "fora dos 6 últimos" do diretor (como o
bocejo da noite); ver `decisoes-repaginacao.md`.

```python
class Fase:
    def __init__(self, rng): ...
    def passo(self, agora: float, hora: int, afeto: int) -> str | None   # "mudou" ao trocar
    @property
    def nome(self) -> str
    def vies(self) -> dict          # para o Contexto do diretor
```

- Troca de fase por sorteio ponderado. O peso base é ajustado:
  - pela **hora**: preguiçoso ×2 das 13h às 15h e depois das 21h; curioso ×1,5 de manhã;
  - pelo **afeto** (Task 2): brincalhão ×1,5 com afeto alto.
- Nunca a mesma fase duas vezes seguidas.
- A fase **não aparece** para a pessoa: não tem fala nem aviso. Ela só se vê no que ele faz.
- O diretor:
  - `Contexto` ganha `vies: Mapping = {}`;
  - em `_escolher`, o peso de cada entrada é multiplicado por `vies.get(e.ev, vies.get(e.grupo,
    1.0))`;
  - o viés **nunca** contorna o `_pode`, a cota, o foco nem o orçamento de movimento.
- O `Comportamento`:
  - cria a `Fase`;
  - chama o `passo` dela no `tick`;
  - põe `vies=self.fase.vies()` no `_contexto()`.
- [x] Testes primeiro:
  - Em 2 h com a mesma semente, a distribuição de eventos dentro de uma fase "leitor" difere da
    de uma fase "brincalhão": LIVRO pelo menos 3× mais frequente no leitor.
  - Duração de cada fase entre 10 e 20 min; nunca repete seguida.
  - Viés com orçamento esgotado: o evento barrado continua barrado.
  - O viés não muda a cota de atos por hora (conferir com o `test_orcamento_hora.py`).
- [x] `simular.py --horas 2`: a contagem por grupo a cada 15 min tem que mostrar blocos
  (trechos com predominância), não ruído uniforme. Comparar com a Task 0.
- [x] Commit: `feat: fases de 10–20 min (curioso, preguiçoso, arrumado, brincalhão, leitor)`.

## Task 2: vínculo (`vinculo.py`), salvo na memória

**Files:** criar `blip_desktop/vinculo.py` e `tests/test_vinculo.py`; mexer em
`blip_desktop/memoria.py` (chaves novas), `blip_desktop/comportamento.py` (ligações) e
`tests/test_memoria.py`.

O afeto é um inteiro de 0 a 100, guardado na `Memoria` (que já vai para o `config.json`).
Chaves novas em `memoria.py`: `afeto`, `afeto_dia` (último dia em que ganhou afeto),
`afeto_hoje` (quanto ganhou hoje) e `dia_ultimo_uso`. Acrescentar a `CONTADORES` ou
`DIAS_MARCADOS`, conforme o tipo. Os valores inválidos já são descartados pela própria
`Memoria`.

**Ganhos** (com teto diário de +4, para não dar para "farmar"):

| O que aconteceu | Ganho |
|---|---|
| Dia novo de uso (`abrir_dia`) | +2 |
| Carinho (segurar o clique) | +1, no máximo 2 por dia |
| Pausa feita junto (Task 3) | +1 |
| Item do inventário entregue e usado por ele | +1, no máximo 1 por dia |

**Perdas:** nenhuma por ação. Só um **decaimento lento por ausência**: −1 a cada 3 dias sem
uso, com piso de 20. Não volta a zero: ele não esquece a pessoa.

**Faixas:**

| Faixa | Afeto | Jeito |
|---|---|---|
| `reservado` | 0–29 | mais independente, quase não chega perto do cursor |
| `conhecido` | 30–64 | o de hoje |
| `apegado` | 65–100 | chega mais perto, reencontro feliz, falas raras de apego |

```python
class Vinculo:
    def __init__(self, memoria): ...
    def abrir_dia(self, dia: int) -> None        # ganho do dia + decaimento por ausência
    def ganhar(self, motivo: str, dia: int) -> bool
    @property
    def afeto(self) -> int
    @property
    def faixa(self) -> str
```

**Efeitos** (pequenos: mexer em números que já existem, sem cena nova):
- **Raio de atenção ao cursor:**
  - `reservado`: `RAIO_ATENTO` × 0,7;
  - `apegado`: `RAIO_ATENTO` × 1,25.
- **Cara no reencontro** (Task 3):
  - `reservado`: `atento`;
  - `conhecido`: `normal` com uma piscadela;
  - `apegado`: `feliz`.
- **Falas de apego** (Task 5): só no `apegado`.
- **Fase brincalhão** mais provável no `apegado` (Task 1).
- **Migração:** quem já usa o Blip começa com o afeto equivalente a `dias` (da memória) × 2,
  limitado a 70. Quem tem 30 dias de Blip não pode começar como estranho.
- [x] Testes primeiro:
  - teto diário;
  - carinho em excesso não passa do teto;
  - 30 dias seguidos de uso chegam a `apegado`;
  - 10 dias fora tiram −3, e o piso segura em 20;
  - migração pelos `dias`;
  - salvar e carregar preserva tudo;
  - valor corrompido no `config.json` vira o padrão (como o resto da `Memoria`).
- [x] Commit: `feat: vínculo (afeto salvo, cresce com os dias, nunca pune)`. (Aplicado em
  2026-12-13, ainda sem commit: `vinculo.py`, `tests/test_vinculo.py`,
  `tests/test_vinculo_comportamento.py`. Afeto inicial 20 e migração preguiçosa: ver
  `decisoes-repaginacao.md`. A pausa feita junto (+1) espera a Task 3; a cara do reencontro e
  as falas de apego, as Tasks 3 e 5.)

## Task 3: ritmo da pessoa (`ritmo.py`)

**Files:** criar `blip_desktop/ritmo.py` e `tests/test_ritmo.py`; mexer em
`blip_desktop/ocasioes.py` (sinais novos), `blip_desktop/comportamento.py` (ligações),
`blip_desktop/cenas.py` (se precisar de um roteiro) e `tests/test_ocasioes.py`.

`Ritmo.passo(agora, livre_s, hora, acordado) -> list[str]` devolve avisos. `livre_s` é o
"sem tocar em nada" do plano de orçamento: `min(mouse parado, ocioso)`. Os avisos:

| Aviso | Quando | O que vira |
|---|---|---|
| `voltou_pausa` | voltou depois de ≥ 15 min sem tocar em nada (e ele não estava dormindo de sono longo) | sinal `reencontro` nas ocasiões: olha para o cursor e faz a cara do vínculo. Fala **só** 1 em 3 vezes |
| `voltou_almoco` | voltou entre 12h e 15h depois de ≥ 30 min fora | sinal `voltou_almoco`, uma vez por dia, com fala |
| `muito_foco` | ≥ 90 min de foco quase contínuo (pausas < 2 min não contam) | **na próxima pausa**, espreguiça (micro `ESPREGUICAR` forçado), sem fala. Conta "pausa feita junto" (+1 afeto) |
| `dias_fora` | ao abrir, com `dia_ultimo_uso` ≥ 3 dias atrás | fala de reencontro na subida (no lugar do `abrir`) |

- Os sinais entram pelo mecanismo que já existe em `Ocasioes.sinal` (com espera própria),
  então respeitam a reunião, o sossego e a tela cheia, como os outros.
- `voltou_pausa` e `voltou_almoco` acontecem **no momento em que a pessoa volta**. É a hora
  mais barata para interromper (pesquisa: Iqbal & Horvitz). O orçamento de movimento continua
  valendo: o reencontro é **olhar e cara, sem deslocamento**.
- [x] Testes primeiro:
  - 20 min ausente e depois mexe → `voltou_pausa` uma vez;
  - 10 min ausente → nada;
  - almoço só uma vez por dia e só na faixa;
  - 95 min de foco com pausas de 1 min → `muito_foco`, e o espreguiçar só sai quando vem a
    pausa, nunca em foco;
  - dias fora: a abertura com 4 dias de intervalo diz `reencontro_dias` em vez de `abrir`.
- [x] Commit: `feat: ritmo da pessoa (reencontro, almoço, horas de foco, dias fora)`.

## Task 4: progressão por convivência (`progressao.py`)

**Files:** criar `blip_desktop/progressao.py` e `tests/test_progressao.py`; mexer em
`blip_desktop/memoria.py` (chave), `blip_desktop/comportamento.py` (menu filtra pelos
liberados; cena de chegada), `blip_desktop/segredos.py` (coroa), `blip_desktop/cenas.py`
(reusar a cena da caixa), `falas_desktop.md` e `tests/test_segredos.py`.

**Ordem de chegada** (por **dias de uso**, o contador `dias` da memória, não de calendário):

| Dia de uso | Chega |
|---|---|
| 1 | bola, livro, aviao |
| 2 | balao |
| 4 | skate |
| 6 | pipa |
| 8 | tinta |
| 10 | papel, carta, caixa, rabisco, embrulho (o correio, de uma vez: só faz sentido junto) |

- **Quem já usa (migração):** se a memória já tinha `ultimo_dia` gravado **antes** do
  `abrir_dia` desta abertura (ou seja, não é a primeira vez do Blip neste PC) e ainda não há
  `progressao_migrada`, **todos os itens ficam liberados**. Cuidado com a ordem: quem instala
  agora ganha `dias = 1` no próprio `abrir_dia`, e isso não pode contar como "já usava". Nunca tirar o que a pessoa já tinha. Marcar
  com a chave `progressao_migrada`.
- **Chegada:** quando um item novo é liberado, ele chega **na próxima pausa** (não em foco,
  dentro do orçamento `cruza`). Reusar a cena da caixa de papelão que cai, já usada na pista,
  com o item dentro. A pessoa clica para abrir. Fala `item_chegou` (com `{item}` do
  `pt-BR.json`). Se a pessoa não abrir, a caixa fica: **sem pressa e sem lembrete**.
- O inventário (botão direito) mostra só os liberados. Sem "cadeado" nem "faltam X dias": a
  descoberta é a graça.
- **Coroa:** `COROA_CHANCE = 1 / 60` em `segredos.py` (~2 meses de uso).
- [x] Testes primeiro:
  - dia 1 só com os três primeiros;
  - o dia 4 libera o skate;
  - o correio chega junto no dia 10;
  - a migração libera tudo e não roda de novo;
  - a chegada não começa em foco;
  - a caixa não aberta continua lá depois de 1 h, sem fala nova;
  - a coroa a 1/60 com semente.
- [x] Commit: `feat: itens chegam com os dias de uso (caixa na pausa); coroa 1/60`.

## Task 5: falas de continuidade

**Files:** `falas_desktop.md`, `blip_desktop/folego.py` (lista `SOZINHO`),
`tests/test_falas_coerencia.py`.

Gatilhos novos, com 6 a 8 falas cada, na voz da Bíblia:

| Gatilho | Quando | Cara do código | Fôlego |
|---|---|---|---|
| `reencontro` | `voltou_pausa`, 1 em 3 vezes | a do vínculo | `SOZINHO` |
| `voltou_almoco` | `voltou_almoco` | `feliz` ou `atento` | `SOZINHO` |
| `reencontro_dias` | abriu depois de ≥ 3 dias fora | a do vínculo | sempre sai: é a abertura |
| `item_chegou` | a caixa com item novo pousou | `animado` | `SOZINHO` |
| `apego` | no lugar do `papo` sozinho, 1 em 10 vezes, só na faixa `apegado` | sem marca (herda) | `SOZINHO` |

**Regras de escrita** (pôr na Bíblia, curtas):
- **Apego sempre desmentido no fim.** "Quando você desliga,| fica escuro aqui.| Só
  comentando."
- **Sem cobrança.** Nada de "me abandonou", "esqueceu de mim", "por que sumiu", "fiquei
  sozinho", nem de contar os dias fora como acusação. Estranhar pode; cobrar não. Bom: "Ah.|
  Você existe ainda.| Tava ótimo sem você.| Mentira." Ruim: "Sumiu 4 dias. Eu contei."
- **`reencontro_dias` não diz quantos dias**, a não ser que o número venha do código (`{dias}`
  real, com o mesmo esquema do `{quantos}` da memória).
- **`item_chegou` não explica** o que o item faz. A descoberta é da pessoa.
- **`apego` em 1 de cada 10**, no máximo uma `### RARA` por sessão.

- [x] Testes primeiro, em `test_falas_coerencia.py`:
  - Tabela `COBRANCA = ["abandon", "esqueceu de mim", "por que sumiu", "fiquei sozinho",
    "sozinho aqui", "me deixou"]`, proibida em todas as falas.
  - Os gatilhos novos existem e têm ≥ 6 falas.
  - `apego`: toda fala tem pelo menos duas partes (`|`), ou seja, tem o desmentido.
- [x] Escrever as falas. Atualizar a tabela de gatilhos do `falas_desktop.md` ("Quando ele
  diz", com a cara).
- [x] `SOZINHO` do `folego.py` com os gatilhos indicados.
- [x] Commit: `feat: falas de reencontro, almoço, item novo e apego raro`.

## Task 6: conferência

- [x] `python ferramentas/simular.py --horas 2` nas 3 sementes. Mostrar:
  - os blocos de fase visíveis na distribuição;
  - que o orçamento por hora **não** subiu em relação ao "Depois" do plano de orçamento.
- [x] Simular a progressão sem esperar dias. Acrescentar ao `ferramentas/admin.py` (config
  separada) três comandos:
  - "avançar 1 dia de uso";
  - "afeto = X";
  - "forçar fase X".

  Assim se confere a chegada dos itens, as faixas e as fases no app de verdade.
- [x] Reler todas as falas novas em voz alta (regra 4.1: fala × cara × ação × ambiente).
- [x] Atualizar o `LEIA-ME.md` com uma frase vaga: "ele tem dias mais preguiçosos e dias mais
  curiosos, e vai se acostumando com você". Não estragar a descoberta. Atualizar também o
  `docs/ARQUITETURA.md` com os 4 módulos novos.
- [x] `ideias.md`: marcar a ideia 8 como feita. Anotar o que ficou de fora.
- [x] `python -m pytest tests -q` verde.

---

**Aplicado em 2026-12-13 (Tasks 2 a 6), ainda sem commit:** `vinculo.py`, `ritmo.py`,
`progressao.py`, as falas `reencontro`, `voltou_almoco`, `reencontro_dias`, `item_chegou` e
`apego`, a aba "Convívio" do `admin.py`. As caixinhas de commit ficam marcadas como feitas no
código; os commits são do dono. Simulação de 2 h (sementes 1–3): anda/h 2,0 · 1,0 · 2,5 e
cruza/h 0,5 · 0 · 0 (antes 3,0 · 1,5 · 4,5 e 0,5 · 0 · 0,5); os blocos de fase aparecem na
tabela de 15 min. Decisões em `decisoes-repaginacao.md`.

## Pontos de atenção

1. **O `Comportamento` não cresce.** Ele ganha, por sistema, uma linha de criação, uma
   chamada de `passo` e uma ligação. Se precisar de mais que isso, a lógica está no lugar
   errado.
2. **Afeto não é placar.** Nada na interface mostra o número. Se algum dia aparecer, é numa
   conquista da Steam, não numa barra.
3. **Migração é sagrada.** Ninguém que já usa perde item, chapéu ou afeto. Testar com um
   `config.json` antigo de verdade (copiar o do `admin.py` antes de mudar).
4. **Fase × ocasião:** ocasião (programa, rotina, sinal) continua vencendo a fase. A fase só
   decide o sorteio livre.
5. **Sono:** a fase "preguiçosa" não pode antecipar o sono (o sono continua só pela
   ociosidade). Ela só muda o que ele sorteia acordado.
6. **Privacidade (§2):** o ritmo usa só o "tempo sem tocar em nada" e a hora, que já são lidos.
   Nada novo do Windows.
