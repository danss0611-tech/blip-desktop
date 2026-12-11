# Orçamento de movimento e estado de foco — plano de ajuste

> Para quem vai aplicar: siga as tarefas em ordem, uma de cada vez. Em cada uma, primeiro o
> teste que falha, depois a mudança, depois `python -m pytest tests -q` verde e um commit
> pequeno em português. Passos com caixinha (`- [ ]`).

**Origem:** `docs/analise-experiencia.md`, itens C1–C4 (e o "Sossegar" do C3).

**Objetivo:** o Blip para de se mexer enquanto a pessoa trabalha e passa a ter um teto de
movimento por hora, como o `folego` já faz com as falas. Continua vivo (respira, pisca, olha,
faz gestos no lugar), mas **começa** menos coisas. Quem puxa o olho é o começo do movimento.

**O que muda, em uma linha por item:**
1. **Foco:** teclado ou mouse usados nos últimos 10 s = foco. Em foco só sai micro "parado".
   Nada de ato, deslocamento, pensamento, fala sozinho, comentário de programa nem voo.
2. **Orçamento de movimento:** cada evento ganha um tipo de movimento (`fica`, `anda`, `cruza`),
   e `anda` e `cruza` têm um teto por hora que depende da agitação.
3. **Voo sozinho sai:** o `_voo_passo` deixa de existir. O voo passa a ser um ato comum do
   diretor, com peso menor e dentro da cota e do orçamento.
4. **Agitação de verdade:** o intervalo dos micro passa a depender de calmo, normal ou agitado.
5. **Ocasiões de programa e rotina só na pausa:** nunca 6 s depois de abrir o Word com a
   pessoa digitando.
6. **"Sossegar por 1 hora"** na bandeja.

**Fora deste plano** (ficam para depois, estão na análise): calmo como padrão nos primeiros
dias, escolha Discreto/Normal/Animado na primeira abertura, tirar a pista do sorteio, blocos
de humor de 10–20 min e estado na rede.

**Tech stack:** Python 3.12, PySide6 (só na bandeja), pytest.

---

## Decisão que este plano inverte (confirmada pelo dono em 2026-12-11: "Pode, 3 por hora")

O voo frequente foi escolha consciente. O `comportamento.py:1331` diz "o sorteio do diretor
sozinho deixava o voo raro demais", e há testes que fixam isso:
- `tests/test_diretor.py::test_passeio_voando_e_ato_comum`: voo ≥ 25% do peso dos atos.
- `tests/test_diretor.py::test_voo_curto_e_micro_frequente`: ≥ 12 voos por hora.
- `tests/test_comportamento.py`, em torno da linha 385: voa em 5 min mexendo no mouse.

A análise mediu ~20 travessias de tela por hora, mais ~8 min de hélice, a maioria com a pessoa
trabalhando. Este plano troca isso por **até 3 travessias/h no normal** (1 no calmo, 6 no
agitado). Se o dono quiser mais voo, mexer só nos números da tabela `ORCAMENTO_HORA`, não na
estrutura. Registrar em `docs/superpowers/decisoes-repaginacao.md`: o quê, por quê, e o que
custa se estiver errado ("ele parece parado demais; subir `cruza` no normal").

---

## Constantes propostas (num lugar só, fáceis de ajustar)

| Onde | Nome | Valor | Por quê |
|---|---|---|---|
| `movimento.py` | `FOCO_S` | 10.0 | Tecla ou mouse nos últimos 10 s: a pessoa está no meio de algo |
| `diretor.py` | `MEXENDO_S` | 5.0 → **15.0** | Ato e pensamento só depois de 15 s sem tocar em nada (pausa de verdade, não uma vírgula) |
| `diretor.py` | `OLHANDO_S` | 20.0 → **30.0** | Ritmo cheio de atos só com 30 s de pausa |
| `comportamento.py` | `QUIETO_PRA_FALAR_S` | 5.0 → **15.0** | Mesma regra para a fala sozinho |
| `diretor.py` | `INTERVALO_MICRO` | `{"calmo": (12, 40), "normal": (6, 20), "agitado": (5, 15)}` | O normal fica igual (menos testes quebram) |
| `movimento.py` | `ORCAMENTO_HORA` | `anda`: calmo 4 / normal 8 / agitado 15; `cruza`: calmo 1 / normal 3 / agitado 6 | Teto de começos de deslocamento por hora |
| `diretor.py` | peso de `PASSEIO_VOANDO` | 45 → **10** | Sai de ~25% para ~7% dos atos |
| `ocasioes.py` | `VALIDADE_APP_S` | 60 → **600** | O comentário de programa espera a pausa em vez de vencer em 1 min |

