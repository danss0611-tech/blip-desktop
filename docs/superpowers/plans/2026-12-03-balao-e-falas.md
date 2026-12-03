# Balão de fala e falas do desktop — plano de implementação

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Balão no estilo "Visor" com movimento contínuo (entra, segue, troca de lado e sai sem saltos) e um banco de falas só de PC.

**Architecture:** O movimento do balão vira lógica pura e testada (`balao_anim.py`: molas de seguir e de pop, fade de cada letra, saída, bolinhas do pensamento, lado do bico). `balao.py` só desenha e move a janela, guardando por fala o que não muda (layout das letras, forma da nuvem, sombra). As falas passam a vir só de `falas_desktop.md`; o leitor do banco do aparelho sai.

**Tech Stack:** Python 3.12, PySide6, pytest. Sem dependência nova.

**Spec:** `docs/superpowers/specs/2026-12-03-balao-e-falas-design.md` (leia junto; a spec anterior é `2026-12-03-blip-desktop-repaginacao-design.md` §13).

## Global Constraints

- Trabalho no branch `balao-e-falas` (sai da `main`), um commit por tarefa.
- Comentários, nomes e falas em português, como o resto do projeto; módulos em ASCII.
- Lógica em Python puro; Qt só em `balao.py`, `app.py` e `ferramentas/folha.py`.
- O ritmo da fala (`fala.py`: letras, pausas, tempo de leitura) e as regras de quando ele fala não mudam.
- Custo do balão por quadro (medido com o script do Task 2, passo 7): hoje 0,33 ms fala e 2,4 ms pensamento; o novo fica ≤ 0,6 ms nos dois.
- Voz das falas: seco e curto, constata, pausa, veredito no fim; afeto sempre negado; faz tudo reclamando; nunca cruel; até 4 linhas curtas.
- Rodar todos os testes: `python -m pytest tests -q`.

## Review Focus

1. **Blip perto do topo da tela** (sentado numa janela alta, arrastado lá em cima): o balão desliza para baixo dele e nenhum quadro do balão sai da tela → Task 2 `test_balao_troca_de_lado_sem_sair_da_tela`.
2. **Fala com `~pensamento~` no meio**: o trecho em itálico é medido com a fonte itálica e nenhuma linha passa da caixa → Task 2 `test_linha_mista_cabe_na_caixa`.
3. **Tela cheia no meio de uma fala**: o balão some na hora (sem animação de saída) e o relógio cai para o ritmo de escondido → Task 2 `test_tela_cheia_esconde_na_hora` e `test_intervalo_do_relogio`.
4. **Cutucadas seguidas** (fala nova chega enquanto a anterior está saindo): o balão novo começa limpo → Task 1 `test_nova_fala_durante_a_saida_recomeca`.
5. **Dono edita `falas_desktop.md` e esquece de fechar um bloco**: o app abre e só aquela fala sai torta → Task 3 `test_bloco_sem_fechar_nao_derruba`.

---

### Task 1: Movimento do balão (puro)

**Files:**
- Create: `blip_desktop/balao_anim.py`
- Test: `tests/test_balao_anim.py`

**Interfaces:**
- Consumes: `mola.Mola`, `mola.mola_passo(m, alvo, dt, freq_hz, amort)`.
- Produces (usados pelo Task 2):
  - constantes `ESCALA_INICIO = 0.6`, `POP_MOLA = (4.5, 0.5)`, `ENTRADA_S = 0.12`, `SEGUIR_MOLA = (5.0, 0.9)`, `ATRASO_MAX = 28.0` (px), `LETRA_FADE_S = 0.12`, `LETRA_SOBE = 2.0` (px), `SAIDA_S = 0.16`, `SAIDA_ESCALA = 0.8`, `BOLINHA_ATRASO_S = 0.07`, `BOLINHA_S = 0.12`.
  - `class AnimBalao` com `comecar(alvo: tuple[float, float]) -> None`, `passo(dt: float, alvo: tuple[float, float] | None, letras: int) -> None` (alvo `None` = fica onde está), `sair() -> None`, `deslizar() -> None` (o próximo deslocamento do alvo é troca de lado: sem limite de atraso até chegar a `ATRASO_MAX` do alvo; depois o limite volta), propriedades `pos -> tuple[float, float]`, `escala -> float`, `opacidade -> float`, `saindo -> bool`, `acabou -> bool`, e `letra(i: int) -> tuple[float, float]` (alfa 0..1, deslocamento y em px), `bolinha(k: int) -> float` (escala 0..1 da k-ésima bolinha do pensamento).
  - `lado(caixa: tuple[float, float, float, float], cabeca: tuple[float, float, float, float]) -> str` ∈ `"cima" | "baixo" | "direita" | "esquerda"` (retângulos x, y, w, h: onde o balão está em relação à cabeça).

