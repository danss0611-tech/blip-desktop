# Inventário com carrossel e itens novos — plano de implementação

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Inventário com carrossel circular (sempre 3 itens) e quatro brinquedos novos — balão,
skate (com a cena do Blip andando), pipa e bomba de tinta (com manchas que atravessam o clique).

**Architecture:** Primeiro a arrumação: cada objeto solto (`_Pegavel`) passa a responder ao
clique, descrever o próprio desenho e devolver avisos (`fala`, `mancha`, `acabou`); um registro
`FABRICAS` em `aderecos.py` cria cada item e dá a ordem do menu. O `Comportamento` fica genérico.
Física e regras em Python puro; Qt só em `desenho_aderecos.py`, `inventario.py`,
`janela_mancha.py` e `app.py`.

**Tech Stack:** Python 3, PySide6, pytest.

**Spec:** `docs/superpowers/specs/2026-12-03-inventario-itens-design.md`

## Global Constraints

- Lógica em Python puro, testável sem Qt; Qt só no desenho e nas janelas.
- Medidas escalam com `k = lado / 64` (física) e `u = lado / 26` (desenho). Lado 48, 64 ou 88.
- Nada de janela ou timer a mais além das janelas de mancha; quadros só quando algo se mexe:
  todo item novo chega a `em_repouso` sozinho.
- Nada bloqueia clique no desktop: janela de mancha com `Qt.WindowType.WindowTransparentForInput`.
- Toda fala nova é gatilho em `falas_desktop.md` (tabela do topo + seção `## gatilho`), entra em
  `GATILHOS_SOLTOS` e passa em `test_todo_gatilho_do_codigo_tem_fala`. Voz: seco e curto, afeto
  sempre negado, faz tudo reclamando, nunca cruel, mora no PC.
- Cenas terminam limpas (`test_cada_cena_termina`, `test_cada_cena_de_adereco_termina_sem_sobras`)
  e o clique no Blip cancela.
- Um de cada item na tela (`nomes_fora`).
- **Antes da Task 1:** as mudanças não commitadas do passeio voando (`mundo.py`, `cenas.py`,
  `diretor.py`, `comportamento.py`, `falas_desktop.md`, testes, `LEIA-ME.md`, `ideias.md`)
  precisam estar commitadas à parte (decisão do dono), senão os commits das tasks as misturam.
- Cada task termina com `python -m pytest tests -q` inteiro verde; tasks de item terminam com
  os GIFs de conferência gerados em `ferramentas/saida/` e mostrados ao dono (a Task 3 põe
  `ferramentas/saida/` no `.gitignore`).
- O design fala em `ao_soltar()`; o plano usa o próprio `soltar()` de cada item para avisar
  (mesmo efeito, um método a menos).

## Review Focus

1. **Item que nunca assenta** (balão balançando, pipa com cauda, skate rolando devagar) deixa o
   relógio a 60 q/s para sempre — cada task de item tem um teste "chega a `em_repouso` em N s".
2. **Blip pequeno ou grande (48/88) e área estreita** — os testes de física de cada item são
   parametrizados com `lado` 48 e 88 e conferem que o objeto fica dentro da área.
3. **Cena do skate cancelada em qualquer momento** — o teste cancela em vários instantes e confere
   `mundo.altura_extra == 0`, o skate de volta como solto do menu e "skate" ainda fora.
4. **Guardar ou clicar de novo durante o estouro** (balão estourando, bomba que já estourou) —
   não pode dar dois "acabou", nem fala de guardar, nem erro.
5. **`dt` grande (0,1 s)** — nenhum item novo atravessa chão, teto ou parede.

---

### Task 1: Arrumação — objetos que respondem e avisam

**Files:**
- Modify: `blip_desktop/aderecos.py` (base `_Pegavel`, `Bola`, `Aviao`, `Livro`, novo `FABRICAS`)
- Modify: `blip_desktop/comportamento.py` (`NOMES_MENU`, `clicar_solto`, `soltar_solto`,
  `pegar_do_menu`, `_aderecos_passo`, `_saida_aderecos`, `nomes_fora`, novo `_tratar_avisos`)
