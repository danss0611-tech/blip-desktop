# Chapéus, segredos e memória — Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** O Blip ganha chapéus como prêmio de segredos (datas especiais, coisas feitas, acaso), lembra contadores entre os dias e comenta o chapéu dos outros Blips da rede.

**Architecture:** Cinco módulos novos em Python puro (`chapeus`, `datas`, `memoria`, `segredos`, `colecao`) e um de física sem Qt (`chapeu_cabeca`), todos testáveis com relógio injetado. Desenho em `desenho_chapeus.py`, chamado pelo `corpo.desenhar_blip` (na cabeça e na mão) e pelo `desenho_aderecos` (no chão). `Comportamento` liga tudo; `app.py` carrega e salva; `rede.py` leva o chapéu no anúncio.

**Tech Stack:** Python 3, PySide6 (QPainter), pytest.

**Spec:** `docs/superpowers/specs/2026-12-04-chapeus-e-segredos-design.md`

## Global Constraints

- Nomes, comentários e falas em português, no estilo do código atual (docstrings curtas, sem acento em nome de identificador).
- `memoria`, `segredos`, `datas`, `colecao`, `chapeus`, `chapeu_cabeca`: **sem Qt e sem Win32**; data e hora sempre injetadas (nunca `datetime.now()` dentro deles).
- Config: cada campo conferido sozinho; o que faltar ou vier estranho volta ao padrão; config antiga continua valendo.
- Id de chapéu válido: `^[a-z0-9_]{1,24}$`. Na rede, fora disso é ignorado.
- Primeiro lote, ids exatos: `gorro_natal`, `cone_ano_novo`, `bone_cutuque`, `touca`, `coroa`.
- Natal = 24, 25 e 26/12. Ano Novo = 31/12 e 1/1. Touca = 30 min (1800 s) de sono seguido em 5 dias diferentes. Coroa = 1 em 1000, um sorteio por dia.
- Chapéus trancados **nunca** aparecem no inventário nem são mencionados.
- Cena de chapéu novo respeita tela cheia (espera) e silenciado (sem balão).
- Toda fala nova precisa de grupo em `falas_desktop.md` (o `test_todo_gatilho_do_codigo_tem_fala` cobra).
- Testes: `python -m pytest -q`. Commit por tarefa, mensagem `feat: ...`/`test: ...` em português, terminando com a linha `Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>`.

## Review Focus

1. **App aberto atravessando a meia-noite** (24→25/12, 31/12→1/1, dia do sono longo): o dia novo deve contar em `dias`, liberar o sorteio da coroa e trocar o chapéu do dia sem reiniciar. Teste na Tarefa 10.
2. **Config com chapéu desconhecido** (versão mais nova gravou `chapeu_dono="cartola"`, e o dono voltou a uma versão antiga): não pode desenhar lixo nem quebrar o inventário; o id fica guardado, mas o Blip fica sem chapéu na cabeça. Teste na Tarefa 5 e na Tarefa 6.
3. **Ganhar um segredo dormindo, arrastado ou em tela cheia**: o prêmio fica pendente e a cena roda quando ele fica livre, uma vez só, mesmo depois de reabrir. Teste na Tarefa 10.
4. **Chapéu no chão quando o Blip some** (tela cheia, atualização, fechar o app): o chapéu que caiu da cabeça não se perde. Ao fechar, ele conta como estando na cabeça (`chapeu_cabeca` não muda quando cai). Teste na Tarefa 9.
5. **Vizinho mandando chapéu malformado ou mudando de chapéu toda hora**: nada de fala em rajada (mesma folga dos comentários de estado) e no máximo uma pista por chapéu por dia. Teste na Tarefa 11.

---

### Task 1: Catálogo de chapéus e datas especiais

**Files:**
- Create: `blip_desktop/chapeus.py`, `blip_desktop/datas.py`
- Test: `tests/test_chapeus.py`, `tests/test_datas.py`

**Interfaces:**
- Produces:
  - `chapeus.Chapeu(id: str, rotulo: str)` (frozen dataclass)
  - `chapeus.CHAPEUS: tuple[Chapeu, ...]` na ordem do inventário: `gorro_natal "Gorro"`, `cone_ano_novo "Cone"`, `bone_cutuque "Boné"`, `touca "Touca"`, `coroa "Coroa"`
  - `chapeus.POR_ID: dict[str, Chapeu]`
  - `chapeus.conferir_id(v) -> str` (o id se válido pelo padrão, senão `""`; não exige ser conhecido)
  - `chapeus.conhecido(id: str) -> bool`
  - `chapeus.PREFIXO = "chapeu:"`, `chapeus.menu_de(id) -> str`, `chapeus.id_do_menu(nome: str) -> str | None`
  - `datas.DataEspecial(id: str, chapeu: str, ativa: Callable[[date], bool])`
  - `datas.DATAS: tuple[DataEspecial, ...]` = `natal` → `gorro_natal`, `ano_novo` → `cone_ano_novo`
  - `datas.datas_de(d: date) -> list[DataEspecial]`
  - `datas.chapeu_do_dia(d: date) -> str | None` (o chapéu da primeira data ativa)

- [ ] **Step 1: Write the failing tests**

```python
# tests/test_datas.py
from datetime import date
from blip_desktop.datas import chapeu_do_dia, datas_de

def test_natal_tres_dias():
    for dia in (24, 25, 26):
        assert chapeu_do_dia(date(2026, 12, dia)) == "gorro_natal"
    assert chapeu_do_dia(date(2026, 12, 23)) is None
    assert chapeu_do_dia(date(2026, 12, 27)) is None

def test_ano_novo_cruza_o_ano():
    assert chapeu_do_dia(date(2026, 12, 31)) == "cone_ano_novo"
    assert chapeu_do_dia(date(2027, 1, 1)) == "cone_ano_novo"
    assert chapeu_do_dia(date(2027, 1, 2)) is None

def test_dia_comum_sem_data():
    assert datas_de(date(2026, 7, 14)) == []

# tests/test_chapeus.py
from blip_desktop.chapeus import CHAPEUS, conferir_id, conhecido, id_do_menu, menu_de

def test_primeiro_lote():
    assert [c.id for c in CHAPEUS] == ["gorro_natal", "cone_ano_novo", "bone_cutuque", "touca", "coroa"]

def test_conferir_id():
    assert conferir_id("cartola") == "cartola"          # desconhecido mas bem formado
    for lixo in ("", "Gorro", "a" * 25, "x-y", None, 3, "chapéu"):
        assert conferir_id(lixo) == ""
    assert conhecido("touca") and not conhecido("cartola")

def test_nome_no_menu():
    assert menu_de("touca") == "chapeu:touca"
    assert id_do_menu("chapeu:touca") == "touca"
    assert id_do_menu("bola") is None
```