- [ ] **Step 1: Criar o branch**

Run: `git switch -c balao-e-falas`

- [ ] **Step 2: Escrever os testes que falham** em `tests/test_balao_anim.py`

```python
from blip_desktop import balao_anim as A
from blip_desktop.balao_anim import AnimBalao, lado

DT = 1 / 60

def rodar(a, s, alvo, letras=0):
    for _ in range(round(s / DT)):
        a.passo(DT, alvo, letras)

def test_comeca_no_alvo_sem_deslizar():
    a = AnimBalao(); a.comecar((100.0, 50.0)); a.passo(DT, (100.0, 50.0), 0)
    assert a.pos == (100.0, 50.0)

def test_segue_o_alvo_suave_e_chega():
    a = AnimBalao(); a.comecar((0.0, 0.0)); a.passo(DT, (40.0, 0.0), 0)
    assert 0 < a.pos[0] < 40
    rodar(a, 1.0, (40.0, 0.0))
    assert abs(a.pos[0] - 40) < 0.5

def test_atraso_tem_limite():
    a = AnimBalao(); a.comecar((0.0, 0.0)); a.passo(DT, (500.0, 0.0), 0)
    assert 500 - a.pos[0] <= A.ATRASO_MAX + 1e-6

def test_troca_de_lado_desliza_sem_limite_e_o_limite_volta():
    a = AnimBalao(); a.comecar((0.0, 0.0)); a.deslizar(); a.passo(DT, (0.0, 120.0), 0)
    assert 0 < a.pos[1] < 120 - A.ATRASO_MAX                # deslizou, não saltou
    rodar(a, 1.0, (0.0, 120.0))
    assert abs(a.pos[1] - 120) < 0.5
    a.passo(DT, (0.0, 620.0), 0)
    assert 620 - a.pos[1] <= A.ATRASO_MAX + 1e-6

def test_pop_passa_um_pouco_e_volta():
    a = AnimBalao(); a.comecar((0.0, 0.0))
    assert a.escala == A.ESCALA_INICIO
    pico = 0.0
    for _ in range(60):
        a.passo(DT, (0.0, 0.0), 0); pico = max(pico, a.escala)
    assert 1.0 < pico < 1.12 and abs(a.escala - 1) < 0.01

def test_opacidade_entra_em_ENTRADA_S():
    a = AnimBalao(); a.comecar((0.0, 0.0))
    a.passo(A.ENTRADA_S / 2, (0.0, 0.0), 0); assert 0.4 < a.opacidade < 0.6
    a.passo(A.ENTRADA_S, (0.0, 0.0), 0); assert a.opacidade == 1.0

def test_letra_aparece_com_fade_e_sobe():
    a = AnimBalao(); a.comecar((0.0, 0.0)); a.passo(DT, None, 3)
    assert a.letra(5) == (0.0, A.LETRA_SOBE)              # ainda não apareceu
    a.passo(A.LETRA_FADE_S / 2, None, 3)
    alfa, dy = a.letra(0); assert 0.3 < alfa < 0.8 and 0 < dy < A.LETRA_SOBE
    a.passo(A.LETRA_FADE_S, None, 3)
    assert a.letra(2) == (1.0, 0.0)

def test_completar_faz_as_restantes_entrarem_juntas():
    a = AnimBalao(); a.comecar((0.0, 0.0)); a.passo(DT, None, 2); a.passo(DT, None, 10)
    assert a.letra(2) == a.letra(9)

def test_saida_encolhe_e_apaga():
    a = AnimBalao(); a.comecar((0.0, 0.0)); rodar(a, 1.0, (0.0, 0.0))
    a.sair(); a.passo(A.SAIDA_S / 2, None, 0)
    assert a.saindo and 0 < a.opacidade < 1 and a.escala < 1 and not a.acabou
    a.passo(A.SAIDA_S, None, 0)
    assert a.acabou and a.opacidade == 0.0 and abs(a.escala - A.SAIDA_ESCALA) < 0.02

def test_nova_fala_durante_a_saida_recomeca():
    a = AnimBalao(); a.comecar((0.0, 0.0)); rodar(a, 1.0, (0.0, 0.0), 5)
    a.sair(); a.passo(0.05, None, 5)
    a.comecar((30.0, 10.0))
    assert not a.saindo and a.escala == A.ESCALA_INICIO and a.pos == (30.0, 10.0)
    assert a.letra(0) == (0.0, A.LETRA_SOBE)

def test_bolinhas_do_pensamento_em_sequencia():
    a = AnimBalao(); a.comecar((0.0, 0.0)); a.passo(A.BOLINHA_ATRASO_S * 1.5, None, 0)
    assert a.bolinha(0) > a.bolinha(1) > a.bolinha(2) == 0.0
    rodar(a, 1.0, None)
    assert [a.bolinha(k) for k in range(3)] == [1.0, 1.0, 1.0]

def test_lado():
    cab = (100.0, 100.0, 40.0, 40.0)
    assert lado((60.0, 20.0, 120.0, 60.0), cab) == "cima"
    assert lado((60.0, 160.0, 120.0, 60.0), cab) == "baixo"
    assert lado((160.0, 90.0, 120.0, 60.0), cab) == "direita"
    assert lado((-140.0, 90.0, 120.0, 60.0), cab) == "esquerda"
    assert lado((60.0, 50.0, 120.0, 60.0), cab) == "cima"   # no meio do deslize: vence o eixo de maior folga
```

