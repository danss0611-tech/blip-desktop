# Rabisco e papel de presente — plano de implementação

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Dois objetos novos no correio entre Blips: o rabisco (bilhetinho desenhado com o mouse) e o papel de presente (embrulha uma caixa fechada; quem recebe rasga antes de abrir).

**Architecture:** A grade do rabisco é Python puro num módulo novo (`rabisco.py`), usado pelo correio, pelo adereço e pelo widget. O presente é uma marca na `CaixaPapelao` (`embrulho`) que viaja como campo opcional `"presente"` do envio `"caixa"`, invisível para Blips antigos. Papel, rabisco e papel de presente passam a dividir uma base de física `_Folha`.

**Tech Stack:** Python 3.12, PySide6, pytest.

**Spec:** `docs/superpowers/specs/2026-12-04-rabisco-e-presente-design.md`

## Global Constraints

- Grade do rabisco **48 × 32**, valores **0..5** (0 = vazio, 1..5 = `PALETA_TINTA[v-1]`); na rede, `str` de **1536** caracteres `'0'..'5'`, linha por linha.
- Rabisco de fora malformado → **rabisco em branco** (não recusa o objeto).
- **4 estampas** (`N_ESTAMPAS = 4`): listras, bolinhas, estrelas, xadrez.
- Envio de caixa embrulhada: `"tipo": "caixa"` + `"presente": {"estampa": n}`; nenhum tipo de envio novo. Envio sem presente fica **byte a byte igual ao de hoje**.
- O papel de presente **não** entra em `correio.OBJETOS`.
- `NA_CARTA = {"papel", "rabisco"}`; o rabisco **não** vai no aviãozinho.
- Rasgar e abrir são **dois cliques**.
- Inventário (carrossel): `rabisco` logo depois de `papel`; `embrulho` (rótulo "Presente") logo depois de `caixa`.
- Falas novas: `inv_rabisco`, `inv_embrulho`, `rabisco_chegou`, `rabisco_visto`, `presente_embrulhou`, `presente_chegou`, `presente_rasgou`, no tom e tamanho dos grupos de carta/caixa.
- A árvore de trabalho já tem mudanças não commitadas da v1.2.x **nos mesmos arquivos**. Commitar só se a pessoa autorizou; senão, pule os passos de commit.
- Linha de base: 686 testes passam; `test_agarrar_a_linha_solta_volta_a_empinar` é instável (falha às vezes, sem relação com isto).

## Review Focus

1. **Blip antigo recebendo presente** — tem de virar caixa comum com tudo dentro: `ler_carta` de hoje ignora a chave `"presente"` (teste na Task 2).
2. **Mouse rápido no rabisco** — o traço não pode ter buracos entre dois eventos de movimento distantes (teste de `riscar` com pontos distantes, Task 1).
3. **Traço saindo da área** — arrastar para fora da área de desenho não pode dar erro nem escrever fora da grade (teste com pontos negativos/além da borda, Task 1).
4. **Soltar o papel de presente em caixa aberta / já embrulhada / enviando** — ele só cai, e não some (testes na Task 4).
5. **Presente de outro Blip clicado duas vezes depressa** — o 1º clique rasga, o 2º (depois da cena) espalha; nunca espalha sem rasgar (teste na Task 3).

---

### Task 1: Grade do rabisco e rabisco no correio

**Files:**
- Create: `blip_desktop/rabisco.py`
- Modify: `blip_desktop/correio.py` (OBJETOS, NA_CARTA)
- Test: `tests/test_rabisco.py`, `tests/test_correio.py`

**Interfaces:**
- Produces (`rabisco.py`, sem Qt):
  - `W, H = 48, 32`; `N_CORES = 5`; `VAZIO: str = "0" * (W * H)`
  - `conferir(p) -> str` — `p` válido volta igual; qualquer outra coisa → `VAZIO`.
  - `valor(pontos: str, x: int, y: int) -> int` — 0 fora da grade.
  - `riscar(pontos: str, a: tuple[int, int], b: tuple[int, int], cor: int) -> str` — linha de `a` a `b` (inclusive), cortada na grade; `cor` 0 apaga; `cor` fora de 0..5 → sem mudança.
  - `vazio(pontos: str) -> bool`
- Produces (`correio.py`): `OBJETOS["rabisco"]` com dados `{"pontos": str}`; `_rabisco_criar` monta `aderecos.Rabisco` (Task 3) com `pontos` e `de = d.get("_de", "")`.