- [ ] **Step 2: Run and see them fail** — `python -m pytest tests/test_datas.py tests/test_chapeus.py -q` → FAIL (`ModuleNotFoundError`).
- [ ] **Step 3: Implement both modules** with the interfaces above. `ativa` é uma função por data (sem Páscoa nesta versão; o formato aceita data móvel depois).
- [ ] **Step 4: Run and see them pass** — mesmo comando → PASS.
- [ ] **Step 5: Commit** — `git add blip_desktop/chapeus.py blip_desktop/datas.py tests/test_chapeus.py tests/test_datas.py` e `git commit -m "feat: catalogo de chapeus e datas especiais"`.

---

### Task 2: Memória

**Files:**
- Create: `blip_desktop/memoria.py`
- Test: `tests/test_memoria.py`

**Interfaces:**
- Produces:
  - `CONTADORES = ("arremessos", "cutucadas", "carinhos", "manobras", "dias", "cartas", "sono_seguido_s", "dias_sono_longo")`
  - `DIAS_MARCADOS = ("ultimo_dia", "ultimo_dia_sono_longo", "dia_sorteio_coroa", "dia_cena_data")` (ordinais de data)
  - `MARCOS: dict[str, tuple[int, ...]] = {"arremessos": (10, 50, 100, 500), "dias": (7, 30, 100, 365), "cutucadas": (50, 200, 1000), "carinhos": (10, 50, 200)}`
  - `SONO_LONGO_S = 1800`
  - `class Memoria`:
    - `__init__(self, dados: dict | None = None)` — aceita só chaves de `CONTADORES`, `DIAS_MARCADOS` e `"marco:<contador>"` para contador em `MARCOS`; valor `int` não-`bool` `>= 0`; o resto é descartado.
    - `valor(nome: str) -> int`
    - `contar(nome: str, n: int = 1) -> None`
    - `abrir_dia(dia: int) -> None` — se `dia != ultimo_dia`: `dias += 1`, `ultimo_dia = dia`. Idempotente no mesmo dia.
    - `dormiu(segundos: float, dia: int) -> None` — `sono_seguido_s = max(...)`; se `segundos >= SONO_LONGO_S` e `dia != ultimo_dia_sono_longo`: `dias_sono_longo += 1` e marca o dia.
    - `primeira_vez_hoje(chave: str, dia: int) -> bool` — para uma chave de `DIAS_MARCADOS`: `True` e marca, se ainda não estava marcada com `dia`.
    - `marco_pendente() -> tuple[str, int] | None` — o primeiro contador (na ordem de `MARCOS`) cujo valor alcançou um marco maior que `marco:<contador>`; devolve `(contador, marco)`.
    - `marco_comentado(nome: str, marco: int) -> None`
    - `para_salvar() -> dict[str, int]`
    - `mudou: bool` — fica `True` em toda mudança; quem salva põe `False`.

- [ ] **Step 1: Write the failing tests**

```python
from blip_desktop.memoria import Memoria, SONO_LONGO_S

def test_lixo_descartado():
    m = Memoria({"arremessos": 3, "x": 1, "cutucadas": True, "carinhos": -2, "dias": "4", "marco:dias": 7})
    assert m.para_salvar() == {"arremessos": 3, "marco:dias": 7}

def test_dias_conta_uma_vez_por_dia():
    m = Memoria()
    m.abrir_dia(740000); m.abrir_dia(740000); m.abrir_dia(740001)
    assert m.valor("dias") == 2

def test_sono_longo_em_dias_diferentes():
    m = Memoria()
    m.dormiu(SONO_LONGO_S, 1); m.dormiu(SONO_LONGO_S + 60, 1)    # mesmo dia conta um
    m.dormiu(SONO_LONGO_S - 1, 2)                               # curto não conta
    m.dormiu(2400, 3)
    assert m.valor("dias_sono_longo") == 2
    assert m.valor("sono_seguido_s") == 2400

def test_primeira_vez_hoje():
    m = Memoria()
    assert m.primeira_vez_hoje("dia_sorteio_coroa", 5)
    assert not m.primeira_vez_hoje("dia_sorteio_coroa", 5)
    assert m.primeira_vez_hoje("dia_sorteio_coroa", 6)

def test_marcos():
    m = Memoria()
    m.contar("arremessos", 9)
    assert m.marco_pendente() is None
    m.contar("arremessos", 42)
    assert m.marco_pendente() == ("arremessos", 50)       # pula o 10: comenta só o maior alcançado
    m.marco_comentado("arremessos", 50)
    assert m.marco_pendente() is None
    assert Memoria(m.para_salvar()).marco_pendente() is None   # lembrado depois de reabrir

def test_mudou():
    m = Memoria()
    assert not m.mudou
    m.contar("carinhos")
    assert m.mudou
```

- [ ] **Step 2: Run and see them fail** — `python -m pytest tests/test_memoria.py -q` → FAIL.
- [ ] **Step 3: Implement `memoria.py`.**
- [ ] **Step 4: Run and see them pass** → PASS.
- [ ] **Step 5: Commit** — `feat: memoria de contadores do Blip`.

---

### Task 3: Segredos

**Files:**
- Create: `blip_desktop/segredos.py`
- Test: `tests/test_segredos.py`

**Interfaces:**
- Consumes: `Memoria` (Task 2), `datas.datas_de`/`DATAS` (Task 1)
- Produces:
  - `Segredo(id: str, premio: tuple[str, str], condicao: Callable[[Memoria, datetime, str | None, Callable[[], float]], bool])`. `premio` = `("chapeu", id_do_chapeu)`.
  - `COROA_CHANCE = 1 / 1000`, `DIAS_TOUCA = 5`
  - `SEGREDOS`: `data_natal`, `data_ano_novo` (um por `DataEspecial`, prêmio = `data.chapeu`, condição = data ativa em `agora.date()`), `bone_cutuque` (`evento == "cutucada_7"`), `touca` (`valor("dias_sono_longo") >= 5`), `coroa` (`mem.primeira_vez_hoje("dia_sorteio_coroa", agora.toordinal()) and sortear() < COROA_CHANCE`).
  - `checar(mem: Memoria, agora: datetime, evento: str | None, ganhos: set[str], sortear: Callable[[], float]) -> list[Segredo]` — pula segredo cujo chapéu já está em `ganhos`; devolve os que valeram agora.

- [ ] **Step 1: Write the failing tests**