- [ ] **Step 3: Rodar e ver falhar**

Run: `python -m pytest tests/test_balao_anim.py -q`
Expected: FAIL (`ModuleNotFoundError: blip_desktop.balao_anim`)

- [ ] **Step 4: Implementar `blip_desktop/balao_anim.py`**

Seguir: duas `Mola` (x e y) com `SEGUIR_MOLA`; depois do passo, se não está deslizando e a distância ao alvo passar de `ATRASO_MAX`, puxar a posição para a borda desse raio (elástico) e zerar a velocidade na direção do alvo. Pop: `Mola(ESCALA_INICIO)` rumo a 1 com `POP_MOLA`. `letra(i)`: guarda o instante em que cada índice apareceu (todos os novos de um passo ganham o mesmo instante); alfa = `(t − t_i) / LETRA_FADE_S` cortado em 0..1, com saída suave (1 − (1 − a)²); `dy = LETRA_SOBE · (1 − alfa)`. Saída: `escala = pop · (1 − (1 − SAIDA_ESCALA) · s)` e `opacidade = entrada · (1 − s)`, com `s = tempo_saindo / SAIDA_S` cortado em 0..1 e acelerando (s²). `bolinha(k)`: `(t − k·BOLINHA_ATRASO_S) / BOLINHA_S` cortado em 0..1, saída suave. `lado`: se a caixa está toda acima/abaixo/à direita/à esquerda da cabeça, esse lado; se se sobrepõe, o eixo em que o centro da caixa está mais longe do centro da cabeça (normalizado pela meia-soma das medidas nesse eixo).

- [ ] **Step 5: Rodar e ver passar**

Run: `python -m pytest tests/test_balao_anim.py -q`
Expected: 12 passed

- [ ] **Step 6: Commit**

```bash
git add blip_desktop/balao_anim.py tests/test_balao_anim.py
git commit -m "feat: movimento do balão (molas, fade das letras, saída)"
```

---

### Task 2: Balão no estilo Visor