- [ ] **Step 1: Testes da grade** em `tests/test_rabisco.py`:

```python
from blip_desktop import rabisco as r

def test_conferir():
    assert r.conferir(r.VAZIO) == r.VAZIO
    bom = "5" + r.VAZIO[1:]
    assert r.conferir(bom) == bom
    for ruim in (None, 3, "0" * 1535, "0" * 1537, "6" + r.VAZIO[1:], "a" + r.VAZIO[1:], ["0"] * 1536):
        assert r.conferir(ruim) == r.VAZIO

def test_riscar_liga_pontos_distantes():
    p = r.riscar(r.VAZIO, (0, 0), (47, 0), 2)
    assert all(r.valor(p, x, 0) == 2 for x in range(48))
    d = r.riscar(r.VAZIO, (0, 0), (10, 31), 1)            # diagonal íngreme: uma por linha, sem buraco
    assert all(any(r.valor(d, x, y) == 1 for x in range(48)) for y in range(32))

def test_riscar_fora_da_grade_nao_quebra():
    p = r.riscar(r.VAZIO, (-10, -5), (60, 40), 3)
    assert len(p) == 1536 and set(p) <= set("012345")
    assert r.valor(p, -1, 0) == 0 and r.valor(p, 48, 0) == 0

def test_borracha_e_cor_invalida():
    p = r.riscar(r.VAZIO, (5, 5), (5, 5), 4)
    assert r.riscar(p, (5, 5), (5, 5), 0) == r.VAZIO
    assert r.riscar(p, (1, 1), (2, 2), 9) == p
    assert r.vazio(r.VAZIO) and not r.vazio(p)
```

- [ ] **Step 2:** `python -m pytest tests/test_rabisco.py -q` → FAIL (módulo não existe).
- [ ] **Step 3:** Implementar `blip_desktop/rabisco.py` (Bresenham com corte por ponto; `riscar` monta uma lista e devolve `"".join`).
- [ ] **Step 4:** `python -m pytest tests/test_rabisco.py -q` → PASS.
- [ ] **Step 5: Testes do correio** em `tests/test_correio.py`:

```python
def test_rabisco_ida_e_volta_e_na_carta():
    pts = rabisco.riscar(rabisco.VAZIO, (1, 1), (9, 9), 3)
    corpo = correio.para_envio([{"tipo": "rabisco", "pontos": pts}], "carta")
    assert correio.conferir_carta(corpo) == [{"tipo": "rabisco", "pontos": pts}]
    assert correio.cabe_em("carta", "rabisco") and correio.cabe_em("caixa", "rabisco")
    assert not correio.cabe_em("carta", "bola")

def test_rabisco_malformado_chega_em_branco():
    for ruim in ("9" * 1536, "0", 7, None):
        assert correio.conferir_item({"tipo": "rabisco", "pontos": ruim}) == {"tipo": "rabisco", "pontos": rabisco.VAZIO}
```

- [ ] **Step 6:** rodar → FAIL. **Step 7:** registrar `"rabisco"` em `OBJETOS` (`salvar`: `{"pontos": rabisco.conferir(o.pontos)}`; `conferir`: `{"pontos": rabisco.conferir(d.get("pontos"))}`; `criar`: import tardio de `Rabisco`, como `_papel_criar`) e `NA_CARTA = frozenset({"papel", "rabisco"})`. Atualizar a docstring do módulo ("A carta só leva papel e rabisco"). O teste de `criar` fica para a Task 3.
- [ ] **Step 8:** `python -m pytest tests/test_rabisco.py tests/test_correio.py -q` → PASS.
- [ ] **Step 9: Commit** `feat: grade do rabisco e rabisco no correio`.

---

### Task 2: Presente no envio e na rede

**Files:**
- Modify: `blip_desktop/correio.py`, `blip_desktop/rede.py`
- Test: `tests/test_correio.py`

**Interfaces:**
- Produces:
  - `correio.N_ESTAMPAS = 4`
  - `correio.para_envio(objetos, tipo="carta", presente: int | None = None) -> dict` — põe `"presente": {"estampa": presente % N_ESTAMPAS}` **só** com `tipo == "caixa"` e `presente is not None`.
  - `correio.conferir_presente(d) -> int | None` — `None` se não é caixa, se falta a chave, se não é dict, se `estampa` não é `int` ou é `bool`; senão `estampa % N_ESTAMPAS`.
  - `rede.montar_carta(meu_id, objetos, tipo="carta", presente=None) -> bytes`
  - `rede.ler_carta(dados) -> tuple[str, list[dict], str, int | None] | None` (4º = presente)
  - `Rede.enviar(par_id, objetos, tipo="carta", presente=None) -> bool`
  - Evento `("chegou", rotulo, itens, tipo, presente)` (5 posições).