```python
from datetime import datetime
from blip_desktop.memoria import Memoria
from blip_desktop.segredos import checar

NUNCA = lambda: 0.999
SEMPRE = lambda: 0.0

def chapeus(lista):
    return [s.premio[1] for s in lista]

def test_natal_da_gorro():
    assert chapeus(checar(Memoria(), datetime(2026, 12, 25, 9), None, set(), NUNCA)) == ["gorro_natal"]
    assert checar(Memoria(), datetime(2026, 12, 25, 9), None, {"gorro_natal"}, NUNCA) == []

def test_cutucada_7():
    assert chapeus(checar(Memoria(), datetime(2026, 7, 1), "cutucada_7", set(), NUNCA)) == ["bone_cutuque"]
    assert checar(Memoria(), datetime(2026, 7, 1), None, set(), NUNCA) == []

def test_touca_em_5_dias():
    m = Memoria()
    for dia in range(1, 5):
        m.dormiu(1800, dia)
    assert checar(m, datetime(2026, 7, 1), None, set(), NUNCA) == []
    m.dormiu(1800, 5)
    assert chapeus(checar(m, datetime(2026, 7, 1), None, set(), NUNCA)) == ["touca"]

def test_coroa_um_sorteio_por_dia():
    m = Memoria()
    assert checar(m, datetime(2026, 7, 1, 9), None, set(), NUNCA) == []
    assert checar(m, datetime(2026, 7, 1, 10), None, set(), SEMPRE) == []    # já sorteou hoje
    assert chapeus(checar(m, datetime(2026, 7, 2, 9), None, set(), SEMPRE)) == ["coroa"]
```

- [ ] **Step 2: Run and see them fail.**
- [ ] **Step 3: Implement `segredos.py`.** Nota: o segredo da coroa só chama `sortear` se `primeira_vez_hoje` deu `True`, e só é avaliado se a coroa não está em `ganhos` (depois de ganha, não sorteia mais).
- [ ] **Step 4: Run and see them pass.**
- [ ] **Step 5: Commit** — `feat: tabela de segredos`.

---

### Task 4: Coleção (quem usa qual chapéu)

**Files:**
- Create: `blip_desktop/colecao.py`
- Test: `tests/test_colecao.py`

**Interfaces:**
- Consumes: `chapeus.conhecido` (Task 1)
- Produces `class Colecao`:
  - `__init__(self, chapeus: list[str], dono: str = "", cabeca: str = "", cabeca_dia: int = 0, pendentes: list[str] | None = None)`
  - atributos públicos: `chapeus: list[str]`, `dono`, `cabeca`, `cabeca_dia`, `pendentes: list[str]`, `mudou: bool`
  - `ganhos -> set[str]` (property)
  - `ganhar(id) -> bool` — novo: entra em `chapeus` e em `pendentes`; repetido: `False`, nada muda.
  - `proximo_pendente() -> str | None`
  - `cena_feita(id, dia)` — tira de `pendentes`; `cabeca = id`; `cabeca_dia = dia` (não muda `dono`).
  - `chapeu_do_dia(dia: int, data_chapeu: str | None) -> str` — mesmo dia (`cabeca_dia == dia`): `cabeca`; senão `data_chapeu` se ganho; senão `dono`. Resultado desconhecido (`not conhecido`) vira `""`.
  - `troca_do_dia(dia, data_chapeu) -> str | None` — o chapéu a vestir **com cena** porque o dia virou ou é data: devolve `chapeu_do_dia(...)` se for diferente de `cabeca` e `cabeca_dia != dia`; senão `None`.
  - `vestir(id, dia)` — `cabeca = id`, `cabeca_dia = dia` (troca do dia, troca sozinho).
  - `dar(id, dia) -> str` — `dono = id`; veste; devolve o chapéu que estava na cabeça (`""` se nenhum).
  - `tirar()` — `dono = ""`, `cabeca = ""`.

- [ ] **Step 1: Write the failing tests**

```python
from blip_desktop.colecao import Colecao

def test_ganhar_vira_pendente_uma_vez():
    c = Colecao([])
    assert c.ganhar("touca") and not c.ganhar("touca")
    assert c.proximo_pendente() == "touca"
    c.cena_feita("touca", 10)
    assert c.proximo_pendente() is None and c.cabeca == "touca" and c.dono == ""

def test_mesmo_dia_mantem_o_da_cabeca():
    c = Colecao(["touca", "coroa"], dono="touca", cabeca="coroa", cabeca_dia=10)
    assert c.chapeu_do_dia(10, None) == "coroa"
    assert c.chapeu_do_dia(11, None) == "touca"

def test_data_ganha_veste_a_data():
    c = Colecao(["touca", "gorro_natal"], dono="touca", cabeca="touca", cabeca_dia=9)
    assert c.troca_do_dia(10, "gorro_natal") == "gorro_natal"
    c.vestir("gorro_natal", 10)
    assert c.troca_do_dia(10, "gorro_natal") is None
    assert c.chapeu_do_dia(11, None) == "touca"

def test_data_nao_ganha_nao_veste():
    c = Colecao(["touca"], dono="touca")
    assert c.chapeu_do_dia(10, "gorro_natal") == "touca"

def test_dar_e_tirar():
    c = Colecao(["touca", "coroa"], dono="touca", cabeca="touca", cabeca_dia=1)
    assert c.dar("coroa", 2) == "touca"
    assert (c.dono, c.cabeca) == ("coroa", "coroa")
    c.tirar()
    assert (c.dono, c.cabeca) == ("", "")
    assert c.chapeu_do_dia(3, None) == ""

def test_desconhecido_nao_vai_para_a_cabeca():
    c = Colecao(["cartola"], dono="cartola")
    assert c.chapeu_do_dia(5, None) == ""
    assert "cartola" in c.chapeus
```

- [ ] **Step 2: Run and see them fail.**
- [ ] **Step 3: Implement `colecao.py`** (toda mudança põe `mudou = True`).
- [ ] **Step 4: Run and see them pass.**
- [ ] **Step 5: Commit** — `feat: colecao de chapeus e regra do dia`.

---

### Task 5: Campos novos na config

**Files:**
- Modify: `blip_desktop/config.py` (`Config`, `carregar_config`)
- Test: `tests/test_config.py`

**Interfaces:**
- Consumes: `chapeus.conferir_id` (Task 1), `Memoria` (Task 2, para conferir `memoria`)
- Produces campos em `Config` (com padrão, no fim da dataclass): `memoria: dict = {}`, `chapeus: list = []`, `chapeu_dono: str = ""`, `chapeu_cabeca: str = ""`, `chapeu_cabeca_dia: int = 0`, `pendentes: list = []`.

- [ ] **Step 1: Write the failing tests** (no fim de `tests/test_config.py`)

```python
def test_chapeus_roundtrip(tmp_path):
    caminho = str(tmp_path / "c.json")
    cfg = Config(memoria={"dias": 3}, chapeus=["touca", "cartola"], chapeu_dono="touca",
                 chapeu_cabeca="touca", chapeu_cabeca_dia=740000, pendentes=["coroa"])
    salvar_config(caminho, cfg)
    assert carregar_config(caminho) == cfg

def test_chapeus_lixo(tmp_path):
    p = tmp_path / "c.json"
    p.write_text('{"memoria": {"dias": "x", "arremessos": 2, "q": 1}, "chapeus": ["touca", 3, "Mau", "touca"],'
                 ' "chapeu_dono": "a-b", "chapeu_cabeca": 7, "chapeu_cabeca_dia": true, "pendentes": "coroa"}',
                 encoding="utf-8")
    c = carregar_config(str(p))
    assert c.memoria == {"arremessos": 2}
    assert c.chapeus == ["touca"]                 # sem lixo e sem repetido
    assert (c.chapeu_dono, c.chapeu_cabeca, c.chapeu_cabeca_dia, c.pendentes) == ("", "", 0, [])
```