- Modify: `blip_desktop/inventario.py` (`ITENS` derivado de `FABRICAS`)
- Test: `tests/test_aderecos.py`, `tests/test_inventario.py`

**Interfaces:**
- Produces (em `aderecos.py`, usados por todas as tasks seguintes):
  - `_Pegavel.clicar(self, gx: float, gy: float) -> None` — padrão: nada.
  - `_Pegavel.estado_desenho(self) -> dict` — chaves extras para `desenhar_adereco`; padrão `{}`.
  - `_Pegavel.avisar(self, *aviso) -> None` e `_Pegavel.avisos(self) -> list[tuple]` (devolve e
    esvazia). Avisos: `("fala", gatilho: str, chance: float)`, `("mancha", x, y, cor: int)`,
    `("acabou",)`.
  - `_Pegavel.surpreende: bool = True` — clique dá a cara de surpresa (Livro: `False`).
  - `FABRICAS: dict[str, tuple[str, Callable[[float, float, float, float, tuple], _Pegavel]]]`
    — `nome -> (rótulo, fabrica(gx, gy, u, k, area))`, na ordem do menu. Nesta task:
    `bola`/"Bola", `livro`/"Livro", `aviao`/"Avião".
  - `BATIDA_FORTE` passa de `comportamento.py` para `aderecos.py` (o Livro avisa `livro_bateu`).
- Produces (em `comportamento.py`): `NOMES_MENU = tuple(FABRICAS)`;
  `Comportamento._reservados: set[str]` (somado em `nomes_fora`; a Task 5 usa);
  `Comportamento._tratar_avisos(self, ident: int, s: _Solto) -> None`.

Regras que mudam de lugar (o comportamento visível não muda):
- `Bola.clicar` = peteleco + aviso `("fala", "bola_peteleco", 0.5)`.
- `Aviao.clicar` = derrubar; se voava, `("fala", "aviao_caiu", 0.6)`. `Aviao.soltar` avisa
  `("fala", "aviao_voou", 0.7)` quando não cai. `estado_desenho` → `{"lado": self.dir}`.
- `Livro.clicar` = alternar + `livro_abriu`/`livro_fechou` 0.6; `passo` avisa `livro_bateu` 0.5
  na batida forte (mesma regra de hoje). `estado_desenho` → `aberto, pagina, inclina, solto=True`.
- `jogou` continua no `soltar_solto` (é genérico: qualquer item arremessado forte).
- `_tratar_avisos`: `fala` só para `s.do_menu` (via `_falar_solto`); `acabou` → `s.sumindo = True`
  sem `inv_guarda`, ignorado se já sumindo; `mancha` → ignorado até a Task 7.

- [ ] **Step 1: Testes que falham**

```python
# tests/test_aderecos.py
def test_fabricas_na_ordem_do_menu():
    assert list(FABRICAS)[:3] == ["bola", "livro", "aviao"]
    assert FABRICAS["aviao"][0] == "Avião"

@pytest.mark.parametrize("nome", ["bola", "livro", "aviao"])
def test_fabrica_cria_objeto_com_nome(nome):
    o = FABRICAS[nome][1](500, 500, 64 / 26, 1.0, AREA)
    assert o.nome == nome and o.avisos() == []

def test_clicar_bola_avisa_fala_e_esvazia():
    b = Bola(500, 500, 7, 1.0)
    b.clicar(490, 500)
    assert ("fala", "bola_peteleco", 0.5) in b.avisos()
    assert b.avisos() == []

def test_livro_clicar_abre_e_nao_surpreende():
    lv = Livro(500, 500, 64 / 26)
    lv.clicar(500, 500)
    assert lv.aberto and not lv.surpreende
    assert lv.estado_desenho()["aberto"] is True
```

```python
# tests/test_inventario.py
def test_objeto_de_cena_nao_fala(comp):
    b = Bola(900, 500, 7, 1.0)
    ident = comp.soltar(b)                  # sem do_menu
    comp._fala_solto_em = -1e9
    comp.clicar_solto(ident, 890, 500)
    assert not comp.falando
```

- [ ] **Step 2:** `python -m pytest tests/test_aderecos.py tests/test_inventario.py -q` → FAIL
  (`FABRICAS` não existe).