**Files:**
- Modify: `blip_desktop/balao.py` (reescrita do desenho e da `JanelaBalao`; `posicao_balao` fica igual)
- Modify: `blip_desktop/app.py` (saída animada, relógio)
- Modify: `blip_desktop/comportamento.py:63-69,885` (`Balao` perde `opacidade`)
- Modify: `blip_desktop/fala.py` (sai `FADE_S`, `Locutor._desde` e `Locutor.opacidade`)
- Modify: `ferramentas/folha.py` (subcomando `balao`)
- Test: `tests/test_janela.py`

**Interfaces:**
- Consumes: Task 1 inteiro.
- Produces:
  - `Balao(trechos, pensamento, id, completo=[])` (sem `opacidade`).
  - `balao.py`: `MARGEM = 26` (folga da janela em volta da caixa: bico, pop e sombra), `LARGURA_MAX = 250`; `quebrar(completo, medir: Callable[[list[Letra]], float], largura_max) -> list[list[Letra]]`; `JanelaBalao.mostrar(balao, blip: QRect, tela: QRect, dt: float = 1/60)`, `JanelaBalao.esconder(dt: float = 0.0, ja: bool = True)`, propriedade `JanelaBalao.saindo -> bool`, propriedade `JanelaBalao.caixa -> QRectF` (a caixa na tela na posição atual da mola, sem a escala do pop; para testes).
  - `app.intervalo_relogio(escondido_tela_cheia: bool, repouso: bool, balao_saindo: bool) -> int`.

Aparência (da prévia aprovada): corpo com raio 12, degradê vertical (30,37,56) → (14,18,30), borda 1,2 px em `COR_CABECA` com alfa 0,30, sombra preta alfa 0,35 deslocada 3 px para baixo; bico curvo (duas cúbicas) com base de 18 px e 9 px de comprimento, base deslizando pela borda na direção da cabeça (a pelo menos raio + 8 px dos cantos) e ponta apontando para o centro da cabeça; fonte `setFamilies(["Segoe UI Variable Text", "Segoe UI"])` 10 pt, entrelinha ×1,06, folga 12 px dos lados e 9 em cima/embaixo; texto (234,238,248); trechos de pensamento em itálico (150,160,182). Nuvem: retângulo de raio 16 mais bolhas em volta (raio ~9,5 ± 2,5) e folga 18/14; 3 bolinhas de raio 5,0 / 3,4 / 2,2 da borda da nuvem até a cabeça, cada uma com a escala de `AnimBalao.bolinha(k)`. Guardar por fala (tamanho fixo): layout das letras (caractere, é pensamento, índice, x, y), forma da nuvem e a sombra do corpo em `QPixmap`.

- [ ] **Step 1: Escrever os testes que falham** em `tests/test_janela.py`

Atualizar `test_janela_nao_muda_de_tamanho_com_balao` e `test_balao_tamanho_fixo_durante_a_fala` para `Balao(trechos, pensa, id, completo)`; no segundo, trocar `adjusted(10, 10, -10, -10)` por `adjusted(MARGEM, MARGEM, -MARGEM, -MARGEM)`. Novos:

```python
def _fala(b, texto, blip, tela=TELA, n=None, ident=1, quadros=1):
    completo = [(texto, False)]
    vis = [(texto[:n], False)] if n is not None else completo
    for _ in range(quadros):
        b.mostrar(Balao(vis, False, ident, completo), blip, tela)

def test_balao_aparece_pintado():
    b = JanelaBalao(); _fala(b, "Quarenta abas abertas.", QRect(900, 950, 54, 44), quadros=30)
    assert _pintados(b) > 60

def test_esconder_anima_a_saida():
    b = JanelaBalao(); _fala(b, "Oi.", QRect(900, 950, 54, 44), quadros=30)
    b.esconder(1 / 60, ja=False)
    assert b.isVisible() and b.saindo
    for _ in range(20):
        b.esconder(1 / 60, ja=False)
    assert not b.isVisible() and not b.saindo

def test_tela_cheia_esconde_na_hora():
    b = JanelaBalao(); _fala(b, "Oi.", QRect(900, 950, 54, 44), quadros=30)
    b.esconder(1 / 60, ja=True)
    assert not b.isVisible()

def test_balao_troca_de_lado_sem_sair_da_tela():
    tela = QRect(0, 0, 800, 600)
    b = JanelaBalao(); _fala(b, "Vista boa daqui.\nSua janela é minha agora.", QRect(380, 300, 54, 44), tela, quadros=40)
    for y in range(300, -1, -10):                       # sobe até o topo: o balão vai para baixo
        _fala(b, "Vista boa daqui.\nSua janela é minha agora.", QRect(380, y, 54, 44), tela, quadros=2)
        assert tela.contains(b.caixa.toAlignedRect())
    _fala(b, "Vista boa daqui.\nSua janela é minha agora.", QRect(380, 0, 54, 44), tela, quadros=60)
    assert b.caixa.top() > 44

def test_linha_mista_cabe_na_caixa():
    from blip_desktop.balao import LARGURA_MAX
    b = JanelaBalao()
    completo = [("Não tenho emoções.\n", False), ("...foi bom, foi muito bom, foi bom demais.", True)]
    b.mostrar(Balao(completo, False, 1, completo), QRect(900, 950, 54, 44), TELA)
    assert b.caixa.width() <= LARGURA_MAX + 2 * 12 + 1
    for ln in b._linhas:
        assert b._medir_linha(ln) <= LARGURA_MAX

def test_intervalo_do_relogio():
    from blip_desktop import app as A
    assert A.intervalo_relogio(False, True, False) == A.REPOUSO_MS
    assert A.intervalo_relogio(False, True, True) == A.QUADRO_MS       # saída do balão a 60 q/s
    assert A.intervalo_relogio(False, False, False) == A.QUADRO_MS
    assert A.intervalo_relogio(True, True, True) == A.ESCONDIDO_MS
```

(`_medir_linha(ln: list[Letra]) -> float` é o medidor que a janela passa para `quebrar`.)

- [ ] **Step 2: Rodar e ver falhar**

Run: `python -m pytest tests/test_janela.py -q`
Expected: FAIL (`Balao` ainda pede `opacidade`; `esconder` não aceita `ja`; falta `intervalo_relogio`)

- [ ] **Step 3: Tirar `opacidade` de `Balao` e de `Locutor`**

`comportamento.py`: campo sai da dataclass e da chamada em `_saida`. `fala.py`: saem `FADE_S`, `_desde` e `opacidade()`. Quem entra e sai agora é a janela.

- [ ] **Step 4: Reescrever `blip_desktop/balao.py`** com a aparência acima e o `AnimBalao`

Fala nova (`id` mudou, inclusive durante a saída): mede, monta o cache da fala, redimensiona para caixa + 2·`MARGEM` e chama `comecar(alvo)`. Cada `mostrar`: alvo = `posicao_balao(...)`, `passo(dt, alvo, letras visíveis)`; janela em `floor(pos) − MARGEM` e a parte fracionária vira `translate` no desenho (sem degrau de 1 px). Escala e opacidade do `AnimBalao` aplicadas em volta da ponta do bico (nuvem: em volta do centro da borda voltada para a cabeça). Quando o lado do alvo em relação à cabeça (`lado(alvo, cabeça)`) muda de um quadro para o outro, chamar `deslizar()` antes do `passo`. O bico e as bolinhas usam `lado(caixa atual, cabeça)` a cada quadro. Letras: as que já têm alfa 1 saem em trechos (um `drawText` por trecho contíguo de mesma fonte); só as que ainda estão entrando são desenhadas uma a uma com alfa e `dy`. `esconder(dt, ja)`: `ja` → esconde já e zera; senão `sair()` na primeira chamada, `passo(dt, None, n)` e esconde quando `acabou`.

- [ ] **Step 5: `app.py`**

`intervalo_relogio(...)` com a regra de hoje mais a saída do balão (tela cheia vence tudo); `Motor.quadro` chama `self._balao.esconder(dt, ja=s.escondido)` no lugar de `esconder()` e usa `intervalo_relogio(s.escondido and comp.tela_cheia, s.repouso, self._balao.saindo)`.

- [ ] **Step 6: Rodar e ver passar**

Run: `python -m pytest tests -q`
Expected: tudo passa