- [ ] **Step 2: Run and see them fail.**
- [ ] **Step 3: Implement**: `memoria` passa por `Memoria(d).para_salvar()`; `chapeus` e `pendentes` por `conferir_id`, sem vazios e sem repetidos, na ordem; `chapeu_dono`/`chapeu_cabeca` por `conferir_id`; `chapeu_cabeca_dia` int não-bool `>= 0`.
- [ ] **Step 4: Run the whole config file** — `python -m pytest tests/test_config.py -q` → PASS (os testes antigos continuam valendo).
- [ ] **Step 5: Commit** — `feat: config guarda chapeus e memoria`.

---

### Task 6: Desenho dos chapéus (cabeça, mão, chão, ícone)

**Files:**
- Create: `blip_desktop/desenho_chapeus.py`
- Modify: `blip_desktop/animacao.py` (`Quadro`), `blip_desktop/corpo.py` (`desenhar_blip`, antenas)
- Test: `tests/test_desenho_chapeus.py`, `tests/test_corpo.py`

**Interfaces:**
- Consumes: `chapeus.CHAPEUS` (Task 1)
- Produces:
  - `desenho_chapeus.desenhar_chapeu(p: QPainter, id: str) -> bool` — desenha em `u` com a origem no **topo central da cabeça** (a aba em y=0, o chapéu para cima, y negativo). `False` (e nada desenhado) para id desconhecido.
  - `desenho_chapeus.CAIXA: dict[str, tuple[float, float, float, float]]` — retângulo `(x, y, w, h)` em `u`, relativo à mesma origem, de cada chapéu (para o clique e para o adereço no chão).
  - Campos novos no fim de `Quadro`, com padrão: `chapeu: str = ""`, `chapeu_lugar: str = "cabeca"` (`"cabeca" | "mao"`), `chapeu_dy: float = 0.0`, `chapeu_ang: float = 0.0` (radianos), `antenas: float = 1.0` (0 = escondidas sob o chapéu, 1 = de pé; valores acima de 1 são o "boing").
- `corpo.desenhar_blip`:
  - antenas: comprimento multiplicado por `q.antenas` (0 não desenha); com hélice, como hoje.
  - chapéu na cabeça: depois do visor e dos olhos, antes de `na_mao`; translate para `(CENTRO_X + R.virar, topo da cabeça de _geo_cabeca + q.chapeu_dy)`, rotate `q.chapeu_ang`, `scale(R.sx, R.sy)`; `desenhar_chapeu`.
  - chapéu na mão: com `chapeu_lugar == "mao"`, desenha centrado na mão direita (`q.maos[1]`), escala 0,8, por baixo da mão que age.

- [ ] **Step 1: Write the failing tests**

```python
# tests/test_desenho_chapeus.py
from PySide6.QtGui import QGuiApplication, QImage, QPainter
from blip_desktop.chapeus import CHAPEUS
from blip_desktop.desenho_chapeus import CAIXA, desenhar_chapeu

_app = QGuiApplication.instance() or QGuiApplication([])

def _pinta(id):
    img = QImage(80, 80, QImage.Format.Format_ARGB32); img.fill(0)
    p = QPainter(img); p.translate(40, 60); p.scale(3, 3)
    ok = desenhar_chapeu(p, id); p.end()
    return ok, sum(img.pixelColor(x, y).alpha() > 0 for x in range(80) for y in range(80))

def test_todo_chapeu_desenha_e_tem_caixa():
    for c in CHAPEUS:
        ok, n = _pinta(c.id)
        assert ok and n > 40, c.id
        assert CAIXA[c.id][3] > 0

def test_desconhecido_nao_desenha():
    assert _pinta("cartola") == (False, 0)

# tests/test_corpo.py (adicionar)
def test_chapeu_aparece_acima_da_cabeca():
    sem, com = render(quadro()), render(quadro(chapeu="cone_ano_novo", antenas=0.0))
    topo = lambda img: min((y for y in range(LADO) for x in range(LADO) if img.pixelColor(x, y).alpha() > 200), default=LADO)
    assert topo(com) <= topo(sem)
    assert render(quadro(chapeu="cartola")).size() == sem.size()      # desconhecido não quebra

def test_chapeu_na_mao():
    img = render(quadro(chapeu="touca", chapeu_lugar="mao", antenas=1.0))
    assert img is not None
```

- [ ] **Step 2: Run and see them fail.**
- [ ] **Step 3: Implement** `desenho_chapeus.py` (traço do `desenho_aderecos.py`: formas cheias, contorno fino, cores da paleta do corpo; o boné tem um "X" ou uma mão espalmada; a coroa é dourada com um brilho), os campos do `Quadro` e o `corpo.py`. Cada chapéu tem que ler bem a 48 px.
- [ ] **Step 4: Run** `python -m pytest tests/test_desenho_chapeus.py tests/test_corpo.py -q` → PASS.
- [ ] **Step 5: Commit** — `feat: desenho dos chapeus na cabeca e na mao`.

---

### Task 7: Física do chapéu na cabeça

**Files:**
- Create: `blip_desktop/chapeu_cabeca.py`
- Test: `tests/test_chapeu_cabeca.py`

**Interfaces:**
- Consumes: `mola.Mola`, `mola_passo`
- Produces `class ChapeuCabeca`:
  - `modelo: str` (`""` = sem chapéu), `lugar: str` (`"cabeca" | "mao" | "fora"`)
  - `vestir(modelo: str) -> None` — `lugar = "cabeca"`, um pop pequeno (dy começa negativo)
  - `tirar() -> str` — devolve o modelo, `lugar = "fora"`, antenas saltam
  - `para_mao()`, `para_cabeca()`
  - `passo(dt: float, ay_u: float, ax_u: float, dormindo: bool) -> None` — molas: `dy` puxado pela aceleração vertical (atraso e quique), `ang` pela horizontal, e o deslize para a frente dormindo; `antenas` vai para 0 com chapéu na cabeça e para 1 (passando um pouco) sem.
  - `campos() -> dict` — `{"chapeu", "chapeu_lugar", "chapeu_dy", "chapeu_ang", "antenas"}` prontos para `dataclasses.replace(quadro, **campos)`; `chapeu = ""` quando `lugar == "fora"`.
- Valores iniciais (ajustáveis no olho): mola de `dy` 4 Hz amort 0,35, limite ±1,2 u; `ang` 3 Hz amort 0,4, limite ±0,35 rad; antenas 6 Hz amort 0,3.