- [ ] **Step 3:** Implementar as interfaces acima e trocar os ramos `isinstance` do
  `Comportamento` por `o.clicar`, `o.estado_desenho()`, `FABRICAS[nome][1](...)` e
  `_tratar_avisos` (chamado depois de `clicar`, `soltar` e de cada `passo` em `_aderecos_passo`).
  `inventario.ITENS = tuple((n, r) for n, (r, _) in FABRICAS.items())`.
- [ ] **Step 4:** `python -m pytest tests -q` → tudo verde, sem mudar expectativa de teste antigo.
- [ ] **Step 5:** Commit `refactor: objetos soltos respondem ao clique e avisam o cérebro`.

---

### Task 2: Carrossel circular e fechar ao se afastar

**Files:**
- Create: `blip_desktop/carrossel.py`
- Modify: `blip_desktop/inventario.py`, `blip_desktop/app.py` (passa `comp.k` ao `passo`)
- Test: `tests/test_carrossel.py` (novo), `tests/test_inventario.py`

**Interfaces:**
- Produces (`carrossel.py`, Python puro):
  - `DESLIZA_S = 0.15`, `LONGE_PX = 150.0`
  - `class Carrossel(n: int, visiveis: int = 3)`: `inicio: int`; `andar(passo: int) -> None`
    (circular; começa o deslize); `indices() -> list[int]` (os 3 visíveis);
    `passo(dt: float) -> None`; `desliza: float` (deslocamento em células, vai a 0 em
    `DESLIZA_S`); `animando: bool`.
  - `longe_demais(caixa: tuple[float, float, float, float], cx: float, cy: float, k: float) -> bool`
    — distância do cursor ao retângulo `(x, y, w, h)` maior que `LONGE_PX * k`.
- `JanelaInventario.passo(..., segurando: bool = False, k: float = 1.0)`; o `Carrossel` vive na
  janela (a posição fica entre aberturas). Setas `‹ ›` nas laterais (`FOLGA[0]` cresce para
  caber); `wheelEvent` anda ±1; clique em seta zera o ocioso. Com `segurando`, nunca fecha.

- [ ] **Step 1: Testes que falham**

```python
# tests/test_carrossel.py
def test_comeca_nos_tres_primeiros():
    assert Carrossel(7).indices() == [0, 1, 2]

def test_anda_um_e_da_a_volta():
    c = Carrossel(7)
    c.andar(-1)
    assert c.indices() == [6, 0, 1]
    for _ in range(7):
        c.andar(+1)
    assert c.indices() == [6, 0, 1]

def test_deslize_termina():
    c = Carrossel(7); c.andar(1)
    assert c.animando and c.desliza != 0
    c.passo(0.2)
    assert not c.animando and c.desliza == 0

def test_longe_demais_escala_com_k():
    caixa = (100, 100, 200, 70)
    assert not longe_demais(caixa, 300 + 140, 135, 1.0)
    assert longe_demais(caixa, 300 + 160, 135, 1.0)
    assert not longe_demais(caixa, 300 + 160, 135, 1.375)
```

```python
# tests/test_inventario.py (qapp + comp, como os testes atuais)
def test_seta_mostra_o_proximo_item(comp): ...      # clique na seta direita → célula 0 vira "livro"
def test_rodinha_anda_o_carrossel(comp): ...         # QWheelEvent → indices muda
def test_inventario_fecha_com_mouse_longe(comp): ... # passo com cursor a 400 px → saindo
def test_inventario_nao_fecha_longe_se_segurando(comp): ...
def test_carrossel_lembra_entre_aberturas(comp): ... # anda, fecha, abre → mesmos índices
```

- [ ] **Step 2:** `python -m pytest tests/test_carrossel.py tests/test_inventario.py -q` → FAIL.
- [ ] **Step 3:** Implementar `carrossel.py`; no inventário, `_qual` e o desenho usam
  `carrossel.indices()` e `desliza` (as células deslizam e o item que entra/sai é recortado
  pela caixa); `app.py` passa `comp.k`.
- [ ] **Step 4:** `python -m pytest tests -q` → verde. Rodar o app (`python -m blip_desktop`) e
  conferir à mão: setas, rodinha, fechar ao se afastar.