Classificação dos eventos (campo novo `mov` da `Entrada`, padrão `"fica"`):
- **`anda`:** `PASSEAR`, `VOO_CURTO`, `CACAR_CURSOR`, `BOLA`, `SKATE`, `ESCONDER_BARRA`.
- **`cruza`:** `PASSEIO_VOANDO`, `OUTRA_TELA`, `SENTAR_JANELA`, `ESPIAR_BORDA`, `PISTA`.
- **`fica`:** todo o resto (`AVIAO` também: o avião voa, ele fica).

Os eventos fora do sorteio (`GUARDAR`, `BUSCAR_CHAPEU`, `PIPA`, `CHAPEU_NOVO`, `AVIAO_REDE`,
`OCASIAO`, `ATUALIZAR`) **não gastam nem são barrados** pelo orçamento: ou a pessoa provocou,
ou são raros e têm regra própria.

---

## Task 0: linha de base e simulador no repositório

**Files:** criar `ferramentas/simular.py`.

- [x] Rodar `python -m pytest tests -q` e anotar quantos testes passam.
- [x] Criar `ferramentas/simular.py` (ferramenta, fora dos testes, como a `folha.py`). Ele
  simula N horas com o `Comportamento` headless e semente fixa, com um perfil de uso que
  alterna "mexe no mouse", "digita com o mouse parado" (ocioso volta a 0 em 70% dos quadros)
  e "lê ou ausente". A simulação chama `definir_janela_ativa` a 10/s e `definir_ocioso` e
  `definir_sinais` a 1/s, como o app. No fim, imprime:
  - cenas iniciadas por tipo;
  - cenas e falas iniciadas **durante a digitação**;
  - travessias (`cruza`) e passeios (`anda`) por hora;
  - tempo de hélice e deslocamento total em larguras de tela.

  Uso: `python ferramentas/simular.py [--horas 1] [--agitacao normal] [--semente 1]`.
  Base: o script da análise. Ele monta `Comportamento(area, 64, Banco(carregar_falas(...)),
  rng=..., monitor=...)` e embrulha `diretora.iniciar` e `_falar` para contar.
- [x] Rodar com as sementes 1, 2 e 3 e colar os números no fim deste plano, em "Antes". A
  análise viu ~20 voos/h, ~200 começos durante a digitação e 10 de 12 falas digitando.
- [x] Commit: `feat: ferramentas/simular.py (1 h de Blip headless, conta movimento e falas)`.

## Task 1: módulo `movimento.py` (lógica pura)

**Files:** criar `blip_desktop/movimento.py` e `tests/test_movimento.py`.

Ele não importa PySide6. É um "sistema" pequeno, no espírito do `folego.py`:

```python
FOCO_S = 10.0
HORA_S = 3600.0
ORCAMENTO_HORA = {"anda":  {"calmo": 4, "normal": 8, "agitado": 15},
                  "cruza": {"calmo": 1, "normal": 3, "agitado": 6}}

def em_foco(livre_s: float) -> bool:
    """livre_s = segundos sem tecla nem mouse (min do mouse parado e do ocioso do Windows)."""
    return livre_s < FOCO_S

class Orcamento:
    def __init__(self): self._gastos = {"anda": deque(), "cruza": deque()}
    def pode(self, mov: str, agora: float, agitacao: str, economia: bool = False) -> bool: ...
    def gastar(self, mov: str, agora: float) -> None: ...   # "fica" não gasta
    def restante(self, mov: str, agora: float, agitacao: str) -> int: ...
```