- [ ] **Step 1: Write the failing tests**

```python
from blip_desktop.chapeu_cabeca import ChapeuCabeca

def rodar(c, s, ay=0.0, ax=0.0, dormindo=False):
    for _ in range(round(s * 60)):
        c.passo(1 / 60, ay, ax, dormindo)

def test_sem_chapeu_antenas_de_pe():
    c = ChapeuCabeca(); rodar(c, 1)
    assert c.campos()["chapeu"] == "" and abs(c.campos()["antenas"] - 1) < 0.05

def test_vestir_esconde_antenas_e_assenta():
    c = ChapeuCabeca(); c.vestir("touca"); rodar(c, 2)
    f = c.campos()
    assert f["chapeu"] == "touca" and f["antenas"] < 0.05 and abs(f["chapeu_dy"]) < 0.05

def test_pulo_atrasa_e_volta():
    c = ChapeuCabeca(); c.vestir("touca"); rodar(c, 2)
    rodar(c, 0.1, ay=-400.0)
    assert c.campos()["chapeu_dy"] != 0
    assert abs(c.campos()["chapeu_dy"]) <= 1.2
    rodar(c, 2)
    assert abs(c.campos()["chapeu_dy"]) < 0.05

def test_tirar_devolve_modelo_e_antenas_saltam():
    c = ChapeuCabeca(); c.vestir("coroa"); rodar(c, 2)
    assert c.tirar() == "coroa"
    rodar(c, 0.15)
    assert c.campos()["chapeu"] == "" and c.campos()["antenas"] > 0.5

def test_na_mao():
    c = ChapeuCabeca(); c.vestir("touca"); c.para_mao()
    assert c.campos()["chapeu_lugar"] == "mao"
```

- [ ] **Step 2: Run and see them fail.**
- [ ] **Step 3: Implement `chapeu_cabeca.py`.**
- [ ] **Step 4: Run and see them pass.**
- [ ] **Step 5: Commit** — `feat: fisica do chapeu na cabeca`.

---

### Task 8: Chapéu como adereço e inventário dinâmico

**Files:**
- Modify: `blip_desktop/aderecos.py` (classe `Chapeu`), `blip_desktop/desenho_aderecos.py` (`_DESENHOS["chapeu"]`), `blip_desktop/inventario.py` (lista vinda do comportamento), `blip_desktop/comportamento.py` (`NOMES_MENU`, `itens_menu`, `pegar_do_menu`, `nomes_fora`)
- Test: `tests/test_aderecos.py`, `tests/test_inventario.py`, `tests/test_comportamento.py`

**Interfaces:**
- Consumes: `chapeus.menu_de`/`id_do_menu`/`POR_ID` (Task 1), `desenhar_chapeu`/`CAIXA` (Task 6), `Colecao` (Task 4)
- Produces:
  - `aderecos.Chapeu(_Assenta)`: `nome = "chapeu"`, `__init__(self, x, y, u, k, modelo: str)`, `modelo: str`, `menu = ""`, `surpreende = False`, `arrastavel = True`; `meia_w/meia_h` vindos de `CAIXA[modelo]`; física de `_Assenta` com quique pequeno; `estado_desenho() -> {"modelo": modelo, "inclina": angulo}`. **Não** entra em `FABRICAS` (o inventário dos chapéus vem da coleção).
  - `desenho_aderecos._DESENHOS["chapeu"]` usa `desenhar_chapeu(p, estado["modelo"])`.
  - `Comportamento.colecao: Colecao` (criada vazia no `__init__`; o app troca na Task 12)
  - `Comportamento.itens_menu() -> list[tuple[str, str]]` — `(nome, rótulo)` de `FABRICAS`, depois `(menu_de(id), rotulo)` de cada chapéu ganho **e conhecido**, na ordem de `CHAPEUS`.
  - `pegar_do_menu("chapeu:<id>", gx, gy)` cria `Chapeu(..., modelo=id)` (só se ganho).
  - `nomes_fora()` inclui `menu_de(id)` dos chapéus soltos na tela e do que está na cabeça ou na mão.
  - `JanelaInventario` passa a ler a lista de `comp.itens_menu()` a cada `abrir` (o `Carrossel` é recriado se o tamanho mudou); `ITENS` sai do módulo.
  - Desenho do ícone do chapéu no inventário: `_celula_desenho` usa `desenhar_chapeu` para nomes com o prefixo.

- [ ] **Step 1: Write the failing tests**

```python
# tests/test_aderecos.py
def test_chapeu_cai_e_assenta():
    from blip_desktop.aderecos import Chapeu
    c = Chapeu(500, 100, 2.5, 1.0, "touca")
    for _ in range(600):
        c.passo(1 / 60, (0, 0, 1920, 1040))
    assert c.no_chao and c.parada and c.estado_desenho()["modelo"] == "touca"

# tests/test_comportamento.py
def test_inventario_mostra_so_chapeus_ganhos():
    c = novo()
    nomes = [n for n, _ in c.itens_menu()]
    assert not any(n.startswith("chapeu:") for n in nomes)
    c.colecao.ganhar("touca"); c.colecao.ganhar("cartola")
    nomes = [n for n, _ in c.itens_menu()]
    assert nomes[-1] == "chapeu:touca" and "chapeu:cartola" not in nomes

def test_pegar_chapeu_do_menu():
    c = novo()
    assert c.pegar_do_menu("chapeu:coroa", 300, 300) is None          # não ganho
    c.colecao.ganhar("coroa")
    ident = c.pegar_do_menu("chapeu:coroa", 300, 300)
    assert ident is not None and "chapeu:coroa" in c.nomes_fora()
```

Também ajustar `tests/test_inventario.py` onde ele usa `ITENS` para usar a lista do comportamento.

- [ ] **Step 2: Run and see them fail.**
- [ ] **Step 3: Implement.**
- [ ] **Step 4: Run** `python -m pytest -q` (inteiro: o inventário é usado em vários testes) → PASS.
- [ ] **Step 5: Commit** — `feat: chapeu como objeto e no inventario`.

---

### Task 9: O chapéu na vida do Blip (cair, buscar, voar, dar, tirar)

**Files:**
- Modify: `blip_desktop/comportamento.py`, `blip_desktop/cenas.py` (cena `BUSCAR_CHAPEU`), `blip_desktop/diretor.py` (`Evento.BUSCAR_CHAPEU`, fora do sorteio)
- Test: `tests/test_comportamento.py`, `tests/test_cenas.py`