- [ ] **Step 5:** Commit `feat: inventário em carrossel com setas e rodinha, fecha ao se afastar`.

---

### Task 3: Balão de festa (+ modo `solto` da folha)

**Files:**
- Modify: `blip_desktop/aderecos.py` (classe `BalaoFesta`, nome `"balao"`), `FABRICAS`
  (`"balao"`/"Balão", depois de `aviao`)
- Modify: `blip_desktop/desenho_aderecos.py` (`_balao`, `TAMANHO`, `caixa("balao") = 9.0`)
- Modify: `blip_desktop/comportamento.py` (`GATILHOS_SOLTOS` += `inv_balao`, `balao_estourou`)
- Modify: `falas_desktop.md`, `ferramentas/folha.py`
- Test: `tests/test_aderecos.py`, `tests/test_inventario.py`

**Interfaces:**
- `BalaoFesta(x, y, u, k, area)`; atributos `murcho: bool`, `estourando: bool`; constantes
  `BALAO_ASSENTA_S = 4.0`, `BALAO_MURCHA_S = 30.0`, `BALAO_ESTOURO_S = 0.5`.
  Física: empuxo para cima, arrasto alto (leve), quique mole no teto (`area[1]`) e nas paredes.
  No teto e quase parado por `BALAO_ASSENTA_S` → parado. `BALAO_MURCHA_S` no teto → `murcho`:
  encolhe, empuxo vira descida lenta, pousa no chão e para. Pego murcho continua murcho.
  `clicar` → `estourando` por `BALAO_ESTOURO_S` (confete), depois avisa `("acabou",)`; avisa
  `("fala", "balao_estourou", 1.0)` no clique. Clique durante o estouro: nada.
- `estado_desenho()` → `{"murcho": 0..1, "estouro": 0..1 ou ausente, "fio": ângulo do barbante, "t": s}`.
- Produces (folha): `python ferramentas/folha.py solto SAIDA.gif NOME [cair|jogar|clicar] [SEGUNDOS]`
  — pega `NOME` do menu no meio da tela, solta parado (`cair`), em movimento (`jogar`) ou solta e
  clica 1,5 s depois (`clicar`); grava a tela inteira reduzida com o Blip e os soltos.

- [ ] **Step 1: Testes que falham**

```python
@pytest.mark.parametrize("lado", [48, 88])
def test_balao_sobe_ate_o_teto_e_assenta(lado):
    k, u = lado / 64, lado / 26
    b = BalaoFesta(900, 700, u, k, AREA)
    passar(b, 3.0)
    assert AREA[1] <= b.y < AREA[1] + 6 * u
    passar(b, 4.5)
    assert b.em_repouso

def test_balao_murcha_e_desce_ao_chao():
    b = BalaoFesta(900, 700, 64 / 26, 1.0, AREA)
    passar(b, 31.0)
    assert b.murcho
    passar(b, 25.0)
    assert b.em_repouso and b.y > AREA[3] - 80

def test_balao_arremessado_desacelera_e_volta_a_subir(): ...   # vx alto → |vx| < 30 em 2 s; vy < 0
def test_balao_pego_murcho_continua_murcho(): ...
def test_balao_clicado_estoura_e_avisa_acabou_uma_vez():
    b = BalaoFesta(900, 500, 64 / 26, 1.0, AREA)
    b.clicar(900, 500)
    b.clicar(900, 500)
    passar(b, 0.6)
    assert [a for a in b.avisos() if a == ("acabou",)] == [("acabou",)]

def test_balao_dt_grande_nao_atravessa_teto(): ...             # passo(0.1) × 50
```

```python
# tests/test_inventario.py
def test_balao_estourado_volta_ao_inventario(comp):
    ident = comp.pegar_do_menu("balao", 900, 500)
    comp.soltar_solto(ident, 900, 500)
    comp.apertar_solto(ident, 900, 500); comp.soltar_solto(ident, 900, 500)   # clique
    rodar(comp, 1.0)
    assert "balao" not in comp.nomes_fora()
def test_guardar_balao_durante_estouro_nao_duplica(comp): ...
```

Acrescentar `"balao"` (e estados `murcho`, `estouro`) em `test_desenho_aderecos_sem_erro`.

