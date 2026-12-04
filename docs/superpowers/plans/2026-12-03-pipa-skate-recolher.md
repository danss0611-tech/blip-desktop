# Pipa com linha, skate maior, inventário que fecha e recolhimento — plano

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Fazer quatro coisas:
- a pipa voa só quando alguém segura a linha (o cursor ou o Blip), e caída fica deitada no chão;
- a linha pode ser cortada;
- o skate fica 1,5× maior e o Blip solto em cima dele anda;
- pegar um item fecha o inventário, e o Blip guarda o que ficou 40 s esquecido no chão.

**Architecture:**
- A lógica fica em Python puro: `aderecos.py`, um módulo novo `linhas.py`, `comportamento.py` e duas
  cenas novas em `cenas.py` (`PIPA` e `GUARDAR`).
- A linha é desenhada numa janela nova, `janela_linha.py`. Ela só pega o clique numa faixa estreita
  em volta do traço, com alfa 1/255; fora da faixa o clique passa para quem está embaixo.
- `PIPA` e `GUARDAR` não entram no sorteio do diretor. Quem começa essas cenas é a entrega da pipa
  e a checagem direta dos 40 s.

**Tech Stack:** Python 3, PySide6, pytest (`QT_QPA_PLATFORM=offscreen` em `tests/conftest.py`).

**Spec:** `docs/superpowers/specs/2026-12-03-pipa-skate-recolher-design.md`

## Global Constraints

- A lógica fica em Python puro; o Qt só desenha e cuida das janelas.
- Os tamanhos escalam com `k = lado/64` e `u = lado/26`.
- Nenhum timer novo. Janela nova só enquanto a linha existe (uma por linha).
- Quadros só quando algo se move: `Saida.repouso` é falso enquanto houver linha viva ou em fade.
- Nada pode bloquear cliques na área de trabalho, fora do que está desenhado e da faixa da linha.
- As cenas terminam limpas (`test_cada_cena_termina`) e um clique cancela.
- Voz das falas: seca e curta, nega o carinho, reclama de tudo, nunca é cruel e mora no PC.
- Cada etapa roda `python -m pytest tests -q` sem `| tail`, para não esconder o código de saída.
- Valores fixados no design:
  - recolhimento depois de **40 s** parado;
  - pausa entre um recolhimento e outro sorteada de **3 a 12 s**;
  - volta de skate antes de guardar em cerca de **40%** das vezes;
  - skate **1,5×** (`SKATE_MEIO` 5,5u → 8,25u);
  - linha de **3 a 3,5 lados**;
  - o Blip empina de **12 a 20 s**, com puxões a cada **2 a 4 s**;
  - fade da linha cortada em cerca de **0,5 s**;
  - faixa de clique de cerca de **6 px × k**.
- Trabalhar no branch `pipa-linha`, tirado da `main`.

## Review Focus

1. **Pipa arrastada até fora da tela ou contra o teto:** ela fica dentro da área, e a linha nunca
   fica com comprimento zero nem negativo.
2. **Item pego e solto em cima do Blip enquanto o inventário some:** não guarda e não deixa a
   janela do inventário presa, nem visível nem invisível.
3. **Recolhimento enquanto o dono arrasta outro item ou segura a pipa:** não começa. E, se o dono
   pegar o item durante a caminhada, a cena desiste.
4. **Clique na linha durante o fade do pedaço cortado:** não pode cortar de novo nem deixar duas
   linhas para a mesma pipa.
5. **Blip solto em cima de um skate que ainda está rolando:** não monta. Só monta em skate parado.

Os testes de cada linha estão nas tarefas: 1 → T3, 2 → T1, 3 → T6, 4 → T5, 5 → T2.

---

### Task 1: Pegar um item fecha o inventário

**Files:**
- Modify: `blip_desktop/inventario.py` (`mouseMoveEvent`, `passo`, `mouseReleaseEvent`)
- Test: `tests/test_inventario.py`

**Interfaces:**
- Produces: `JanelaInventario.saindo -> bool`. O inventário entra em `_saindo` quando o arrasto de
  um item que nasceu nele passa de `ARRASTO_PX`. Ele continua recebendo o mouse até soltar, mas
  `contem()` responde False. A janela só se esconde no `mouseReleaseEvent`.
- Regra a manter: apertar e soltar sem arrastar continua sendo "desistir" e guarda o item.
  O `test_desistir_soltando_no_proprio_inventario_guarda` não muda.