- [ ] **Step 1: Testes**:

```python
def test_presente_viaja_so_na_caixa():
    c = correio.para_envio([], "caixa", presente=6)
    assert c["presente"] == {"estampa": 2} and correio.conferir_presente(c) == 2
    assert "presente" not in correio.para_envio([], "carta", presente=1)
    assert correio.para_envio([{"tipo": "bola"}], "caixa") == {"v": 1, "tipo": "caixa", "objetos": [{"tipo": "bola"}]}

def test_conferir_presente_estranho():
    for p in (None, 3, "x", {"estampa": True}, {"estampa": "1"}, {}):
        assert correio.conferir_presente({"tipo": "caixa", "objetos": [], "presente": p}) is None
    assert correio.conferir_presente({"tipo": "carta", "objetos": [], "presente": {"estampa": 1}}) is None

def test_rede_leva_presente_e_blip_antigo_ignora():
    dados = montar_carta("id1", [{"tipo": "bola"}], "caixa", presente=3)
    assert ler_carta(dados) == ("id1", [{"tipo": "bola"}], "caixa", 3)
    assert ler_carta(montar_carta("id1", [], "carta")) == ("id1", [], "carta", None)
    # Blip antigo: só lê "objetos" e "tipo"
    d = json.loads(dados)
    assert correio.conferir_carta(d) == [{"tipo": "bola"}] and correio.conferir_tipo(d) == "caixa"
```

- [ ] **Step 2:** rodar → FAIL. **Step 3:** implementar em `correio.py` e `rede.py` (`_mandar`/recepção passam o 5º campo adiante). Ajustar os testes existentes que desempacotam `ler_carta` em 3 ou o evento `"chegou"` em 4 posições.
- [ ] **Step 4:** `python -m pytest tests/test_correio.py tests/test_rede*.py -q` → PASS.
- [ ] **Step 5: Commit** `feat: presente viaja como marca da caixa`.

---

### Task 3: Adereços — `_Folha`, `Rabisco`, `PapelPresente` e caixa embrulhada

**Files:**
- Modify: `blip_desktop/aderecos.py`
- Test: `tests/test_aderecos.py`, `tests/test_correio.py`

**Interfaces:**
- Produces:
  - `_Folha(_Assenta)`: a física de hoje do `Papel` (balanço, `PAPEL_*`, pulinho no clique, `estado_desenho` base com `inclina`, `de`, `deitado`). `Papel(_Folha)` fica com `texto`, `menu = "escrever"` e o mesmo comportamento de hoje.
  - `Rabisco(_Folha)`: `nome = "rabisco"`, `menu = "rabiscar"`, `pontos: str = rabisco.VAZIO`; `estado_desenho` acrescenta `"pontos"`. **Não** é subclasse de `Papel` (o aviãozinho e `escrever_papel` usam `isinstance(..., Papel)`).
  - `PapelPresente(_Folha)`: `nome = "embrulho"`, `menu = ""`, `estampa: int = 0`; `estado_desenho` acrescenta `"estampa"`.
  - `CaixaPapelao`: `embrulho: int | None = None`; `rasgo: float` (0 → 1 durante a cena, `PRESENTE_RASGA_S = 0.6`); `rasgado: int | None` (estampa do papel que está voando, para o desenho).
    - `embrulhar(estampa: int) -> bool`: só fechada (`not aberta and abre == 0`), sem `enviando`, sem embrulho → `embrulho = estampa % N_ESTAMPAS`, `_balanco = 0.6`, `True`.
    - `clicar`: embrulhada → `rasgar()`; durante a cena (`0 < rasgo < 1`) não faz nada; senão `alternar()` como hoje.
    - `rasgar()`: `rasgado = embrulho`, `embrulho = None`, `rasgo` começa, pulinho (`CARTA_PULINHO`), `avisar("rasgou")`.
    - `alternar` e `por` recusam com embrulho. `parada` é `False` durante a cena.
    - `_pousou`: com embrulho, avisa `("pousou", "presente")`; senão como hoje.
    - `estado_desenho` acrescenta `"embrulho"`, `"rasgo"`, `"rasgado"`.
  - `Carta.estado_desenho`: `"papeis"` conta itens com `tipo in NA_CARTA`.
  - `FABRICAS`: `"rabisco": ("Rabisco", ...)` depois de `papel`; `"embrulho": ("Presente", ...)` depois de `caixa`.