- [ ] **Step 2:** rodar os testes novos → FAIL.
- [ ] **Step 3:** Implementar `BalaoFesta`, desenho (balão com brilho, nó, barbante que segue
  `fio`, confete curto), falas na voz (`inv_balao`, `balao_estourou`, 3+ falas cada) e o modo
  `solto` do `folha.py`.
- [ ] **Step 4:** `python -m pytest tests -q` → verde. Gerar e mostrar:
  `python ferramentas/folha.py solto ferramentas/saida/balao_jogar.gif balao jogar 8`,
  `... balao_clicar.gif balao clicar 3`, `... balao_murcha.gif balao cair 40`.
- [ ] **Step 5:** Commit `feat: balão de festa no inventário`.

---

### Task 4: Skate (objeto solto)

**Files:** `aderecos.py` (classe `Skate`, `"skate"`/"Skate"), `desenho_aderecos.py`
(`_skate`, `caixa("skate") = 7.0`), `comportamento.py` (`GATILHOS_SOLTOS` += `inv_skate`,
`skate_kickflip`), `falas_desktop.md`. Test: `tests/test_aderecos.py`.

**Interfaces:**
- `Skate(x, y, u, k)`; `no_chao: bool`; constantes `SKATE_ATRITO = 0.25` (1/s), `SKATE_PULO`
  (kickflip), `SKATE_FLIP_S = 0.45`. Tábua ~11 u × 3 u com rodinhas. Pouco atrito no chão, sem
  quique alto; parede: `vx` inverte e perde metade, e a tábua dá uma volta visual (`giro` 0..1
  em 0,4 s). `clicar` no chão → pulo + `flip` 0..1; cai de rodas para baixo; avisa
  `("fala", "skate_kickflip", 0.5)`. No ar, clique não faz nada.
- `estado_desenho()` → `{"flip": 0..1, "giro": 0..1, "rodas": ângulo}`.

- [ ] **Step 1: Testes que falham**

```python
def test_skate_rola_mais_longe_que_a_bola():
    s, b = Skate(300, AREA[3] - 10, 64 / 26, 1.0), Bola(300, AREA[3] - 10, 7, 1.0)
    s.vx = b.vx = 900
    s.no_chao = b.no_chao = True
    passar(s, 2.0); passar(b, 2.0)
    assert s.x > b.x

@pytest.mark.parametrize("lado", [48, 88])
def test_skate_bate_na_parede_volta_e_fica_dentro(lado): ...
def test_kickflip_pula_e_volta_parado_de_rodas_para_baixo(): ...   # após 3 s: em_repouso, flip == 0
def test_skate_chega_a_repouso(): ...                               # arremessado forte → em_repouso em 15 s
def test_skate_dt_grande_nao_atravessa(): ...
```

- [ ] **Step 2:** FAIL. **Step 3:** implementar classe, desenho, falas (`inv_skate`,
  `skate_kickflip`). **Step 4:** suíte verde; GIFs `skate jogar 6` e `skate clicar 3`.
- [ ] **Step 5:** Commit `feat: skate no inventário`.

---

### Task 5: O Blip anda de skate (entregue ou sozinho)

**Files:** `mundo.py` (`altura_extra`), `diretor.py` (`Evento.SKATE` no catálogo, ato,
grupo `"adereco"`, peso 6), `cenas.py` (cena `SKATE`, `SO_NO_CHAO`), `comportamento.py`
(entrega, contexto, montar/desmontar, susto de passagem, qual `"pes"` da mão),
`falas_desktop.md`, `ferramentas/folha.py` (cena `SKATE` põe um skate no chão antes).
Test: `tests/test_mundo.py`, `tests/test_cenas.py`, `tests/test_inventario.py`.

**Interfaces:**
- `Mundo.altura_extra: float = 0.0` (px) — `_chao_y()` devolve `area[1] + area[3] - altura_extra`.
- `Comportamento.skate_largado() -> int | None` — id de um `Skate` do menu, não pego, não
  sumindo, parado no chão.