- [ ] **Step 1: Write the failing tests**

```python
def test_arrastar_item_do_inventario_fecha_e_nao_guarda_ao_soltar_na_caixa(comp):
    w = _inv(comp)
    comp.zona_guardar = w.contem
    c = w._celula(1).center().toPoint()
    QTest.mousePress(w, Qt.MouseButton.LeftButton, pos=c)
    QTest.mouseMove(w, pos=c + QPoint(40, 0))
    assert w.saindo and not w.contem(*_global(w, c))
    QTest.mouseRelease(w, Qt.MouseButton.LeftButton, pos=c)   # soltou de volta em cima da caixa
    assert comp.nomes_fora() != set() and not w.aberto


def test_inventario_que_some_ainda_entrega_o_arrasto(comp):
    w = _inv(comp)
    c = w._celula(1).center().toPoint()
    QTest.mousePress(w, Qt.MouseButton.LeftButton, pos=c)
    QTest.mouseMove(w, pos=c + QPoint(200, 0))
    for _ in range(60):
        w.passo(DT, QRect(900, 900, 104, 104), QRect(*AREA), comp.nomes_fora(), QPointF(0, 0), True)
    assert w.isVisible() or w._pegado is not None        # não se escondeu no meio do arrasto
    QTest.mouseRelease(w, Qt.MouseButton.LeftButton, pos=c + QPoint(200, 0))
    assert not w.aberto and not comp.segurando
```

(`_global(w, p)` é um helper do teste: `w.mapToGlobal(p)` → `(x, y)`.)

- [ ] **Step 2:** Run `python -m pytest tests/test_inventario.py -q -k "fecha_e_nao_guarda or ainda_entrega"`.
  Expected: FAIL (`saindo` não existe).
- [ ] **Step 3: Implement.**
  - No `mouseMoveEvent` com `_pegado` definido, chama `mover_solto` como hoje. Na primeira vez que
    `comp.segurando` vira True, liga `_saindo` (com `_t_saida = 0`).
  - `passo()` continua a animar o fade mesmo com `_pegado`, mas nunca chama `_esconder()` enquanto
    `_pegado` não for None.
  - No `mouseReleaseEvent`, guarda só se `contem()` (que já é falso quando `_saindo`); senão chama
    `soltar_solto`.
- [ ] **Step 4:** Run `python -m pytest tests -q`. Expected: tudo passa.
- [ ] **Step 5:** Commit `fix: pegar um item fecha o inventário (soltar no Blip não guarda mais)`.

---

### Task 2: Skate 1,5× e o Blip solto em cima dele anda

**Files:**
- Modify: `blip_desktop/aderecos.py` (`SKATE_MEIO`)
- Modify: `blip_desktop/desenho_aderecos.py` (`_skate` escala no comprimento, `caixa("skate")`)
- Modify: `blip_desktop/comportamento.py` (`_evento("pousou")`, flag de montar já)
- Modify: `blip_desktop/cenas.py` (`_skate` com entrada "já montado")
- Modify: `falas_desktop.md` (`skate_em_cima`)
- Test: `tests/test_aderecos.py`, `tests/test_inventario.py`

**Interfaces:**
- Produces:
  - `SKATE_MEIO = 8.25`;
  - `Comportamento._skate_ja_em_cima: bool`, consumido por `_skate`: quando verdadeiro, pula a
    caminhada e chama `montar_skate` na hora;
  - `Comportamento._pousou_no_skate() -> bool`, chamado no evento `"pousou"` quando
    `self._voo is not None`, isto é, quando o dono soltou o Blip.
- Condição para montar:
  - o skate é do inventário (`do_menu`), não está sumindo e não está pego;
  - `o.no_chao and o.em_repouso`;
  - `abs(mundo.x - o.x) < SKATE_MEIO * u`;
  - o Blip está acordado e `mundo.estado == "chao"`.

- [ ] **Step 1: Write the failing tests**