**Interfaces:**
- Consumes: `ChapeuCabeca` (Task 7), `Chapeu` adereço e `itens_menu` (Task 8), `Colecao` (Task 4)
- Produces em `Comportamento`:
  - `self.chapeu: ChapeuCabeca`; em `tick`, depois de `animador.passo`: `chapeu.passo(dt, ay/u, ax/u, dormindo)` e `quadro = dataclasses.replace(quadro, **chapeu.campos())`.
  - `vestir_chapeu(id: str, pop: bool = True) -> None` — põe na cabeça (usado pelas Tarefas 10 e 12).
  - **Cair**: em `soltar_botao`, arremesso com `mundo.vel[1] < -CHAPEU_CAI_VY * k` (constante nova, ponto de partida `600.0`) e chapéu na cabeça → `chapeu.tirar()`, cria `Chapeu` solto (não `do_menu`, marcado `do_chapeu=True` no `_Solto`) no topo da cabeça com a velocidade do Blip, mais um empurrão para cima; fala `chapeu_caiu` (chance 0,5). `colecao.cabeca` **não muda** (ele vai buscar).
  - **Buscar**: `_buscar_chapeu_passo()`, chamado no `tick` antes de `_recolher_passo`: livre, no chão, sem chapéu na cabeça, um `_Solto` com `do_chapeu` parado no chão há `CHAPEU_BUSCAR_S = 2.5` → `Evento.BUSCAR_CHAPEU`. A cena reaproveita o "andar até o objeto" da `GUARDAR` (extrair `_ir_ate(ator, ident)` de `_guardar` para as duas usarem) e termina com `ator.vestir_do_chao(ident) -> bool` (some com o solto e veste); fala `chapeu_de_volta` (chance 0,5).
  - **Voo**: com `mundo.estado == "helice"` e chapéu na cabeça → `chapeu.para_mao()`; de volta a `"chao"`/`"janela"` sem hélice → `para_cabeca()`. Vale para passeio, voo curto, freio e atualização, sem mexer nas cenas.
  - **Dar**: em `soltar_solto`, `Chapeu` do menu solto devagar perto do Blip (`_perto_do_blip` e velocidade `< ENTREGA_MAX * k`) com `_pode_receber()` → `antigo = colecao.dar(id, self.dia)`; o solto some; veste com pop; o antigo só volta a aparecer no inventário (nada a fazer: `nomes_fora` deixa de listá-lo).
  - **Tirar**: `acerta(gx, gy)` também vale dentro de `CAIXA[modelo]` do chapéu na cabeça (convertido para tela). Em `apertar`, se o ponto está no chapéu e não na cabeça → `_puxar_chapeu(gx, gy)`: `chapeu.tirar()`, cria o `Chapeu` solto **`do_menu=True`** já em arrasto (`_Arrasto(..., True)`), como `pegar_do_menu`. Soltar em cima do inventário (`zona_guardar`) → `guardar_solto` → `colecao.tirar()` (dono sem chapéu). Soltar no chão → ele busca como na queda.
  - Um chapéu `do_menu` esquecido 40 s no chão: se o Blip está sem chapéu, `_recolher_passo` escolhe `BUSCAR_CHAPEU` (veste); se está com outro, `GUARDAR` como hoje.

- [ ] **Step 1: Write the failing tests** (em `tests/test_comportamento.py`; usar os helpers `novo`, `rodar`, `centro` que já existem; para arremessar, `apertar` + `mover` em passos + `soltar_botao` como os testes de "jogado" atuais)

```python
def com_chapeu(id="touca"):
    c = novo()
    c.colecao.ganhar(id); c.colecao.cena_feita(id, 0)
    c.vestir_chapeu(id, pop=False)
    rodar(c, 1)
    return c

def chapeus_soltos(c):
    return [s for s in c.tick(DT, LONGE).soltos if s.nome == "chapeu"]

def test_jogado_para_cima_cai_o_chapeu_e_ele_busca(): 
    c = com_chapeu()
    jogar_para_cima(c)                       # helper: arrasto rápido para cima e solta
    assert c.chapeu.lugar == "fora" and len(chapeus_soltos(c)) == 1
    rodar(c, 20)
    assert c.chapeu.lugar == "cabeca" and chapeus_soltos(c) == []
    assert c.colecao.cabeca == "touca"

def test_jogado_de_lado_nao_cai():
    c = com_chapeu()
    jogar_de_lado(c)
    assert c.chapeu.lugar in ("cabeca", "mao")

def test_voo_leva_na_mao_e_repoe():
    c = com_chapeu()
    c.encenar(Evento.PASSEIO_VOANDO)
    rodar(c, 1.5)
    assert c.chapeu.lugar == "mao"
    rodar(c, 40)
    assert c.chapeu.lugar == "cabeca"

def test_dar_chapeu_troca():
    c = com_chapeu("touca"); c.colecao.ganhar("coroa")
    ident = c.pegar_do_menu("chapeu:coroa", c.mundo.x, c.mundo.y - 30)
    c.soltar_solto(ident, c.mundo.x, c.mundo.y - 30)
    rodar(c, 0.5)
    assert c.colecao.dono == "coroa" and c.chapeu.modelo == "coroa"
    assert "chapeu:touca" not in c.nomes_fora()

def test_tirar_e_guardar_deixa_sem_chapeu():
    c = com_chapeu()
    c.zona_guardar = lambda gx, gy: gy < 50
    x, y = ponto_do_chapeu(c)                # helper: centro de CAIXA convertido para tela
    c.apertar(x, y); c.mover(x, 20); c.soltar_solto(ultimo_solto(c), x, 20)
    rodar(c, 30)
    assert c.colecao.dono == "" and c.colecao.cabeca == "" and c.chapeu.lugar == "fora"
```

E em `tests/test_cenas.py`: `BUSCAR_CHAPEU` desiste se o dono pega o chapéu no caminho (como o teste equivalente da `GUARDAR`).

- [ ] **Step 2: Run and see them fail.**
- [ ] **Step 3: Implement** (inclui os helpers `jogar_para_cima(c)`, `jogar_de_lado(c, forte=False)` (com `forte=True` passa de `JOGADA_FORTE`; a Tarefa 10 usa), `ponto_do_chapeu(c)`, `ultimo_solto(c)` em `tests/test_comportamento.py`).
- [ ] **Step 4: Run** `python -m pytest -q` → PASS.
- [ ] **Step 5: Commit** — `feat: chapeu cai, e buscado, voa na mao e troca de dono`.

---

### Task 10: Memória, segredos e cenas de chapéu no comportamento

**Files:**
- Modify: `blip_desktop/comportamento.py`, `blip_desktop/cenas.py` (cenas `CHAPEU_NOVO` e `TROCAR_CHAPEU`), `blip_desktop/diretor.py` (`Evento.CHAPEU_NOVO`, `Evento.TROCAR_CHAPEU`: este último entra no sorteio como ato raro, peso 3, `uma_por_dia=True`, só permitido com 2+ chapéus ganhos e conhecidos)
- Test: `tests/test_comportamento.py`, `tests/test_cenas.py`