- `Comportamento.montar_skate(ident: int) -> bool` — recolhe o solto, põe `"skate"` em
  `_reservados`, `mundo.altura_extra = 3.0 * u`, `segurar("skate", "pes", ja=True)`.
  `qual="pes"`: ponto fixo embaixo da base do corpo, em u do quadro, **sem** o `bob`.
- `Comportamento.desmontar_skate() -> int | None` — se montado: `altura_extra = 0`, `largar()`,
  cria `Skate` do menu no chão em `mundo.x`, tira de `_reservados`; devolve o id.
- `ENTREGA_DIST = 1.0` (× lado): soltar um skate do menu com `|gx - mundo.x| < lado` e `gy` acima
  do chão até 2 lados, com o Blip `livre`, acordado e `mundo.estado == "chao"` → `encenar(SKATE)`.
  Senão, se estava perto: `("fala", "skate_depois", 0.5)`.
- Susto de passagem: skate do menu solto com `|vx| > 300·k` cruzando a menos de 0,4 lado do Blip
  → `reagir(Humor.SURPRESO, 0.6)` uma vez por passagem (flag em `_Solto`).
- `_contexto`: tira `Evento.SKATE` de `permitidos` quando `skate_largado()` é `None`.
- Cena `_skate(ator)`: pega `skate_largado()` (ou o que acabou de ser entregue); anda até ele
  (`ate_chegar(6)`); `montar_skate`; fala `skate_sobe` (chance); por `rng.uniform(6, 10)` s anda
  para alvos alternados de 3 a 5 lados para cada lado, dentro da área, com o corpo balançando;
  fala `skate_desce`; `finally: desmontar_skate()`. Sem andar rápido e sem pulo.

- [ ] **Step 1: Testes que falham**

```python
def test_altura_extra_levanta_o_chao(): ...                      # test_mundo
def test_skate_entregue_comeca_a_volta_e_termina_limpo(comp):
    x, y = comp.mundo.x, comp.mundo.y - 20
    ident = comp.pegar_do_menu("skate", x, y)
    comp.soltar_solto(ident, x, y)
    assert comp.diretora.ativa == Evento.SKATE
    rodar(comp, 2.0)
    assert comp.mundo.altura_extra > 0 and "skate" in comp.nomes_fora()
    rodar(comp, 14.0)
    assert comp.diretora.ativa is None and comp.mundo.altura_extra == 0
    assert comp.skate_largado() is not None
def test_skate_solto_longe_nao_comeca_cena(comp): ...
def test_skate_entregue_dormindo_nao_comeca_cena(comp): ...
@pytest.mark.parametrize("t", [0.2, 1.5, 4.0, 9.0])
def test_clique_cancela_a_volta_e_deixa_o_skate(comp, t): ...   # altura_extra 0, skate solto do menu
def test_evento_skate_so_com_skate_parado_no_chao(comp): ...     # _contexto().permitidos
def test_skate_arremessado_passando_assusta(comp): ...
```

- [ ] **Step 2:** FAIL. **Step 3:** implementar; falas `skate_sobe`, `skate_desce`,
  `skate_depois` (e na tabela de gatilhos). **Step 4:** suíte verde (inclui
  `test_cada_cena_termina` com SKATE); GIF `python ferramentas/folha.py cena
  ferramentas/saida/skate_cena.gif SKATE`.
- [ ] **Step 5:** Commit `feat: o Blip anda de skate quando recebe ou acha um no chão`.

---

### Task 6: Pipa

**Files:** `aderecos.py` (classe `Pipa`, `"pipa"`/"Pipa"), `desenho_aderecos.py` (`_pipa`,
`caixa("pipa") = 10.0`), `comportamento.py` (`GATILHOS_SOLTOS` += `inv_pipa`, `pipa_voou`,
`pipa_puxao`), `falas_desktop.md`. Test: `tests/test_aderecos.py`.