- [ ] **Step 1: Testes** (`tests/test_aderecos.py`):

```python
def test_caixa_embrulha_so_fechada():
    c = CaixaPapelao(100, 100, 1)
    assert c.embrulhar(5) and c.embrulho == 1
    assert not c.embrulhar(2)                         # já embrulhada
    c2 = CaixaPapelao(100, 100, 1); c2.alternar()
    assert not c2.embrulhar(0)                        # aberta

def test_embrulhada_nao_abre_nem_aceita():
    c = CaixaPapelao(100, 100, 1); c.embrulhar(0)
    c.alternar()
    assert not c.aberta and not c.por({"tipo": "bola"})

def test_rasgar_e_depois_abrir_dois_cliques():
    c = CaixaPapelao(100, 100, 1); c.embrulhar(2); c.de = "Ana"; c.conteudo = [{"tipo": "bola"}]
    c.clicar(100, 100)
    assert c.embrulho is None and not c.aberta and ("rasgou",) in c.avisos()
    c.clicar(100, 100)                                # ainda na cena: nada
    assert not c.aberta
    for _ in range(60):
        c.passo(1 / 60, (0, 0, 1920, 1040))
    c.clicar(c.x, c.y)
    assert c.aberta and ("espalhar",) in c.avisos()
```

e, em `tests/test_correio.py`, `criar` do rabisco devolve um `Rabisco` com os mesmos `pontos` e `de` vindo de `_de`; e `Rabisco` não é `Papel`.

- [ ] **Step 2:** rodar → FAIL. **Step 3:** implementar. **Step 4:** `python -m pytest tests/test_aderecos.py tests/test_correio.py -q` → PASS (os testes de papel de hoje continuam passando, o que prova a extração do `_Folha`).
- [ ] **Step 5: Commit** `feat: adereços rabisco, papel de presente e caixa embrulhada`.

---

### Task 4: Comportamento e falas

**Files:**
- Modify: `blip_desktop/comportamento.py`, `falas_desktop.md`
- Test: `tests/test_correio.py`, `tests/test_inventario.py`

**Interfaces:**
- Consumes: Task 3 (`embrulhar`, avisos `"rasgou"` e `("pousou", "presente")`), Task 2 (presente no `chegou_carta`).
- Produces:
  - `pegar_do_menu`: objeto com `estampa` → sorteia `self._rng.randrange(N_ESTAMPAS)` (como `cor`).
  - No laço dos soltos, ao lado de `_por_dentro`: `_embrulhar(ident, s, x, y) -> bool` para `PapelPresente` do inventário, solto/jogado, `not pego`, `not em_repouso`, `_t >= sem_carta_ate`, em cima de uma `CaixaPapelao` (`acerta`) que aceita `embrulhar` → o papel volta ao inventário **sem** a fala `inv_guarda` (some na hora), `_falar_solto("presente_embrulhou", 1.0)`.
  - `rabiscar(ident: int, pontos: str) -> None` — só em `Rabisco` sem `de`; grava `rabisco.conferir(pontos)`.
  - `rabisco_visto(ident: int) -> None` — fala `rabisco_visto` (rede, com o nome) se o rabisco tem `de`.
  - `info_solto` acrescenta `"pontos"` (rabisco) e `"embrulho"` (caixa).
  - `embrulho_de(ident: int) -> int | None` — a estampa da caixa embrulhada (o app lê antes de `enviar_carta`).
  - `chegou_carta(de, itens, tipo="carta", presente: int | None = None)` — caixa nasce com `embrulho = presente`.
  - Menu: `o.menu in ("destinos", "escrever", "rabiscar")` vira pedido de balão.
  - Avisos: `("pousou", "presente")` → `_fala_rede("presente_chegou", nome=de)`; `"rasgou"` → `_fala_rede("presente_rasgou", nome=de)` se veio de fora, senão `_falar_solto("presente_rasgou", 0.8)`.
  - `_espalhar`: com `dentro.de` e algum item `"rabisco"`, a fala é `rabisco_chegou` no lugar de `caixa_lida`/`carta_lida`.
  - `GATILHOS_SOLTOS` += `"inv_rabisco", "inv_embrulho", "presente_embrulhou", "presente_rasgou"`.