- Janela deslizante de 1 h, como `Diretor.atos_na_hora`.
- Na economia de bateria, metade do teto (arredonda para baixo, mínimo 1 para `anda` e 0 para
  `cruza`).
- `"fica"` pode sempre.
- [x] Testes primeiro:
  - `fica` sempre pode;
  - `cruza` no normal: 3 passam e o 4º não, até 1 h depois do 1º;
  - calmo < normal < agitado nos dois tipos;
  - a economia corta pela metade;
  - `em_foco(9.9)` é verdadeiro e `em_foco(10)` falso;
  - `em_foco(inf)` é falso (sem leitura do Windows quem manda é só o mouse; ver Task 2).
- [x] Commit: `feat: movimento.py (foco e orçamento de deslocamento por hora)`.

## Task 2: o diretor respeita foco e orçamento

**Files:** `blip_desktop/diretor.py`, `tests/test_diretor.py`.

- [x] Testes primeiro, em `test_diretor.py`. O `ctx()` dos testes ganha `ocioso_s`.
  - **Em foco só micro `fica`:** 1 h com `mouse_parado_s=60` e `ocioso_s=2` → nenhum ato,
    nenhum pensamento, nenhum evento `anda`/`cruza`, e ainda há micro (ele não congela).
  - **Sem leitura do Windows:** `ocioso_s=inf`, `mouse_parado_s=2` → a mesma coisa (mouse
    mexendo também é foco).
  - **Pausa:** `mouse_parado_s=60`, `ocioso_s=60` → saem atos, mas `cruza` ≤ 3 e `anda` ≤ 8 por
    hora no normal. Repetir no calmo (≤ 1 / ≤ 4) e no agitado (≤ 6 / ≤ 15). Rodar 3 sementes.
  - **Agitação nos micro:** 1 h em pausa → micros no calmo < normal < agitado.
  - **Orçamento esgotado não trava o diretor:** sem `cruza` sobrando, o sorteio escolhe outro
    ato (não devolve `None` toda vez).
- [x] Mudanças:
  - `Entrada` ganha `mov: str = "fica"`. Preencher o `CATALOGO` pela classificação acima.
  - `Contexto` ganha `ocioso_s: float = float("inf")`. O padrão não quebra quem não passa o
    campo.
  - Em `tick`: `livre = min(ctx.mouse_parado_s, ctx.ocioso_s)` substitui `parado` em todo lugar.
  - Com `em_foco(livre)`: pular pensamento e ato, e no micro filtrar para `mov == "fica"`.
  - `_pode` também barra `e.mov != "fica"` quando `not self.orcamento.pode(e.mov, agora,
    ctx.agitacao, ctx.economia)`. Para isso `_pode` e `_escolher` passam a receber `agora`.
  - `_registrar` chama `self.orcamento.gastar(e.mov, agora)`.
  - `_intervalo(M, ...)` usa `INTERVALO_MICRO[agitacao]`.
  - `MEXENDO_S = 15.0`, `OLHANDO_S = 30.0`.
  - Docstring do módulo: acrescentar "foco e orçamento de movimento (movimento.py)".
- [x] Testes antigos que vão mudar, cada um conscientemente:
  - `test_voo_curto_e_micro_frequente` hoje roda com o mouse parado e `ocioso_s` infinito, o
    que vira pausa. Ele exige ≥ 12 voos/h e passa a falhar pelo orçamento. **Reescrever** como
    "voo curto e passeio voando somados ≤ `anda`+`cruza` do normal por hora, e ≥ 1".
  - `test_passeio_voando_e_ato_comum` muda na Task 4.
  - Testes de bocejo e de cota que usam `mouse_parado_s=1.0` ou `5.0` (hoje meia atenção):
    revisar o limite novo de 15 s, trocando o valor do contexto, não o que o teste afirma.
- [x] Commit: `feat: diretor com foco (teclado/mouse) e orçamento de movimento`.

## Task 3: o comportamento passa o ocioso e a fala sozinho respeita o foco

**Files:** `blip_desktop/comportamento.py`, `tests/test_comportamento.py`.

O `Comportamento` não cresce: só passa o dado adiante e troca uma condição.