**Interfaces:**
- `Pipa(x, y, u, k)`; constantes `PIPA_DESCE` (velocidade final de queda, bem menor que a do
  avião: ~70·k px/s), `PIPA_ATRASO_S = 0.25`, `PIPA_PUXAO`, `CAUDA_N = 6`.
  Solta parada: desce flutuando com balanço lateral; arremessada: vai para o lado do arremesso
  e o `vx` decai devagar. Pega: **sobrescreve `_seguir`** — vai até o alvo com mola amortecida de
  constante `PIPA_ATRASO_S` (fica atrás do cursor), inclinada pela velocidade. `clicar` no ar:
  puxão para cima + `("fala", "pipa_puxao", 0.5)`; no chão: pulinho. `soltar` com velocidade
  acima de 140·k avisa `("fala", "pipa_voou", 0.6)`. Cauda: `CAUDA_N` pontos que seguem com
  atraso e assentam no chão (necessário para `parada`).
- `estado_desenho()` → `{"inclina": rad, "cauda": tuple[(dx, dy) em u relativos ao centro], "t": s}`.

- [ ] **Step 1: Testes que falham**

```python
def test_pipa_desce_bem_mais_devagar_que_cair():
    p = Pipa(900, 300, 64 / 26, 1.0)
    passar(p, 1.0)
    assert p.y - 300 < 120
@pytest.mark.parametrize("lado", [48, 88])
def test_pipa_pousa_dentro_da_area_e_assenta(lado): ...          # em_repouso em 20 s
def test_pipa_arremessada_vai_para_o_lado(): ...
def test_pipa_arrastada_fica_atras_do_cursor():
    p = Pipa(500, 500, 64 / 26, 1.0)
    p.pegar(500, 500); p.arrastar(800, 500); p.passo(1 / 60, AREA)
    assert 800 - p.x > 100
    for _ in range(90): p.passo(1 / 60, AREA)
    assert abs(800 - p.x) < 5
def test_puxao_sobe(): ...
def test_pipa_dt_grande_nao_atravessa(): ...
```

- [ ] **Step 2:** FAIL. **Step 3:** implementar. **Step 4:** suíte verde; GIFs `pipa cair 12`,
  `pipa jogar 10`, `pipa clicar 4`.
- [ ] **Step 5:** Commit `feat: pipa no inventário`.

---

### Task 7: Bomba de tinta e manchas (lógica)

**Files:**
- Create: `blip_desktop/manchas.py`
- Modify: `aderecos.py` (classe `BombaTinta`, `"tinta"`/"Tinta"), `desenho_aderecos.py`
  (`_tinta`, `PALETA_TINTA` de 5 cores, `caixa("tinta") = 5.0`), `comportamento.py`
  (`self.manchas`, `Saida.manchas`, `repouso`, aviso `mancha`, `GATILHOS_SOLTOS` += `inv_tinta`,
  `tinta_estourou`, `tinta_quase`), `falas_desktop.md`
- Test: `tests/test_manchas.py` (novo), `tests/test_aderecos.py`, `tests/test_inventario.py`

**Interfaces:**
- `manchas.py`: `MANCHA_S = 6.0`, `MANCHA_FADE_S = 1.0`, `MANCHAS_MAX = 3`;
  `@dataclass Mancha(id: int, x: float, y: float, cor: int, semente: int, idade: float = 0.0)`
  com `alfa: float` (1 até `MANCHA_S`, cai a 0 em `MANCHA_FADE_S`);
  `class Manchas`: `nova(x, y, cor, semente) -> Mancha` (passou de 3, tira a mais velha),
  `passo(dt)`, `lista() -> list[Mancha]`, `repouso: bool` (nenhuma em fade).
- `BombaTinta(x, y, u, k, cor: int = 0)`; `TINTA_ESTOURA = 250.0` (× k). Física de bola sem
  quique. Bate no chão ou parede acima de `TINTA_ESTOURA·k` → avisa `("mancha", x, y, cor)`,
  `("fala", "tinta_estourou", 0.7)`, `("acabou",)`, uma vez. Abaixo disso, assenta. `clicar` →
  estoura no lugar.
- `Comportamento`: a fábrica recebe a cor de `self._rng.randrange(5)`. Aviso `mancha` →
  se a menos de 1 lado do Blip, a mancha vai para o chão ao lado dele (`mundo.x ± 0.8·lado`) e a
  fala vira `tinta_quase`; senão `manchas.nova(x, y, cor, rng.randrange(1 << 30))`.
  `Saida.manchas: list[Mancha]`; `Saida.repouso` também exige `manchas.repouso`.

- [ ] **Step 1: Testes que falham**