- Falas: os 7 grupos novos em `falas_desktop.md`, 5–7 falas cada, no formato dos grupos `inv_papel`/`carta_chegou` (as de rede usam o nome do mesmo jeito que `carta_chegou`).

- [ ] **Step 1: Testes** (com os helpers `comp`, `rodar`, `do_menu` de `tests/test_correio.py`):

```python
def test_papel_de_presente_embrulha_caixa_fechada(comp):
    cx = do_menu(comp, "caixa", 800, 900); rodar(comp, 2)
    e = comp.pegar_do_menu("embrulho", 800, 700); comp.soltar_solto(e, 800, 700); rodar(comp, 3)
    caixa = comp._soltos[cx].obj
    assert caixa.embrulho is not None
    assert e not in comp._soltos or comp._soltos[e].sumindo
    assert "embrulho" not in comp.nomes_fora()

def test_papel_de_presente_em_caixa_aberta_so_cai(comp):
    cx = do_menu(comp, "caixa", 800, 900); rodar(comp, 2); comp.clicar_solto(cx, 800, 900); rodar(comp, 1)
    e = comp.pegar_do_menu("embrulho", 800, 700); comp.soltar_solto(e, 800, 700); rodar(comp, 3)
    assert comp._soltos[cx].obj.embrulho is None and not comp._soltos[e].sumindo

def test_rabiscar_so_o_daqui(comp):
    r = do_menu(comp, "rabisco", 600, 900)
    pts = rabisco.riscar(rabisco.VAZIO, (0, 0), (5, 5), 1)
    comp.rabiscar(r, pts); assert comp._soltos[r].obj.pontos == pts
    comp._soltos[r].obj.de = "Ana"; comp.rabiscar(r, rabisco.VAZIO)
    assert comp._soltos[r].obj.pontos == pts

def test_presente_chega_embrulhado(comp):
    assert comp.chegou_carta("Ana", [{"tipo": "bola"}], "caixa", presente=2)
    caixa = next(s.obj for s in comp._soltos.values() if isinstance(s.obj, CaixaPapelao))
    assert caixa.embrulho == 2
```

  e: o teste existente de `test_inventario.py` que confere `GATILHOS_SOLTOS` no `falas_desktop.md` passa a cobrir os novos; acrescentar um que os 3 grupos de rede (`rabisco_chegou`, `rabisco_visto`, `presente_chegou`) existem no banco.
- [ ] **Step 2:** rodar → FAIL. **Step 3:** implementar e escrever as falas. **Step 4:** `python -m pytest -q` → tudo passa (fora o teste instável conhecido).
- [ ] **Step 5: Commit** `feat: Blip embrulha, rasga e comenta rabiscos e presentes`.

---

### Task 5: Desenho do rabisco, do papel de presente e do presente

**Files:**
- Modify: `blip_desktop/desenho_aderecos.py`
- Test: `tests/test_desenho*.py` (se existir um teste que pinta todos os adereços; senão um novo `tests/test_desenho_presente.py` que pinta num `QImage` sem erro)

**Interfaces:**
- Consumes: `estado_desenho` da Task 3.
- Produces: `_rabisco(p, e)`, `_embrulho(p, e)`, e `_caixa` desenhando o embrulho e o rasgo; entradas em `_DESENHOS`, `TAMANHO` (1.0) e `caixa()` (`rabisco`: 6.5, `embrulho`: 6.5); `ESTAMPAS: tuple[tuple[fundo_rgb, detalhe_rgb, laco_rgb], ...]` com 4 itens.

- [ ] **Step 1: Teste** — pinta, num `QImage` 200×200, cada um destes estados sem exceção: rabisco vazio, rabisco cheio de cor 5, rabisco com `icone=True`; embrulho nas 4 estampas; caixa com `embrulho` 0..3; caixa com `rasgo` 0.0/0.5/1.0 e `rasgado` 1; e `estado={"rasgo": 0.5, "rasgado": None}` não quebra.
- [ ] **Step 2:** rodar → FAIL. **Step 3:** implementar:
  - Rabisco: `_folha` sem pauta + quadriculado claro; por cima, cada ponto ≠ 0 vira um quadradinho na cor `PALETA_TINTA[v-1]`, numa área centrada que cabe na folha (`PAPEL_W × PAPEL_H`) com proporção 3:2. Carimbo `de` como o papel.
  - Papel de presente: folha dobrada/rolinho na estampa com um pedaço de fita.
  - Caixa embrulhada: corpo inteiro na estampa (listras/bolinhas/estrelas/xadrez com `QPainterPath`, cortado ao retângulo), fita em cruz e laço no topo; sem abas.
  - Rasgo: com `0 < rasgo < 1`, 6–8 pedaços (polígonos na estampa `rasgado`) saindo do corpo com posição e giro **determinísticos** em função de `rasgo` e do índice (sem `random`), caindo e sumindo com `1 - rasgo`; laço subindo e sumindo.