```python
def test_skate_tem_um_e_meio_do_tamanho_antigo():
    from blip_desktop.aderecos import SKATE_MEIO
    assert SKATE_MEIO == pytest.approx(8.25)

def test_blip_solto_em_cima_do_skate_parado_anda(comp):           # test_inventario
    x = comp.mundo.x + 300
    ident = comp.pegar_do_menu("skate", x, 900); comp.soltar_solto(ident, x, 900)
    rodar(comp, 3.0)
    _arrastar_blip_e_soltar(comp, x, comp.mundo.y - 150)   # apertar/mover/soltar_botao na cabeça
    subiu = False
    for _ in range(round(3.0 / DT)):
        comp.tick(DT, None); subiu = subiu or comp.mundo.altura_extra > 0
    assert subiu and comp.diretora.ativa == Evento.SKATE

def test_blip_solto_longe_do_skate_nao_monta(comp): ...      # x + 4 lados: altura_extra fica 0
def test_blip_solto_em_skate_rolando_nao_monta(comp): ...    # skate com vx=600: não monta (Review Focus 5)
```

- [ ] **Step 2:** Run the new tests. Expected: FAIL.
- [ ] **Step 3: Implement.**
  - Constante e desenho: a tábua e as rodas são distribuídas pelo novo comprimento; a altura não
    muda.
  - `_pousou_no_skate` define `_skate_entregue = ident` e `_skate_ja_em_cima = True`, chama
    `diretora.iniciar(Evento.SKATE, self)` e diz `skate_em_cima` (chance 0,5).
  - Em `_skate`, logo no começo: `if ator.consumir_skate_ja_em_cima(): pular a caminhada`. É um
    método que lê e zera a flag.
  - Ajustar os testes antigos de skate que dependem de `x0`/`x1`, se algum quebrar por causa do
    tamanho. Cada ajuste ganha uma linha de `Ruling:`.
- [ ] **Step 4:** Run `python -m pytest tests -q`. Expected: tudo passa. Também gerar
  `ferramentas/folha.py solto ferramentas/saida/skate_maior.gif skate jogar` e
  `cena SKATE ferramentas/saida/skate_cena2.gif`, e conferir que a tábua cabe os dois pés.
- [ ] **Step 5:** Commit `feat: skate 1,5x e o Blip largado em cima dele sai andando`.

---

### Task 3: Pipa caída por padrão e empinada pelo cursor (física + linha + janela)

**Files:**
- Modify: `blip_desktop/aderecos.py` (`Pipa` reescrita)
- Create: `blip_desktop/linhas.py`
- Create: `blip_desktop/janela_linha.py`
- Modify: `blip_desktop/comportamento.py` (`Saida.linhas`, `_saida_linhas`, `repouso`)
- Modify: `blip_desktop/app.py` (`_aplicar_linhas`, `proprias()`)
- Modify: `blip_desktop/desenho_aderecos.py` (pipa deitada)
- Modify: `falas_desktop.md` (`pipa_caiu`)
- Test: `tests/test_aderecos.py` (reescreve a seção da pipa), `tests/test_linhas.py` (novo),
  `tests/test_janela.py`

**Interfaces:**
- Produces (`aderecos.py`):
  - `PIPA_LINHA = 3.25` (lados; em px: `PIPA_LINHA * 26 * u`).
  - `Pipa.segura: tuple[float, float] | None`, a ponta da linha na mão de alguém.
    - `Pipa.segurar_linha(px, py)` é chamada a cada quadro por quem segura.
    - `Pipa.soltar_linha()` larga a linha.
  - `Pipa.deitada: bool`: no chão e sem linha. `em_repouso` exige `deitada` e a cauda quieta.
  - `Pipa.estado_desenho()` ganha `"deitada": bool`.
  - Sobrescreve `pegar/arrastar/soltar`: pegar = segurar a linha no cursor; arrastar = mover a mão;
    soltar = `soltar_linha()`, avisando `("fala", "pipa_caiu", 0.3)`.
- Física:
  - Sem linha e no ar, cai com arrasto pequeno (bem mais rápido que a pipa de hoje: chega ao chão
    caindo de 300 px em menos de 2,5 s) e um balanço leve. Ao tocar o chão, fica deitada.
  - Com linha, o alvo é `segura + (−sentido × 0,35 L, −0,9 L)`, onde L é o comprimento da linha e
    o sentido é o do último movimento de quem segura; vale +1 quando parado. Uma mola leva a pipa
    até o alvo, com balanço de vento.
  - A distância até a mão é limitada a L: corda; a pipa nunca fica mais longe que isso.
  - Dentro da área (Review Focus 1): clamp em x, no teto e no chão.