**Interfaces:**
- Consumes: `Memoria` (2), `segredos.checar` (3), `Colecao` (4), `datas.chapeu_do_dia` (1), `vestir_chapeu` (9)
- Produces em `Comportamento`:
  - `self.memoria: Memoria` (vazia no `__init__`; o app troca)
  - `definir_agora(agora: datetime) -> None` — o app chama a cada quadro antes do `tick`; guarda `self._agora`. Sem chamada, usa `datetime(2026, 7, 1, 12)` fixo (testes).
  - `_contar(nome, n=1)` chamado em: arremesso acima de `JOGADA_FORTE` (`arremessos`), cada `_toque` (`cutucadas`), `_carinho` (`carinhos`), manobra pousada na cena da pista e kickflip do skate (`manobras`), `chegou_carta` aceita (`cartas`).
  - Sono: ao sair de `"dormindo"` em `_sono_passo`, `memoria.dormiu(t - inicio_do_sono, dia)`. **Também** enquanto dorme, ao passar de `SONO_LONGO_S` (para valer sem acordar).
  - `memoria.abrir_dia(dia)` a cada `tick` (barato e cobre a meia-noite).
  - `_segredos_passo(evento: str | None = None)` — chamado com `"cutucada_7"` no 7º toque e com `None` a cada 60 s; para cada segredo devolvido: `colecao.ganhar(premio)`.
  - Pendentes: com `livre`, sem tela cheia e `colecao.proximo_pendente()` → `Evento.CHAPEU_NOVO`. A cena: olha para cima, o chapéu cai do alto (um `Chapeu` solto que nasce acima da tela, sobre ele; a coroa cai a ~1,5 corpo de distância e ele anda até ela com `_ir_ate`); ao encostar na cabeça, `vestir_chapeu`, `colecao.cena_feita(id, dia)`, `expressao("comemorando")`, fala `chapeu_novo_<id>`. Cancelada no meio: o chapéu vai direto para a cabeça e conta como feita (para não repetir).
  - O 7º toque continua dizendo `easter` ("absolutamente nada") e **depois** roda o segredo: a graça é o chapéu cair logo em seguida.
  - Troca do dia: com `livre`, `colecao.troca_do_dia(dia, chapeu_do_dia(agora.date()))` não `None` e `memoria.primeira_vez_hoje("dia_cena_data", dia)` → `Evento.TROCAR_CHAPEU` com esse alvo; fala `chapeu_data_<id>` se for o da data, `chapeu_troca` se não.
  - Troca sozinho (sorteio): escolhe outro chapéu ganho e conhecido; `colecao.vestir(id, dia)`; fala `chapeu_troca`.
  - Marcos: com `livre` e `memoria.marco_pendente()` e pelo menos `MARCO_GAP_S = 600` desde o último → `dizer("memoria_" + contador, quantos=marco)` e `marco_comentado`.

- [ ] **Step 1: Write the failing tests**

```python
from datetime import datetime

def test_setima_cutucada_da_bone():
    c = novo()
    for _ in range(7):
        tocar(c); rodar(c, 0.3)
    assert "bone_cutuque" in c.colecao.ganhos
    rodar(c, 15)
    assert c.chapeu.modelo == "bone_cutuque" and c.colecao.pendentes == []

def test_natal_ganha_gorro_quando_livre():
    c = novo(); c.definir_agora(datetime(2026, 12, 25, 9))
    rodar(c, 70)
    assert "gorro_natal" in c.colecao.ganhos and c.chapeu.modelo == "gorro_natal"

def test_pendente_espera_acordar():
    c = novo(); c._sono = "dormindo"
    c.colecao.ganhar("touca")
    rodar(c, 5, mouse=None)
    assert c.colecao.pendentes == ["touca"]

def test_meia_noite_conta_dia_e_troca_chapeu():
    c = novo(); c.colecao.ganhar("gorro_natal"); c.colecao.cena_feita("gorro_natal", 0)
    c.colecao.ganhar("touca"); c.colecao.cena_feita("touca", 0); c.colecao.dar("touca", 0)
    c.definir_agora(datetime(2026, 12, 23, 23, 59)); rodar(c, 2)
    dias = c.memoria.valor("dias")
    c.definir_agora(datetime(2026, 12, 24, 0, 1)); rodar(c, 30)
    assert c.memoria.valor("dias") == dias + 1 and c.chapeu.modelo == "gorro_natal"

def test_arremesso_conta_e_comenta_marco():
    c = novo(); c.memoria.contar("arremessos", 9)
    jogar_de_lado(c, forte=True); rodar(c, 15)
    assert c.memoria.valor("arremessos") == 10
    rodar(c, 30)
    assert c.memoria.marco_pendente() is None
```

E em `tests/test_cenas.py`: `CHAPEU_NOVO` cancelada no meio deixa o chapéu na cabeça e sem pendente.

- [ ] **Step 2: Run and see them fail.**
- [ ] **Step 3: Implement.**
- [ ] **Step 4: Run** `python -m pytest -q` → PASS.
- [ ] **Step 5: Commit** — `feat: segredos dao chapeus e o Blip lembra das coisas`.

---

### Task 11: Chapéu na rede e as pistas

**Files:**
- Modify: `blip_desktop/rede.py` (`montar_anuncio`, `ler_anuncio`, `Par`, `Rede.definir_chapeu`), `blip_desktop/comportamento.py` (`definir_rede`, `chapeu_rede`), `blip_desktop/app.py` (`ler_rede`)
- Test: `tests/test_correio.py` (onde já estão os testes de `montar_anuncio`), `tests/test_comportamento.py`

**Interfaces:**
- Consumes: `chapeus.conferir_id`/`conhecido` (1), `Colecao.ganhos` (4)
- Produces:
  - `montar_anuncio(..., chapeu: str = "")` — inclui `"chapeu"` só se `conferir_id(chapeu)`.
  - `ler_anuncio` → dicionário com `"chapeu"` conferido (`""` se faltar ou vier lixo).
  - `Par.chapeu: str = ""`; `Rede.definir_chapeu(id: str)`.
  - `Comportamento.chapeu_rede -> str` (property): o modelo, se `chapeu.lugar in ("cabeca", "mao")`, senão `""`.
  - `definir_rede` aceita tuplas `(id, rótulo, estado, chapeu)`; `_chapeus_passo(dict[id, (rótulo, chapeu)])`:
    - quando o chapéu de um par muda para um valor não vazio (ou aparece pela primeira vez), com chance `ESTADO_FALA_CHANCE` e folga `ESTADO_FALA_GAP_S` (as mesmas dos estados, compartilhando `_estado_fala_em`):
      - ele também tem → `rede_chapeu_igual` (com `{nome}`);
      - conhecido e ele não tem → `pista_<id>`, no máximo uma vez por chapéu por dia (`dict[id, dia]` em memória de sessão);
      - desconhecido → `rede_chapeu_novo` (com `{nome}`).
  - `app.ler_rede` passa `p.chapeu` e chama `rede.definir_chapeu(comp.chapeu_rede)`.