- [x] Testes primeiro:
  - Com `definir_ocioso(0)` a cada segundo (digitando) e o mouse parado por 10 min: nenhuma
    cena da categoria ato começa e nenhuma fala sozinho sai. Usar `@pytest.mark.folego` só se
    o fôlego atrapalhar a leitura do teste.
  - Com `definir_ocioso` subindo (ausente) e o mouse parado: atos voltam a sair.
  - Dormir continua igual (o `_sono_passo` já usa `min(parado, ocioso)`).
- [x] Mudanças:
  - `_contexto()` passa `ocioso_s=self.atividade.ocioso`.
  - `_espontanea_passo` troca `self._parado < QUIETO_PRA_FALAR_S` por
    `min(self._parado, self.atividade.ocioso) < QUIETO_PRA_FALAR_S`, com
    `QUIETO_PRA_FALAR_S = 15.0`.
  - `_cursor_cacavel` fica como está: o diretor já não pede atos em foco.
- [x] Commit: `feat: fala sozinho e atos esperam a pausa do teclado, não só do mouse`.

## Task 4: o voo sozinho sai; o voo entra na cota

**Files:** `blip_desktop/comportamento.py`, `blip_desktop/diretor.py`, `tests/conftest.py`,
`tests/test_comportamento.py`, `tests/test_diretor.py`.