- Produces (`linhas.py`, Python puro):
  - `@dataclass Linha(id: int, x0: float, y0: float, x1: float, y1: float, alfa: float, dono: str)`.
    - `dono` é `"cursor"`, `"blip"`, `"solta"` ou `"fade"`.
    - `x0,y0` é a mão (ou a ponta livre); `x1,y1` é a pipa.
  - `curva(l: Linha) -> tuple[float, float]`: ponto de controle da Bézier. A linha pende
    proporcionalmente à folga.
  - `perto(l: Linha, gx, gy, tol) -> bool`: distância do ponto à curva, amostrada em 16 trechos.
    O teste usa; a janela usa para decidir cortar ou agarrar.
- Produces (`comportamento.py`):
  - `Saida.linhas: list[Linha]`. Há uma linha `"cursor"` enquanto a pipa está pega pelo cursor.
  - `repouso` é falso se `linhas` não estiver vazia.
  - Ao soltar, a linha vira `"fade"` e some em `LINHA_FADE_S = 0.5`.
- Produces (`janela_linha.py`):
  - `JanelaLinha(comp, lado)` com `aplicar(l: Linha) -> bool`. Ocupa o retângulo das pontas mais
    a folga; repinta só se mudou.
  - Desenha a faixa com alfa 1/255 e largura `6 * k` px, e o traço em `COR_FIO`, com 1,5 px × k e
    opacidade `alfa`.
  - O `mousePress` vai para a T5; nesta tarefa só ignora.

- [ ] **Step 1: Write the failing tests** (substituem os testes antigos de pipa que descrevem flutuar)

```python
def test_pipa_solta_no_ar_cai_e_fica_deitada():
    p = Pipa(900, 600, U, 1.0)
    passar(p, 2.5)
    assert p.deitada and p.estado_desenho()["deitada"]
    passar(p, 3.0)
    assert p.em_repouso

def test_pipa_com_linha_voa_acima_da_mao():
    p = Pipa(900, 900, U, 1.0)
    p.pegar(900, 900)
    for i in range(120):
        p.arrastar(900 + i * 2, 900); p.passo(DT, AREA)
    L = PIPA_LINHA * 26 * U
    assert p.y < 900 - 0.6 * L and math.hypot(p.x - p.segura[0], p.y - p.segura[1]) <= L + 1

def test_soltar_a_linha_derruba_a_pipa():
    ...  # pega, voa 2 s, soltar(): avisos tem ("fala","pipa_caiu",0.3); 5 s depois deitada

@pytest.mark.parametrize("cx,cy", [(5, 5), (1915, 30), (960, -200)])
def test_pipa_empinada_no_canto_fica_dentro(cx, cy):           # Review Focus 1
    ...  # cursor no canto/fora: AREA contém a pipa e a distância à mão > 0

def test_linha_perto_acha_o_traco_e_ignora_longe():             # test_linhas.py
    l = Linha(1, 100, 500, 300, 200, 1.0, "blip")
    assert perto(l, 200, 350, 6) and not perto(l, 400, 500, 6)

def test_saida_tem_linha_so_enquanto_seguram(comp):             # test_inventario
    ident = comp.pegar_do_menu("pipa", 900, 800)
    assert [l.dono for l in comp.tick(DT, None).linhas] == ["cursor"]
    comp.mover_solto(ident, 950, 800); comp.soltar_solto(ident, 1300, 800)
    assert comp.tick(DT, None).linhas[0].dono == "fade"
    rodar(comp, 1.0)
    assert comp.tick(DT, None).linhas == []

def test_janela_linha_so_repinta_quando_muda(qapp):              # test_janela
    ...  # aplicar(l) True, aplicar(mesma l) False, aplicar(l movida) True
```

- [ ] **Step 2:** Run the new tests. Expected: FAIL (`deitada`, `linhas` e `PIPA_LINHA` não existem).
- [ ] **Step 3: Implement.**
  - Mantém a cauda: seguir-o-líder com peso e deitada no chão (a correção da revisão anterior).
  - Desenho deitado: o losango girado 90° e achatado, rente ao chão.
  - App: `_aplicar_linhas(s)` cria e fecha uma `JanelaLinha` por id, como `_aplicar_soltos`, e
    `proprias()` inclui essas janelas.
- [ ] **Step 4:** Run `python -m pytest tests -q`. Expected: tudo passa. Também gerar GIFs:
  `folha.py solto ... pipa cair` e um modo novo `folha.py linha SAIDA.gif`, em que o cursor
  sintético arrasta a pipa num zigue-zague e solta. Conferir que a pipa sobe atrás do cursor e cai
  deitada.