```python
# tests/test_manchas.py
def test_no_maximo_tres_e_sai_a_mais_velha():
    m = Manchas()
    ids = [m.nova(i * 100, 500, 0, i).id for i in range(4)]
    assert [x.id for x in m.lista()] == ids[1:]
def test_alfa_parado_depois_fade_e_some():
    m = Manchas(); m.nova(100, 500, 0, 1)
    m.passo(5.9); assert m.lista()[0].alfa == 1.0 and m.repouso
    m.passo(0.6); assert 0 < m.lista()[0].alfa < 1 and not m.repouso
    m.passo(0.6); assert m.lista() == []
```

```python
# tests/test_aderecos.py
def test_bomba_jogada_estoura_uma_vez_no_chao(): ...      # avisos: 1 mancha, 1 acabou
def test_bomba_pousada_devagar_nao_estoura(): ...         # solta a 3 px do chão
def test_bomba_clicada_estoura(): ...
@pytest.mark.parametrize("lado", [48, 88])
def test_bomba_estoura_na_parede_dentro_da_area(lado): ...
```

```python
# tests/test_inventario.py
def test_bomba_do_menu_deixa_mancha_e_volta_ao_inventario(comp): ...
def test_bomba_no_blip_mancha_ao_lado_e_fala_quase(comp): ...
```

- [ ] **Step 2:** FAIL. **Step 3:** implementar. **Step 4:** suíte verde; GIF `tinta jogar 9`
  (o modo `solto` do `folha.py` desenha as manchas de `Saida.manchas` também).
- [ ] **Step 5:** Commit `feat: bomba de tinta e manchas (lógica)`.

---

### Task 8: Janela de mancha (atravessa o clique)

**Files:** Create `blip_desktop/janela_mancha.py`; modify `desenho_aderecos.py`
(`desenhar_mancha(p, raio_px: float, cor: int, semente: int)` — forma irregular determinística:
mancha central + gotas), `app.py` (`_aplicar_manchas`, `proprias()` inclui as manchas).
Test: `tests/test_janela.py`, `tests/test_app.py`.

**Interfaces:**
- `JanelaMancha(lado: float)` com os flags das outras janelas **mais**
  `Qt.WindowType.WindowTransparentForInput`; `aplicar(m: Mancha) -> None` move uma vez, só
  chama `update()` quando o `alfa` muda. Tamanho: `MANCHA_RAIO = 1.1` lado de raio.
- `Motor._aplicar_manchas(s)`: uma janela por `Mancha.id`; fecha as que saíram da lista.

- [ ] **Step 1: Testes que falham**

```python
def test_janela_de_mancha_deixa_o_clique_passar(qapp):
    j = JanelaMancha(64)
    assert j.windowFlags() & Qt.WindowType.WindowTransparentForInput
def test_motor_cria_e_fecha_janelas_de_mancha(...): ...   # Saida falsa com 1 mancha, depois nenhuma
def test_desenho_mancha_sem_erro(qapp): ...
```

- [ ] **Step 2:** FAIL. **Step 3:** implementar. **Step 4:** suíte verde; rodar o app, jogar a
  bomba, clicar através da mancha num ícone do desktop e ver que o clique passa; conferir no
  Gerenciador de Tarefas que, com tudo parado, o uso volta ao de antes (~5% de um núcleo).
- [ ] **Step 5:** Commit `feat: manchas de tinta na tela, transparentes ao mouse`.

---

### Task 9: Documentação

**Files:** `LEIA-ME.md` (tabela "Com o mouse": setas/rodinha, fechar ao se afastar, balão,
skate e entregar ao Blip, pipa, bomba e mancha; lista do inventário com os 7; o ato do skate em
"O que ele faz sozinho"; o modo `solto` do `folha.py` em "Para quem mexe no código"),
`docs/superpowers/ideias.md` (mover "Menu do inventário" e "Itens novos" para **Feito**, com
onde está; deixar conquistas e chapéus em "Próximo").

- [ ] **Step 1:** editar os dois arquivos. **Step 2:** `python -m pytest tests -q` → verde.
- [ ] **Step 3:** Commit `docs: inventário em carrossel e itens novos no LEIA-ME e nas ideias`.