- [ ] **Step 4:** teste passa; olhar o resultado no app (Task 7).
- [ ] **Step 5: Commit** `feat: desenho do rabisco e do presente`.

---

### Task 6: Balão de rabiscar

**Files:**
- Create: `blip_desktop/area_rabisco.py`
- Modify: `blip_desktop/balao_form.py`, `blip_desktop/app.py`
- Test: `tests/test_area_rabisco.py`

**Interfaces:**
- Consumes: `rabisco.riscar/conferir/VAZIO`, `PALETA_TINTA`, `comp.rabiscar`, `comp.rabisco_visto`, `info_solto()["pontos"]`.
- Produces:
  - `PainelRabisco(QWidget)` em `area_rabisco.py`: a área de desenho (largura do balão, proporção 3:2) + uma linha com as 5 cores, borracha e limpar. `definir(pontos: str, so_ler: bool)`; `pontos: str`; `cor: int` (começa em 1).
    - Arrastar com o botão esquerdo risca com `cor`, ligando o ponto anterior ao atual com `riscar`; botão direito risca com 0. Posição do mouse → célula por `int(x / largura * W)`, sem cortar (o `riscar` corta).
    - `so_ler`: sem interação e sem a linha de botões.
  - `BalaoForm.abrir(..., campo="rabisco", texto=pontos, so_ler=...)` mostra o `PainelRabisco`; `_texto_atual()` devolve `painel.pontos` nesse campo.
  - `app.py`: `tipo == "rabiscar"` → `_abrir_rabisco(ident, info, alvo, area)`:
    - Daqui: título "Rabisco", `acoes=[("Pronto", "ok")]`, aviso "Depois, jogue numa carta ou caixa aberta."; qualquer fechamento chama `comp.rabiscar(ident, pontos)`.
    - De fora: título `f"Rabisco de {de}"`, `so_ler=True`, `acoes=[("Jogar fora", "jogar")]`; ao fechar chama `comp.rabisco_visto(ident)`, e "jogar" chama `comp.jogar_fora`.
  - `_abrir_destinos`: lê `comp.embrulho_de(ident)` **antes** de `enviar_carta` e manda `rede.enviar(par, itens, tipo, presente=...)`. Aviso de caixa vazia não aparece quando ela está embrulhada (pegadinha vale).
  - `ler_rede`: `comp.chegou_carta(ev[1], ev[2], ev[3], presente=ev[4])`.

- [ ] **Step 1: Teste** (`QApplication` do `conftest`, se houver; senão criar no módulo): um `PainelRabisco` 240×160; `QTest.mousePress/mouseMove/mouseRelease` de (5,5) a (230,5) com cor 2 → a linha 0..1 da grade tem 2 em toda a largura; com `so_ler=True` o mesmo arrasto não muda `pontos`; "limpar" volta a `VAZIO`; mover o mouse para fora (x = -50) não levanta erro.
- [ ] **Step 2:** rodar → FAIL. **Step 3:** implementar. **Step 4:** `python -m pytest -q` → passa.
- [ ] **Step 5: Commit** `feat: balão de rabiscar e presente pela rede`.

---

### Task 7: Conferência no app e LEIA-ME

**Files:**
- Modify: `LEIA-ME.md` (seção do correio: rabisco e presente, em 2–4 linhas no estilo do resto)

- [ ] **Step 1:** `python -m pytest -q` → tudo passa.
- [ ] **Step 2:** Abrir o app (`python -m blip_desktop`) e conferir à mão: pegar o rabisco, desenhar e fechar → miniatura na folha; jogar o rabisco numa carta aberta → entra; caixa fechada + papel de presente → embrulha com laço, papel volta ao inventário; clicar no presente → rasga com pedaços; clicar de novo → abre. Se houver um segundo PC/Blip na rede, mandar um presente com um rabisco dentro e ver chegar embrulhado.
- [ ] **Step 3:** Atualizar o `LEIA-ME.md`.
- [ ] **Step 4: Commit** `docs: rabisco e presente no LEIA-ME`.