**Já confirmado:** o dono aceitou até 3 travessias por hora no normal (ver "Decisão que este
plano inverte"). Pode aplicar direto.

- [x] Testes primeiro:
  - Novo, em `test_diretor.py`: o peso de `PASSEIO_VOANDO` é ≤ 10% do peso dos atos comuns.
    Substitui `test_passeio_voando_e_ato_comum`.
  - Novo, em `test_comportamento.py`: 1 h mexendo no mouse de vez em quando (o padrão do teste
    da linha ~385) → **nenhum** `PASSEIO_VOANDO`. Substitui o teste que exigia o voo.
  - Remover `test_com_o_inventario_aberto_ele_nao_sai_voando_sozinho` (linha ~826), que testa
    o `_voar_em`, e `test_nao_sai_voando_sozinho_com_o_mouse_largado` (`@pytest.mark.voo`).
    Antes de apagar, conferir se a garantia "inventário aberto = nada começa" já é coberta por
    `livre`. Se não for, reescrever o teste com `diretor.tick` forçado.
- [x] Mudanças:
  - Apagar `_voo_passo`, o ramo `elif self._voo_passo(): pass` no `tick` (~linha 2386),
    `VOO_PRIMEIRO`, `VOO_INTERVALO`, `VOO_DEPOIS_DE_PARADO`, `VOO_ATE_PARADO`,
    `voo_espontaneo`, `_voar_em` e quem mais só existia para isso (conferir com grep).
  - `tests/conftest.py`: apagar a fixture `_sem_voo_espontaneo` e o marcador `voo` (conferir
    `pytest.ini`/`pyproject`/`conftest` onde ele é registrado).
  - `diretor.py`: `PASSEIO_VOANDO` com peso 10.
- [x] Rodar `python ferramentas/simular.py` nas 3 sementes e anotar.
- [x] Registrar a decisão em `decisoes-repaginacao.md`.
- [x] Commit: `refactor: voo sozinho vira ato do diretor (dentro da cota e do orçamento)`.

## Task 5: ocasiões de programa e rotina só na pausa

**Files:** `blip_desktop/ocasioes.py`, `blip_desktop/comportamento.py` (uma linha),
`tests/test_ocasioes.py`.

- [x] Testes primeiro:
  - Programa novo na frente com `em_foco=True` por 5 min → `tick` devolve `None`. Na primeira
    pausa (`em_foco=False`) dentro da validade → devolve a ocasião do programa.
  - Rotina (café da manhã etc.) em foco → espera. Na pausa → sai. Ela continua uma vez por dia.
  - **Sinais** (volume no máximo, Caps Lock, troca rápida, cópias) continuam saindo em foco:
    reagem a algo que acabou de acontecer, são raros e têm espera própria. Teste que fixa isso.
- [x] Mudanças:
  - `Ocasioes.tick(self, agora, hora, dia, agitacao="normal", em_foco=False)`. Em foco, o laço
    de sinais roda e os de rotina e app são pulados (a fila não é limpa).
  - `VALIDADE_APP_S = 600.0`.
  - No `Comportamento.tick`: `self.ocasioes.tick(..., em_foco=em_foco(min(self._parado,
    self.atividade.ocioso)))`.
- [x] Reler as falas dos gatilhos `app_*` e `rotina_*` contra a regra 4.1. Agora elas saem
  numa pausa, não na hora de abrir o programa. Uma fala que diz "abriu agora" ou "começou"
  fica falsa. Ajustar o texto ou a coluna "Quando ele diz" do `falas_desktop.md`.
- [x] Commit: `feat: ocasião de programa e rotina esperam a pausa (sinais não)`.

## Task 6: "Sossegar por 1 hora" na bandeja

**Files:** criar `blip_desktop/sossego.py` e `tests/test_sossego.py`; mexer em
`blip_desktop/comportamento.py` (um ramo), `blip_desktop/bandeja.py`,
`blip_desktop/textos/pt-BR.json` e `tests/test_bandeja.py`.

- `sossego.py` (puro):

  ```python
  class Sossego:
      def ligar(self, agora: float, duracao_s: float = 3600.0) -> None
      def desligar(self) -> None
      def ativo(self, agora: float) -> bool
      def passo(self, agora: float) -> str | None   # "acabou" uma vez, quando vence
  ```

- Ativo, é como o `recolhimento.quieto`: no `tick`, um ramo
  `elif self.sossego.ativo(self._t): pass` logo depois do de reunião. Sem cena nova, sem fala
  sozinho, sem ocasião. Ele respira, pisca e olha. O que a pessoa provoca (clique, arrasto,
  inventário) continua funcionando.
- Quando acaba, ele volta **sem fala**: o fim do sossego não é motivo para chamar atenção.
- Não vai para o `config.json`: fechar e abrir o Blip zera.
- Bandeja: item com marca, "Sossegar por 1 hora", ao lado de "Silenciar". Marcado mostra
  "Sossegado até HH:MM". Clicar de novo desliga. Textos `bandeja.sossegar` e
  `bandeja.sossegado_ate` no `pt-BR.json`.
- [x] Testes primeiro:
  - `Sossego` liga, vence em 1 h e avisa "acabou" uma vez.
  - Com o sossego ligado: 30 min com `diretor.tick` forçado a devolver um ato → nada começa e
    nada é dito sozinho. O clique ainda faz efeito.
  - A bandeja tem o item e alterna (no padrão dos testes que já existem em `test_bandeja.py`).
- [x] Commit: `feat: sossegar por 1 hora (bandeja)`.

## Task 7: teste de orçamento de ponta a ponta

**Files:** criar `tests/test_orcamento_hora.py`.

É a trava para ninguém voltar a soltar o movimento sem querer. Usa o `Comportamento`
headless, com uma versão enxuta do laço do `simular.py` (sem falas reais se ficar lento; mirar
menos de 5 s por caso, com `dt = 1/10`).

- [x] Casos, cada um com 2 sementes:
  - 1 h digitando (ocioso perto de 0, mouse parado): **0** atos começados, **0** falas sozinho,
    **0** eventos `anda`/`cruza`.
  - 1 h alternando trabalho e pausas, normal: travessias `cruza` ≤ 3, `anda` ≤ 8, atos ≤ 12.
  - O mesmo no calmo: `cruza` ≤ 1, `anda` ≤ 4, atos ≤ 6.
  - Tempo de hélice em 1 h no normal ≤ 90 s. Hoje são ~480 s.
- [x] Commit: `test: orçamento de movimento por hora (ponta a ponta)`.

## Task 8: conferência no app e fechamento

- [x] `python ferramentas/simular.py` nas 3 sementes, nos três níveis de agitação. Colar em
  "Depois".
- [ ] `python ferramentas/admin.py`: usar 15 min de verdade (digitar num editor, pausar, ler).
  Conferir que:
  - ele não começa nada enquanto se digita;
  - na pausa faz alguma coisa;
  - ele não parece "morto" (micro de rosto e olhar continuam);
  - o sossego some e volta pela bandeja.
- [ ] Peso (regra 5): parado e em foco, a CPU não pode subir. Medir no Gerenciador de Tarefas
  antes e depois.
- [x] Atualizar o `LEIA-ME.md` na parte "O que ele faz sozinho": espera a pausa para fazer
  cenas e falar; voo de vez em quando; "Sossegar por 1 hora".
- [x] Atualizar o `docs/ARQUITETURA.md` com o `movimento.py` e o `sossego.py`.
- [x] Anotar em `docs/superpowers/ideias.md` o que ficou de fora. Como base, a lista
  "Fora deste plano" acima, mais o momento de "voltou da pausa" como oportunidade de cena.
- [x] `python -m pytest tests -q` verde. Não publicar versão (só por `ferramentas/publicar.py`,
  e o dono decide quando).

---

## Pontos de atenção (revisar com cuidado)

1. **Sem leitura do Windows** (`ocioso` infinito, fora do Windows ou nos testes): o foco cai
   para "só o mouse". Mouse parado vira pausa, que é o comportamento de hoje, mas agora com
   teto. Conferir que nenhum caminho trata `inf` como foco.
2. **Ler sem tocar em nada** (documento, vídeo) conta como pausa: ele pode fazer atos. O
   orçamento limita. Se incomodar, a próxima ideia é reconhecer a categoria `video` como foco,
   mas isso **não** entra agora.
3. **Ele não pode congelar:** em foco os micro `fica` continuam (olhar, piscadela, antena,
   bocejo, espreguiçar, coçar). Se no app ele parecer estátua, baixar o intervalo do micro
   `fica`, sem liberar deslocamento.
4. **`OUTRA_TELA` acabou de entrar** (`da5342c`). Com `cruza` ≤ 3/h ela fica rara, mas
   possível. Se o dono quiser 1 por dia, é uma linha (`uma_por_dia=True`).
5. **Regra 4.1:** as falas de cena não mudam de momento, só as de ocasião (Task 5). Conferir
   essas.
6. **Testes com semente:** mudar o `_pode` e o intervalo dos micro muda a sequência sorteada.
   Testes que fixam "o 3º evento é X" podem quebrar sem ser bug. Ajustar a semente ou a
   afirmação, nunca afrouxar o que o teste protege.

## Números

**Antes** (análise de 2026-12-11, 1 h, normal): ~20 `PASSEIO_VOANDO`, ~57 voos curtos e
passeios, ~8 min de hélice, ~40 larguras de tela, ~200 começos durante a digitação, 10 de 12
falas digitando.

**Antes, pelo `ferramentas/simular.py`** (Task 0, 1 h, normal, 1 monitor, 30 q/s). O perfil
sorteia os modos, então o tempo digitando muda de semente para semente. O simulador conta
`PASSEIO_VOANDO` menos que a análise porque o `_voo_passo` espera quando o mouse fica parado
mais de 60 s (digitando).

| Semente | min mouse / digita / pausa | cenas digitando | falas digitando (sozinho) | `anda`/h | `cruza`/h | `PASSEIO_VOANDO`/h | hélice s/h | larguras/h |
|---|---|---|---|---|---|---|---|---|
| 1 | 2 / 47 / 10 | 232 | 11 (7) | 58 | 9 | 5 | 209 | 18,4 |
| 2 | 10 / 21 / 29 | 104 | 6 (3) | 33 | 9 | 7 | 187 | 17,6 |
| 3 | 10 / 26 / 24 | 133 | 4 (3) | 40 | 11 | 11 | 276 | 24,4 |

**Depois da Task 4** (foco, orçamento e voo dentro da cota; ocasiões ainda sem foco), 1 h, normal:

| Semente | cenas digitando (anda / cruza) | falas digitando (sozinho) | `anda`/h | `cruza`/h | `PASSEIO_VOANDO`/h | hélice s/h | larguras/h |
|---|---|---|---|---|---|---|---|
| 1 | 229 (0 / 0) | 1 (1, `app_editor`) | 4 | 1 | 0 | 8 | 1,8 |
| 2 | 96 (0 / 0) | 1 (0) | 2 | 1 | 0 | 4 | 0,9 |
| 3 | 127 (0 / 0) | 1 (1, `app_editor`) | 6 | 0 | 0 | 16 | 1,0 |

As cenas digitando são todas micro no lugar (olhar, piscadela, antena, bocejo, espreguiçar,
coçar, tique) e as `OCASIAO` de programa, que a Task 5 resolve.

**Depois** (Task 8, tudo aplicado; 1 h, 1 monitor, 30 q/s, mesmo perfil de uso do "Antes").
Atos contam só a categoria ATO (o `PASSEIO_VOANDO` do voo sozinho entrava no "Antes": 15 / 13
/ 17 atos por hora nas sementes 1 / 2 / 3, no normal).

| Agitação | Semente | cenas digitando (atos / ocasiões / anda / cruza) | falas sozinho digitando | atos/h | `anda`/h | `cruza`/h | `PASSEIO_VOANDO`/h | hélice s/h | larguras/h |
|---|---|---|---|---|---|---|---|---|---|
| calmo | 1 | 113 (0 / 0 / 0 / 0) | 0 | 4 | 2 | 1 | 0 | 0 | 1,2 |
| calmo | 2 | 43 (0 / 0 / 0 / 0) | 0 | 2 | 0 | 0 | 0 | 0 | 0,0 |
| calmo | 3 | 63 (0 / 0 / 0 / 0) | 0 | 3 | 3 | 1 | 0 | 9 | 1,7 |
| normal | 1 | 217 (0 / 0 / 0 / 0) | 0 | 3 | 4 | 0 | 0 | 9 | 0,8 |
| normal | 2 | 97 (0 / 0 / 0 / 0) | 0 | 1 | 1 | 0 | 0 | 4 | 0,2 |
| normal | 3 | 121 (0 / 0 / 0 / 0) | 0 | 4 | 7 | 0 | 0 | 12 | 1,1 |
| agitado | 1 | 281 (0 / 0 / 0 / 0) | 0 | 4 | 5 | 0 | 0 | 11 | 0,7 |
| agitado | 2 | 121 (0 / 0 / 0 / 0) | 0 | 2 | 1 | 1 | 0 | 4 | 1,0 |
| agitado | 3 | 158 (0 / 0 / 0 / 0) | 0 | 7 | 6 | 2 | 0 | 16 | 2,9 |

O que se lê aqui:

- Digitando ou mexendo no mouse, só saem micro no lugar (olhar, piscadela, antena, bocejo,
  espreguiçar, coçar, tique) e nenhuma fala sozinho. Antes: 104–232 cenas digitando, com 20–51
  `anda` e 3–6 `cruza`, e 4–11 falas.
- A hélice caiu de 187–276 s/h para 0–16 s/h, e o deslocamento de 18–24 para 0–3 larguras/h.
- Nesse perfil a pausa acordado é curta (a pausa longa é ausência, e aos 3 min ele dorme), então
  o gargalo é a pausa, não o teto: atos ficam em 1–7/h e a agitação muda pouco. Com pausas
  curtas e frequentes (o `tests/test_orcamento_hora.py`) o teto é alcançado: `anda` 8 no normal
  e 4 no calmo, atos 11 de 12 e 6 de 6.
- Em foco sobram 7 micros no lugar, e o histórico anti-repetição (6 últimos) faz um rodízio:
  tique e bocejo saem tanto quanto olhar em volta (~35/h cada, contra 15–25/h de tique e bocejo
  antes). Corrigido depois, com o dono: em foco o sorteio dos micros ignora o histórico dos 6
  últimos e fica só com "grupo diferente do último". No normal, digitando: olhar em volta
  65 / 47 / 58, tique 15 / 8 / 8 (sementes 1 / 2 / 3). A ordem do sorteio mudou, então os outros
  números do normal mexeram um pouco: atos 3 / 2 / 4, `anda` 4 / 1 / 5, `cruza` 1 / 0 / 1,
  hélice 4 / 4 / 26 s/h.