- [ ] **Step 1: Write the failing tests**

```python
# rede
from blip_desktop.rede import ler_anuncio, montar_anuncio

def test_anuncio_leva_chapeu():
    d = ler_anuncio(montar_anuncio("abc12345", "Ana", "PC", 5000, chapeu="touca"))
    assert d["chapeu"] == "touca"
    assert ler_anuncio(montar_anuncio("abc12345", "Ana", "PC", 5000))["chapeu"] == ""

def test_anuncio_chapeu_lixo_ignorado():
    import json
    bruto = json.loads(montar_anuncio("abc12345", "Ana", "PC", 5000))
    bruto["chapeu"] = "X" * 300
    assert ler_anuncio(json.dumps(bruto).encode())["chapeu"] == ""

# comportamento
def test_pista_do_chapeu_que_nao_tem(monkeypatch):
    c = novo(); ditos = []
    monkeypatch.setattr(c, "_fala_rede", lambda g, **v: ditos.append(g))
    c._rng.random = lambda: 0.0
    c.definir_rede([("p1", "Ana", "", "")]); rodar(c, 1)
    c.definir_rede([("p1", "Ana", "", "gorro_natal")])
    assert ditos[-1] == "pista_gorro_natal"

def test_uma_pista_por_dia_por_chapeu(monkeypatch):
    c = novo(); ditos = []
    monkeypatch.setattr(c, "_fala_rede", lambda g, **v: ditos.append(g))
    c._rng.random = lambda: 0.0
    for chapeu in ("gorro_natal", "", "gorro_natal", "", "gorro_natal"):
        c.definir_rede([("p1", "Ana", "", chapeu)]); rodar(c, 400)
    assert ditos.count("pista_gorro_natal") == 1

def test_chapeu_desconhecido_e_igual(monkeypatch):
    c = novo(); ditos = []
    monkeypatch.setattr(c, "_fala_rede", lambda g, **v: ditos.append(g))
    c._rng.random = lambda: 0.0
    c.colecao.ganhar("touca")
    c.definir_rede([("p1", "Ana", "", "cartola")]); rodar(c, 400)
    c.definir_rede([("p1", "Ana", "", "touca")])
    assert ditos[-2:] == ["rede_chapeu_novo", "rede_chapeu_igual"]
```

- [ ] **Step 2: Run and see them fail.**
- [ ] **Step 3: Implement.**
- [ ] **Step 4: Run** `python -m pytest -q` → PASS.
- [ ] **Step 5: Commit** — `feat: chapeu dos outros Blips na rede e as pistas`.

---

### Task 12: Ligar no app, salvar e escrever as falas

**Files:**
- Modify: `blip_desktop/app.py` (`main`, `Motor` quadro), `falas_desktop.md`, `docs/superpowers/ideias.md`, `LEIA-ME.md`
- Test: `tests/test_app.py`, `tests/test_falas.py` (o existente cobra os gatilhos)

**Interfaces:**
- Consumes: tudo acima; `Config` (5)
- Produces:
  - `main`: `comp.memoria = Memoria(cfg.memoria)`; `comp.colecao = Colecao(cfg.chapeus, cfg.chapeu_dono, cfg.chapeu_cabeca, cfg.chapeu_cabeca_dia, cfg.pendentes)`; antes da chegada na caixa, `comp.vestir_chapeu(colecao.chapeu_do_dia(hoje, chapeu_do_dia(hoje_date)), pop=False)` e `colecao.vestir(...)` com o mesmo, se não vazio.
  - A cada quadro: `comp.definir_agora(agora)` (o `datetime.now()` que já existe).
  - `_guardar_chapeus(caminho, cfg, comp) -> None` (no estilo de `_guardar_rotina`): copia `memoria.para_salvar()` e os campos da coleção para `cfg` e salva; chamado no quadro quando `comp.memoria.mudou or comp.colecao.mudou` e já se passaram `SALVAR_CHAPEUS_S = 10.0` desde o último, e no `aboutToQuit`. Zera os dois `mudou`. `OSError` é engolido como hoje.
  - `falas_desktop.md`: grupos novos com pelo menos 2 falas cada (voz do Blip, seco e curto): `chapeu_caiu`, `chapeu_de_volta`, `chapeu_troca`, `rede_chapeu_igual`, `rede_chapeu_novo`; um grupo por chapéu `chapeu_novo_<id>` (enigmático, nunca diz como ganhou: "...tinha alguma coisa na minha cabeça?"); `chapeu_data_gorro_natal`, `chapeu_data_cone_ano_novo`; `pista_<id>` para os 5 (torta: "Dizem que em dezembro cai coisa do céu."); `memoria_arremessos`, `memoria_dias`, `memoria_cutucadas`, `memoria_carinhos` usando `{quantos}`. Atualizar a tabela de gatilhos do cabeçalho.
  - `ideias.md`: mover "conquistas e chapéus" para Feito (primeiro lote) e listar o roteiro do spec. `LEIA-ME.md`: uma linha sobre chapéus **sem** contar os segredos ("Às vezes ele ganha chapéus. Como? Ele não conta.").

- [ ] **Step 1: Write the failing test** (`tests/test_app.py`)

```python
def test_guardar_chapeus_salva_e_zera(tmp_path):
    from blip_desktop.app import _guardar_chapeus
    from blip_desktop.config import Config, carregar_config
    import random
    from blip_desktop.comportamento import Comportamento
    from blip_desktop.falas import Banco
    comp = Comportamento((0, 0, 1920, 1040), 64, Banco([]), random.Random(1))
    comp.memoria.contar("dias"); comp.colecao.ganhar("touca")
    cfg, caminho = Config(), str(tmp_path / "c.json")
    _guardar_chapeus(caminho, cfg, comp)
    c = carregar_config(caminho)
    assert c.memoria == {"dias": 1} and c.chapeus == ["touca"] and c.pendentes == ["touca"]
    assert not comp.memoria.mudou and not comp.colecao.mudou
```

- [ ] **Step 2: Run and see it fail.**
- [ ] **Step 3: Implement** o app e as falas.
- [ ] **Step 4: Run** `python -m pytest -q` → PASS, inclusive `test_todo_gatilho_do_codigo_tem_fala` e `test_todo_gatilho_tem_variedade`.
- [ ] **Step 5: Rodar o app de verdade** (`python -m blip_desktop`): jogar o Blip para cima e ver o chapéu cair e ser buscado; cutucar 7 vezes e ver o boné cair do céu; conferir o chapéu nos três tamanhos (Pequeno, Médio, Grande). Para ver o Natal sem esperar: rodar uma vez com `comp.definir_agora` fixo num script local, sem commitar.
- [ ] **Step 6: Commit** — `feat: chapeus ligados no app, salvos e com falas`.