- [ ] **Step 5:** Commit `feat: pipa caída por padrão e empinada pela linha no cursor`.

---

### Task 4: Cena PIPA — o Blip empina

**Files:**
- Modify: `blip_desktop/diretor.py` (`Evento.PIPA`, fora da tabela `Entrada`)
- Modify: `blip_desktop/cenas.py` (`_pipa`, `SO_NO_CHAO` inclui PIPA)
- Modify: `blip_desktop/comportamento.py` (entrega, mão que segura a linha)
- Modify: `falas_desktop.md`, `GATILHOS_SOLTOS` (`pipa_sobe`, `pipa_puxao_blip`, `pipa_recolhe`)
- Test: `tests/test_inventario.py`, `tests/test_cenas.py` (via `test_cada_cena_termina`, que já
  pega a cena nova)

**Interfaces:**
- Consumes: `Pipa.segurar_linha/soltar_linha` (T3) e `_perto_do_blip` + `ENTREGA_MAX`, que já
  existem.
- Produces:
  - `Comportamento._pode_receber() -> bool`: extraído de `_entregar_skate`, e agora usado pelos
    dois itens.
  - `Comportamento._entregar_pipa(ident)`.
  - `Comportamento.pipa_do_blip: int | None`.
  - `Comportamento.empinar(ident) -> bool` e `Comportamento.largar_pipa(fade: bool = True)`.
  - Enquanto `pipa_do_blip` estiver definido, a cada tick:
    `pipa.segurar_linha(*self.ponto_da_mao("dir"))` e uma `Linha` com dono `"blip"`.
  - `Comportamento.recolher_pipa(ident)`: a pipa sai da tela e volta ao inventário com o fade
    normal de guardar.
- Roteiro da cena `_pipa`:
  1. `empinar`;
  2. anda de 1,5 a 2,5 lados para um lado livre (`_sentido_livre`);
  3. para;
  4. empina por `uniform(12, 20)` s, com um puxão a cada `uniform(2, 4)` s: tranco de
     `-PIPA_PUXAO` na pipa e um gesto de braço, com `pipa_puxao_blip` (chance 0,3);
  5. recolhe: o L da linha encurta até 0,3 lado em 1,5 s, e `pipa_recolhe` (chance 0,5);
  6. `recolher_pipa`.
  - No `finally`: se ainda segura, `largar_pipa()`, e a pipa cai e fica deitada.
- Clique na pipa enquanto o Blip segura: cancela a cena (Ruling a anotar: igual a clicar nele).

- [ ] **Step 1: Write the failing tests**

```python
def test_pipa_entregue_ele_empina_e_guarda(comp):
    x, y = comp.mundo.x, comp.mundo.y - 20
    ident = comp.pegar_do_menu("pipa", x, y); comp.soltar_solto(ident, x, y)
    assert comp.diretora.ativa == Evento.PIPA
    rodar(comp, 6.0)
    s = comp.tick(DT, None)
    assert [l.dono for l in s.linhas] == ["blip"] and comp.solto(ident).y < comp.mundo.y - 64
    rodar(comp, 25.0)
    assert comp.diretora.ativa is None and "pipa" not in comp.nomes_fora() and comp.tick(DT, None).linhas == []

@pytest.mark.parametrize("t", [0.5, 4.0, 10.0, 21.0])
def test_clique_no_blip_cancela_e_a_pipa_cai_deitada(comp, t): ...

def test_pipa_entregue_dormindo_so_cai(comp): ...
```

- [ ] **Step 2:** Run the new tests. Expected: FAIL.
- [ ] **Step 3:** Implement as above.
- [ ] **Step 4:** Run `python -m pytest tests -q`. Expected: tudo passa. Também gerar
  `folha.py cena PIPA ferramentas/saida/pipa_cena.gif`, com a pipa entregue antes, como faz o modo
  `cena SKATE`.
- [ ] **Step 5:** Commit `feat: o Blip empina a pipa que recebe, recolhe e guarda`.

---

### Task 5: Cortar a linha e agarrar a linha solta