- [ ] **Step 7: Folha do balão e custo**

`ferramentas/folha.py balao SAIDA.png`: em cima papel de parede escuro, embaixo janela clara; o Blip real com fala em cima, fala com trecho de pensamento, nuvem de pensamento, balão embaixo (Blip no topo) e ao lado (Blip no canto); mais duas tiras de 6 quadros: a entrada (0, 0,03, 0,06, 0,1, 0,2, 0,4 s) e a saída. Gerar e olhar:

Run: `python ferramentas/folha.py balao SAIDA.png`
Expected: igual à prévia A (degradê, borda suave, sombra, bico curvo apontando para a cabeça), texto sem cortar, nada fora da janela do balão.

Medir com o script do scratchpad `custo_balao.py` (mesma chamada de antes, ajustada para o `Balao` sem `opacidade`).
Expected: ≤ 0,6 ms/quadro na fala e no pensamento.

No `LEIA-ME.md`, a lista "Folhas de conferência" ganha `... balao SAIDA.png` (o balão em todas as posições, entrada e saída).

- [ ] **Step 8: Commit**

```bash
git add blip_desktop/balao.py blip_desktop/app.py blip_desktop/comportamento.py blip_desktop/fala.py ferramentas/folha.py LEIA-ME.md tests/test_janela.py
git commit -m "feat: balão no estilo visor, com entrada, letras, seguir e saída fluidos"
```

---

### Task 3: Um banco de falas só de PC

**Files:**
- Modify: `blip_desktop/falas.py` (sai tudo do aparelho)
- Modify: `falas_desktop.md` (todas as falas)
- Delete: `blip_banco_de_falas.md`
- Modify: `blip_desktop/app.py` (`main`), `blip_desktop/comportamento.py:813-816` (abertura), `ferramentas/folha.py:115-118`, `LEIA-ME.md` (seção Falas)
- Test: `tests/test_falas.py`, `tests/test_cenas.py:10-21`, `tests/test_comportamento.py:12-13,280-288`

**Interfaces:**
- Produces: `carregar_falas(caminho: str | None) -> list[Fala]` (devolve `FALAS_EMBUTIDAS` se o arquivo falta ou não tem fala); ids `"{gatilho}-{n}"`. Saem `carregar_banco_aparelho`, `carregar_banco_desktop`, `BLOQUEADAS`, `_gatilho`, `_TRAVESSURAS`, `_ID_CAB`, `_ID_NEGRITO`.
- Formato de `falas_desktop.md`: `## gatilho` + blocos ```` ```text ````; um subtítulo `### RARA` ou `### ÚNICA` (ou `### COMUM`) vale para os blocos seguintes até o próximo `###`/`##`; `insistente` na ordem da escalada.

- [ ] **Step 1: Escrever os testes que falham** em `tests/test_falas.py`

Trocar a fixture do aparelho por `falas = carregar_falas(FALAS)` (com `FALAS = .../falas_desktop.md`) e substituir `test_banco_real_tem_gatilhos`, `test_bloqueadas_ficam_fora`, `test_banco_desktop_real`, `test_arquivo_faltando_usa_embutidas` por:

```python
PALAVRAS_DE_APARELHO = ("bateria", "bolso", "aparelh", "módulo", "apert", "liguei", "back")

def test_nenhuma_fala_de_aparelho(falas):
    for f in falas:
        for p in PALAVRAS_DE_APARELHO:
            assert p not in f.texto.lower(), (p, f.texto)

def test_todo_gatilho_do_codigo_tem_fala(falas):
    fonte = "".join(open(c, encoding="utf-8").read() for c in glob.glob(os.path.join(RAIZ, "blip_desktop", "*.py")))
    usados = set(re.findall(r'(?:dizer|em_ordem|tem)\("(\w+)"', fonte))
    for args in re.findall(r'_talvez_falar\(\w+, ([^\n]+?), \w+\)', fonte):
        usados |= set(re.findall(r'"(\w+)"', args))       # pega os dois de "a" if x else "b"
    assert {"papo", "abrir", "insistente"} <= usados     # o Task 4 acrescenta "noite"
    for g in usados:
        assert por(falas, g), g

def test_quantidades(falas):
    assert len(por(falas, "papo")) >= 30
    assert len(por(falas, "pensamento")) >= 12
    assert len(por(falas, "abrir")) >= 5 and len(por(falas, "noite")) >= 3
    assert len(por(falas, "sonho")) >= 3 and len(por(falas, "carinho")) == 3
    ins = por(falas, "insistente")
    assert len(ins) == 4 and ins[0].texto.startswith("Já ouvi.")
    assert "[hal]" in por(falas, "hal")[0].texto

def test_raridade_pelo_subtitulo(tmp_path):
    md = tmp_path / "f.md"
    md.write_text("## papo\n\n```text\na\n```\n\n### RARA\n\n```text\nb\n```\n\n## oi\n\n```text\nc\n```\n", encoding="utf-8")
    assert [(f.id, f.raridade) for f in carregar_falas(str(md))] == [("papo-1", "COMUM"), ("papo-2", "RARA"), ("oi-1", "COMUM")]

def test_bloco_sem_fechar_nao_derruba(tmp_path):
    md = tmp_path / "f.md"
    md.write_text("## papo\n\n```text\nOi.\n\n## dormir\n", encoding="utf-8")
    assert carregar_falas(str(md))                       # abre; a fala sai torta, nada quebra

def test_arquivo_faltando_usa_embutidas():
    assert carregar_falas(os.path.join(RAIZ, "nao_existe.md")) == list(FALAS_EMBUTIDAS)
```

Mantém `test_texto_mantem_marcacoes` (com a fixture nova) e os testes do `Banco`. Em `test_cenas.py` a fixture vira `carregar_falas(os.path.join(RAIZ, "falas_desktop.md"))`. Em `test_comportamento.py`, `"oi"` sai de `GATILHOS` e `test_abrir_sobe_e_diz_oi` passa a exigir `gatilho == "abrir"` (renomear para `test_abrir_sobe_e_diz_ola`).

- [ ] **Step 2: Rodar e ver falhar**

Run: `python -m pytest tests/test_falas.py tests/test_cenas.py tests/test_comportamento.py -q`
Expected: FAIL (`ImportError: carregar_falas`)

- [ ] **Step 3: `falas.py`, `app.py`, abertura e `folha.py`**

`carregar_falas` usa `_blocos` como hoje; gatilho = primeira palavra do `##`, raridade = a do último `###` da seção. Abertura (`comportamento.py`, motivo `"abrir"`): `self.dizer("abrir")`. `app.main` e `folha.cena` carregam só `falas_desktop.md`. `git rm blip_banco_de_falas.md`.

- [ ] **Step 4: Escrever `falas_desktop.md`**

Cabeçalho: formato, raridade por `###`, e uma tabela "gatilho → quando ele diz" com todos os gatilhos. Seções novas na frente das que já existem: `abrir` (as 3 de hoje + OI-01 e OI-02 do aparelho + 2 novas), `papo`, `pensamento`, `sonho`, `acordou`, `noite`, `carinho`, `insistente`, `easter`, `hal`; `glitch` e `falso_erro` recebem TRV-PIX-01 e TRV-ERR-01. Triagem do banco do aparelho (texto tirado de `git show HEAD:blip_banco_de_falas.md`, marcações mantidas):
- **Saem:** PAPO-03, PAPO-07, HUM-06, SONHO "um botão a mais", SONHO "bateria infinita", OI-03, OI-04, e "Livro bom. Não tem botão em lugar nenhum." (troca por uma de livro sem botão).
- **Viram versão de PC:** PAPO-13 ("programinha"), POP-05 (clipe de papel com "Parece que você está escrevendo uma carta."), HUM-02 ("clicar em nada"), SONO-05 (sonhou que era robô de verdade; acordou com o mouse), PENSA-01 (pixel no lugar de bateria), PENSA-06 ("clicar em algo sozinho"), PENSA-10 ("ele mexe no mouse"), INS-2 (sobre cliques, mantendo o 2º lugar da escalada).
- **Ficam:** PAPO-01/02/04/05/06/08/09/10/11/12, POP-01/02/04/06/07/08/09/12, HUM-01/05, CARINHO 1–3, INS-1/3/4, EASTER, SONO-03/04, PENSA-02/03/04/05/08/09, TRV-HAL-01. RARA continua RARA (PAPO-12, PAPO-13, POP-07, POP-12, SONO-04, SONO-05).
- **`noite`:** HUM-07, OI-05 e 2 novas.
- **Novas (~20):** papo e pensamento sobre a vida no PC: abas abertas, lixeira, atualização do Windows, Ctrl+Z, papel de parede, ícones, barra de tarefas, arquivo não salvo, notificações, "desliga e liga de novo"; 2–3 sonhos de PC. Na voz das Global Constraints.