**Files:**
- Modify: `blip_desktop/aderecos.py` (`Pipa.cortar(comprimento)` e `Pipa.ponta_solta`)
- Modify: `blip_desktop/comportamento.py` (`clicar_linha`, `agarrar_linha`)
- Modify: `blip_desktop/janela_linha.py` (mouse)
- Modify: `falas_desktop.md` (`pipa_cortou`)
- Test: `tests/test_aderecos.py`, `tests/test_inventario.py`, `tests/test_janela.py`

**Interfaces:**
- Produces:
  - `Pipa.cortar(comprimento: float)`: larga a linha, e a pipa passa a arrastar um pedaço desse
    comprimento.
  - `Pipa.ponta_solta -> tuple | None`: a ponta pende, seguindo a pipa com peso, como um ponto da
    cauda. Ao pousar, `cortar` acaba e o pedaço vira fade.
  - `Comportamento.clicar_linha(id, gx, gy) -> str`, que devolve `"cortou"`, `"agarrou"` ou `""`:
    - dono `"blip"`: divide no ponto do clique. O lado do Blip vira uma `Linha` `"fade"`, de 0,5 s.
      A pipa recebe `cortar(dist(ponto, pipa))`. A cena é cancelada com motivo `"corte"`, a
      reação é `SURPRESO` e a fala `pipa_cortou` (sem sorteio, se acordado).
    - dono `"solta"`: equivale a `apertar_solto` + `pegar` na pipa no ponto do clique, já
      arrastando. Volta a ser `"cursor"` com L cheio.
    - dono `"fade"`: nada (Review Focus 4).
  - `JanelaLinha`: o `mousePress` esquerdo chama `clicar_linha`. Se agarrou, os moves e o release
    seguem para `mover_solto/soltar_solto` da pipa.

- [ ] **Step 1: Write the failing tests**

```python
def test_cortar_a_linha_do_blip(comp):
    ident = _entregar_pipa(comp); rodar(comp, 8.0)
    l = comp.tick(DT, None).linhas[0]
    mx, my = (l.x0 + l.x1) / 2, (l.y0 + l.y1) / 2
    assert comp.clicar_linha(l.id, mx, my) == "cortou"
    donos = sorted(x.dono for x in comp.tick(DT, None).linhas)
    assert donos == ["fade", "solta"] and comp.diretora.ativa is None
    assert comp.ultima_fala.gatilho == "pipa_cortou"

def test_agarrar_a_linha_solta_volta_a_empinar(comp): ...   # clicar_linha na "solta" -> "agarrou"; dono "cursor"
def test_linha_solta_some_quando_a_pipa_pousa(comp): ...    # sem agarrar: 6 s depois linhas == [] e pipa deitada
def test_clicar_no_pedaco_em_fade_nao_faz_nada(comp): ...    # "" e só uma linha da pipa (Review Focus 4)
def test_janela_linha_clique_na_faixa_corta(qapp, comp): ... # QTest.mousePress no meio do traço
```

- [ ] **Step 2:** Run the new tests. Expected: FAIL.
- [ ] **Step 3:** Implement as above.
- [ ] **Step 4:** Run `python -m pytest tests -q`. Expected: tudo passa. Também gerar o GIF
  `pipa_corte.gif`: a cena, um corte simulado e o fade.
- [ ] **Step 5:** Commit `feat: clicar na linha corta; a linha solta pode ser agarrada`.

---

### Task 6: O Blip recolhe o que ficou 40 s no chão

**Files:**
- Modify: `blip_desktop/comportamento.py` (`_Solto.parado_s`, `_recolher_passo`,
  `item_esquecido`, `recolher_item`)
- Modify: `blip_desktop/diretor.py` (`Evento.GUARDAR`, fora da tabela)
- Modify: `blip_desktop/cenas.py` (`_guardar`, `SO_NO_CHAO` inclui GUARDAR)
- Modify: `falas_desktop.md` (`guarda_item`)
- Test: `tests/test_inventario.py`

**Interfaces:**
- Produces:
  - `RECOLHE_S = 40.0`, `RECOLHE_PAUSA = (3.0, 12.0)`, `SKATE_ANTES = 0.4`.
  - `_Solto.parado_s: float`. Soma `dt` só se valem todas:
    - `do_menu`, não sumindo, não pego;
    - `obj.em_repouso`;
    - `obj.y` no chão: dentro de 2u do fundo da área, o que exclui o balão no teto;
    - não é `BombaTinta`;
    - sem linha (nenhuma `Linha` desta pipa);
    - não é a `pipa_do_blip`.

    Em qualquer outro caso zera. `apertar_solto` também zera.
  - `item_esquecido() -> int | None`: o de maior `parado_s` que seja ≥ `RECOLHE_S`.
  - `_recolher_passo(dt)`, no `tick` depois do diretor. Começa a cena se:
    - `livre`, acordado, `mundo.estado == "chao"`, sem tela cheia, sem `_botao`, sem `_arrasto`;
    - `self._t >= self._recolher_em`;
    - `item_esquecido()` existe.

    Se o item é skate e `rng.random() < SKATE_ANTES` e `not s.ja_andou`, inicia `Evento.SKATE`. O
    skate que desce fica com `parado_s = RECOLHE_S` e `ja_andou = True`. Senão inicia
    `Evento.GUARDAR`.
  - `recolher_item(ident) -> bool`: tira o solto da tela, `segurar(nome, "dir")` por 0,6 s, depois
    `guardar()`. O nome volta a ficar disponível no menu. Fala `guarda_item` com chance 0,5.
  - No fim de qualquer `GUARDAR` ou `SKATE` vindo daqui:
    `self._recolher_em = self._t + rng.uniform(*RECOLHE_PAUSA)`.
- Roteiro da cena `_guardar`:
  1. alvo = `item_esquecido()`;
  2. anda até ele, com limite `3 + dist/(40 k)`;
  3. em cada quadro, desiste se o item sumir, for pego ou `parado_s` zerar (Review Focus 3);
  4. `recolher_item`;
  5. `yield segundos(0.6)`.
  - O clique cancela pelo mecanismo de sempre. O `parado_s` do item é zerado no `finally` se não
    foi recolhido.

- [ ] **Step 1: Write the failing tests**

```python
def test_item_esquecido_40s_ele_recolhe(comp):
    x = comp.mundo.x + 300
    ident = comp.pegar_do_menu("bola", x, 900); comp.soltar_solto(ident, x, 900)
    rodar(comp, 38.0)
    assert "bola" in comp.nomes_fora() and comp.diretora.ativa != Evento.GUARDAR
    rodar(comp, 15.0)
    assert "bola" not in comp.nomes_fora()

def test_mexer_no_item_zera_a_contagem(comp): ...            # aos 30 s arrasta um pouco; aos 45 s ainda está fora
def test_nao_recolhe_enquanto_o_dono_segura_algo(comp): ...  # Review Focus 3
def test_dono_pega_o_item_no_caminho_a_cena_desiste(comp): ...
def test_varios_itens_pausas_diferentes(comp): ...           # 3 itens: os dois intervalos entre recolhimentos diferem e ficam em [3, 12+andar]
def test_balao_no_teto_nao_conta(comp): ...                  # balão sobe; aos 25 s parado_s == 0
def test_bomba_nao_entra(comp): ...
def test_skate_as_vezes_da_uma_volta_antes(comp, monkeypatch): ...  # rng forçado < 0.4: ativa == SKATE, depois GUARDAR
def test_clique_cancela_o_recolhimento(comp): ...            # item fica, parado_s volta a contar do zero
```

- [ ] **Step 2:** Run the new tests. Expected: FAIL.
- [ ] **Step 3:** Implement as above.
- [ ] **Step 4:** Run `python -m pytest tests -q`. Expected: tudo passa. Também gerar
  `folha.py cena GUARDAR ferramentas/saida/guardar_cena.gif` com uma bola esquecida antes.
- [ ] **Step 5:** Commit `feat: o Blip recolhe os itens esquecidos no chão`.

---

### Task 7: Documentação e falas

**Files:**
- Modify: `LEIA-ME.md`:
  - tabela do mouse: linha da pipa e Blip solto no skate;
  - inventário fecha ao pegar;
  - recolhimento;
  - modo `folha.py linha`.
- Modify: `docs/superpowers/ideias.md`: linhas "Feito".
- Modify: `falas_desktop.md`: revisar a voz das falas novas.
- Test: `tests/test_inventario.py::test_todo_gatilho_dos_objetos_tem_fala`, que já cobre os gatilhos.

- [ ] **Step 1:** Escrever as seções.
- [ ] **Step 2:** Run `python -m pytest tests -q`. Expected: tudo passa.
- [ ] **Step 3:** Commit `docs: pipa com linha, skate maior e recolhimento no LEIA-ME e ideias`.