- [ ] **Step 5: Rodar e ver passar**

Run: `python -m pytest tests -q`
Expected: tudo passa

- [ ] **Step 6: LEIA-ME e commit**

Seção Falas do `LEIA-ME.md`: um arquivo só, editável, formato curto e onde está a tabela de gatilhos; sai a linha do banco do aparelho.

```bash
git add -A blip_desktop/falas.py blip_desktop/app.py blip_desktop/comportamento.py ferramentas/folha.py falas_desktop.md blip_banco_de_falas.md LEIA-ME.md tests/test_falas.py tests/test_cenas.py tests/test_comportamento.py
git commit -m "feat: falas só de PC num arquivo; sai o banco do aparelho"
```

---

### Task 4: Falas da noite

**Files:**
- Modify: `blip_desktop/comportamento.py` (`_espontanea_passo`)
- Test: `tests/test_comportamento.py`, `tests/test_falas.py`

**Interfaces:**
- Consumes: `diretor.noite(hora: int) -> bool` (22h–4h); `Comportamento.hora` (vem do `tick`).
- Produces: `NOITE_CHANCE = 0.4` e `Comportamento.gatilho_espontaneo() -> str` (`"noite"` com essa chance se é noite e o banco tem `noite`; senão `"papo"`).

- [ ] **Step 1: Escrever o teste que falha**

```python
def test_a_noite_parte_das_falas_espontaneas_e_de_noite():
    c = novo()
    c.hora = 23
    vistos = [c.gatilho_espontaneo() for _ in range(200)]
    assert 40 < vistos.count("noite") < 120 and "papo" in vistos
    c.hora = 12
    assert {c.gatilho_espontaneo() for _ in range(200)} == {"papo"}
```

(`"noite"` entra em `GATILHOS` do arquivo de teste, e em `tests/test_falas.py::test_todo_gatilho_do_codigo_tem_fala` o conjunto exigido passa a incluir `"noite"`.)

- [ ] **Step 2: Rodar e ver falhar**

Run: `python -m pytest tests/test_comportamento.py -q -k noite`
Expected: FAIL (`AttributeError: gatilho_espontaneo`)

- [ ] **Step 3: Implementar** — `_espontanea_passo` chama `self.dizer(self.gatilho_espontaneo())` no lugar de `self.dizer("papo")`; o sorteio usa `self._rng`.

- [ ] **Step 4: Rodar e ver passar**

Run: `python -m pytest tests -q`
Expected: tudo passa

- [ ] **Step 5: Commit**

```bash
git add blip_desktop/comportamento.py tests/test_comportamento.py tests/test_falas.py
git commit -m "feat: à noite ele puxa as falas de noite"
```

---

### Task 5: Conferência final

**Files:**
- Modify: `docs/superpowers/decisoes-repaginacao.md` (seção nova "Balão e falas", decisões tomadas no caminho: o quê — por quê — custo se errado)

- [ ] **Step 1:** `python -m pytest tests -q` → tudo passa.
- [ ] **Step 2:** Abrir o app (`python -m blip_desktop`), clicar na cabeça algumas vezes, arrastar e jogar, esperar um pensamento; screenshot da tela com o balão aberto. Esperado: visual da prévia A, letras entrando suaves, balão seguindo sem tremer, saída encolhendo para o bico.
- [ ] **Step 3:** Registrar as decisões e commitar.

```bash
git add docs/superpowers/decisoes-repaginacao.md
git commit -m "docs: decisões do balão e das falas"
```
