# Instalador e atualização automática — plano de implementação

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Um `BlipSetup.exe` que instala sem administrador e um Blip que se atualiza sozinho pelo GitHub Releases, numa cena (olhos em rodinha, subida de hélice pelo topo, volta na caixa).

**Architecture:** Lógica pura e testável em `atualizacao.py` (versões, release, download, agenda) rodando numa thread; o `Comportamento` recebe o estado e roda a cena `Evento.ATUALIZAR`; o `app.py` liga as duas pontas e, quando a cena pede, roda o instalador Inno Setup em modo silencioso e fecha. `publicar.py` gera e publica.

**Tech Stack:** Python 3 + PySide6, `urllib`/`hashlib`/`threading`/`winreg`/`ctypes` da biblioteca padrão, PyInstaller (já usado), Inno Setup 6, `gh` CLI, pytest.

**Spec:** `docs/superpowers/specs/2026-12-04-instalador-e-atualizacao-design.md`

## Global Constraints

- Versão: `blip_desktop/__init__.py` → `__version__ = "1.0.0"`, única fonte; tags `vX.Y.Z`.
- Repositório: `danss0611-tech/blip-desktop`; API `https://api.github.com/repos/danss0611-tech/blip-desktop/releases/latest`.
- Asset: `BlipSetup-X.Y.Z.exe`; corpo do release tem uma linha `sha256: <hex minúsculo>`.
- Primeira procura 60 s depois de abrir, depois a cada 4 h (14400 s). Timeout de rede 10 s. `User-Agent: BlipDesktop/<versão>`.
- Download em `%TEMP%\BlipUpdate\`.
- Instalação silenciosa: `BlipSetup-X.Y.Z.exe /VERYSILENT /SUPPRESSMSGBOXES /NORESTART /SP-`.
- Instala em `{localappdata}\Programs\Blip`, `PrivilegesRequired=lowest`, português.
- Abrir com o Windows: valor `Blip` em `HKCU\Software\Microsoft\Windows\CurrentVersion\Run` = `"<pasta>\Blip.exe"`.
- Mutex de instância única: `BlipDesktop` (só com `sys.frozen`).
- Rodando pelo Python (sem `sys.frozen`): não procura atualização, não cria mutex, sem item "Abrir com o Windows".
- Erros de rede/release nunca viram fala de erro técnico nem exceção visível.
- Lógica sem Qt fora das janelas; TDD; testes com `python -m pytest tests -q`.
- Falas na voz do `falas_desktop.md` (seco, curto, nunca cruel; mora no PC).

## Review Focus

1. **Sem internet / GitHub bloqueado / JSON estranho / release sem asset ou sem sha** → `procurar` devolve `None`, nada acontece. (Task 1)
2. **Download interrompido ou hash diferente** → arquivo apagado, estado `falhou`, cena volta ao normal com `atualizacao_falhou`, sem tentar de novo antes de 4 h. (Tasks 2 e 5)
3. **Atualização encontrada em tela cheia, sendo arrastado ou dormindo** → a cena só começa quando sai da tela cheia / soltam ele / depois de acordar. (Task 5)
4. **Clique, botão direito e diretor durante a cena** → não cancelam nem começam outra coisa. (Task 5)
5. **Instalador falhou (versão nova não bate)** → na abertura seguinte, `atualizacao_falhou` depois da caixa e `atualizando_para` é limpo; nunca fica dizendo `atualizou` em toda abertura. (Task 5)

---

### Task 1: Versão, comparação e leitura do release

**Files:**
- Modify: `blip_desktop/__init__.py`
- Create: `blip_desktop/atualizacao.py`
- Test: `tests/test_atualizacao.py`

**Interfaces:**
- Produces:
  - `blip_desktop.__version__: str`
  - `versao_tupla(texto: str) -> tuple[int, int, int] | None` (aceita `"1.2.3"` e `"v1.2.3"`; qualquer outra coisa → `None`)
  - `@dataclass(frozen=True) class Release: versao: str; url: str; tamanho: int; sha256: str`
  - `ler_release(dados: object, atual: str) -> Release | None`
  - `procurar(atual: str, abrir=urllib.request.urlopen) -> Release | None` (faz o GET; qualquer exceção → `None`)
  - constantes `URL_RELEASE`, `TIMEOUT_S = 10`

- [ ] **Step 1: Write the failing tests**

```python
def test_versao_tupla():
    assert versao_tupla("1.2.3") == (1, 2, 3)
    assert versao_tupla("v10.0.1") == (10, 0, 1)
    for ruim in ("", "1.2", "1.2.3-beta", "x.y.z", None, 3):
        assert versao_tupla(ruim) is None

def _json(tag="v1.1.0", body="Coisas.\n\nsha256: " + "ab" * 32, assets=None):
    if assets is None:
        assets = [{"name": "BlipSetup-1.1.0.exe", "browser_download_url": "https://x/BlipSetup-1.1.0.exe", "size": 123}]
    return {"tag_name": tag, "body": body, "assets": assets}

def test_ler_release_nova():
    r = ler_release(_json(), "1.0.0")
    assert r == Release("1.1.0", "https://x/BlipSetup-1.1.0.exe", 123, "ab" * 32)

def test_ler_release_nao_maior_ou_incompleta():
    assert ler_release(_json(tag="v1.0.0"), "1.0.0") is None
    assert ler_release(_json(tag="v0.9.0"), "1.0.0") is None
    assert ler_release(_json(body="sem hash"), "1.0.0") is None
    assert ler_release(_json(assets=[]), "1.0.0") is None
    assert ler_release(_json(tag="banana"), "1.0.0") is None
    assert ler_release([], "1.0.0") is None

def test_procurar_engole_erros():
    def explode(*a, **k): raise OSError("sem rede")
    assert procurar("1.0.0", abrir=explode) is None

def test_procurar_manda_user_agent_e_le_json():
    visto = {}
    def falso(req, timeout):
        visto["ua"], visto["t"] = req.get_header("User-agent"), timeout
        return io.BytesIO(json.dumps(_json()).encode())
    assert procurar("1.0.0", abrir=falso).versao == "1.1.0"
    assert visto == {"ua": "BlipDesktop/1.0.0", "t": 10}
```

- [ ] **Step 2: Run** `python -m pytest tests/test_atualizacao.py -q` — Expected: FAIL (módulo não existe).
- [ ] **Step 3: Implement** `__version__ = "1.0.0"` e as funções acima. Asset escolhido: nome casa `BlipSetup-*.exe`; sha por regex `^sha256:\s*([0-9a-f]{64})\s*$` (multiline, case-insensitive, guardado minúsculo). `ler_release` nunca levanta exceção. O objeto que `abrir` devolve pode ser usado com `with` ou não (o `BytesIO` dos testes aceita os dois).
- [ ] **Step 4: Run** the same command — Expected: PASS.
- [ ] **Step 5: Commit** `feat: versao do Blip e leitura do release no GitHub`

---

### Task 2: Download conferido e o Atualizador (thread + agenda)

**Files:**
- Modify: `blip_desktop/atualizacao.py`
- Test: `tests/test_atualizacao.py`

**Interfaces:**
- Consumes: `Release`, `procurar` (Task 1).
- Produces:
  - `baixar(rel: Release, pasta: str, abrir=urllib.request.urlopen, progresso=lambda f: None) -> str | None` — grava `pasta/BlipSetup-<versao>.exe`, em pedaços de 64 KiB; confere tamanho e SHA-256; errado ou exceção → apaga o arquivo e devolve `None`.
  - `class Atualizador:` `__init__(self, atual: str, pasta: str, procurar=procurar, baixar=baixar, iniciar_thread=True)`; `tick(self, agora: float) -> None` (chamado pelo app a cada quadro com o relógio monotônico em s; decide quando procurar); `procurar_agora(self) -> None` (manual, da bandeja); `fase: str` em `"ociosa" | "procurando" | "baixando" | "pronto" | "falhou" | "nada"`; `fracao: float`; `versao: str | None`; `caminho: str | None`; `consumir_fim(self) -> str | None` (devolve uma vez `"falhou"` ou `"nada"` e volta a `"ociosa"`, para a cena/bandeja reagirem).
  - constantes `PRIMEIRA_S = 60.0`, `INTERVALO_S = 14400.0`.
- Regras: procura automática em `agora >= inicio + 60` e depois a cada 4 h a partir da última procura; nunca procura com fase `procurando`/`baixando`/`pronto`. Achou → já baixa (fase `baixando`). `nada` só é produzido quando a procura foi manual (`procurar_agora`); procura automática sem novidade volta a `ociosa` em silêncio. Com `iniciar_thread=False` o trabalho roda na hora, no mesmo fio (para os testes).

- [ ] **Step 1: Write the failing tests**

```python
def test_baixar_confere_hash(tmp_path):
    dados = b"x" * 200_000
    rel = Release("1.1.0", "u", len(dados), hashlib.sha256(dados).hexdigest())
    fr = []
    cam = baixar(rel, str(tmp_path), abrir=lambda req, timeout: io.BytesIO(dados), progresso=fr.append)
    assert cam == str(tmp_path / "BlipSetup-1.1.0.exe") and open(cam, "rb").read() == dados
    assert fr[-1] == 1.0

def test_baixar_hash_errado_apaga(tmp_path):
    rel = Release("1.1.0", "u", 3, "00" * 32)
    assert baixar(rel, str(tmp_path), abrir=lambda req, timeout: io.BytesIO(b"abc")) is None
    assert not list(tmp_path.iterdir())

def test_agenda_60s_e_4h():
    chamadas = []
    a = Atualizador("1.0.0", "p", procurar=lambda v: chamadas.append(v) or None, iniciar_thread=False)
    a.tick(0.0); a.tick(59.0)
    assert chamadas == []
    a.tick(60.0); a.tick(61.0)
    assert len(chamadas) == 1
    a.tick(60.0 + 14399); assert len(chamadas) == 1
    a.tick(60.0 + 14400); assert len(chamadas) == 2

def test_achou_baixa_e_fica_pronto():
    rel = Release("1.1.0", "u", 1, "x")
    a = Atualizador("1.0.0", "p", procurar=lambda v: rel, baixar=lambda r, p, progresso: "p/s.exe", iniciar_thread=False)
    a.tick(0.0); a.tick(60.0)
    assert (a.fase, a.versao, a.caminho) == ("pronto", "1.1.0", "p/s.exe")
    a.tick(60.0 + 14400)                      # pronto: não procura de novo
    assert a.fase == "pronto"

def test_falha_no_download():
    a = Atualizador("1.0.0", "p", procurar=lambda v: Release("1.1.0", "u", 1, "x"),
                    baixar=lambda r, p, progresso: None, iniciar_thread=False)
    a.tick(0.0); a.tick(60.0)
    assert a.consumir_fim() == "falhou" and a.fase == "ociosa" and a.consumir_fim() is None

def test_nada_so_na_procura_manual():
    a = Atualizador("1.0.0", "p", procurar=lambda v: None, iniciar_thread=False)
    a.tick(0.0); a.tick(60.0)
    assert a.consumir_fim() is None
    a.procurar_agora()
    assert a.consumir_fim() == "nada"
```

- [ ] **Step 2: Run** `python -m pytest tests/test_atualizacao.py -q` — Expected: FAIL.
- [ ] **Step 3: Implement.** Thread `daemon=True` por procura; `fase`/`fracao` escritos só pela thread e lidos pelo app (strings e floats: sem lock além de um `threading.Lock` em `consumir_fim`). `baixar` cria a pasta com `os.makedirs(..., exist_ok=True)`.
- [ ] **Step 4: Run** — Expected: PASS.
- [ ] **Step 5: Commit** `feat: download conferido e agenda da atualizacao`

---

### Task 3: Olhos em rodinha de carregamento

**Files:**
- Modify: `blip_desktop/rosto.py` (`Humor`, `Forma`, `Olho`, `rosto_do_humor`, `humor_vivo`), `blip_desktop/corpo.py:183` (`_olho`), `blip_desktop/reacoes.py` (`_TABELA`), cabeçalho de caras do `falas_desktop.md`
- Test: `tests/test_rosto.py`, `tests/test_corpo.py`

**Interfaces:**
- Produces: `Humor.CARREGANDO`, `Forma.CARREGANDO`, campo `Olho.giro: float = 0.0` (radianos; **não** entra em `OLHO_CAMPOS`, não é interpolado), cara `"carregando"` → `Reacao(H.CARREGANDO, None, 2.0)`.
- Regras: `rosto_do_humor(H.CARREGANDO)` → os dois olhos `forma=Forma.CARREGANDO`, `w=h=3.6`. `humor_vivo(H.CARREGANDO, t, r)` → `giro = t * 2π * 1.2` nos dois olhos (mesmo ângulo). Desenho: arco de 270° com caneta da cor do olho, espessura ~0,7 da unidade de olho, raio ~metade de `w`, começando em `giro`. O humor não pisca (fora de `PODE_PISCAR`).

- [ ] **Step 1: Write the failing tests**

```python
def test_carregando_rodinha():
    r = rosto_do_humor(Humor.CARREGANDO)
    assert all(o.forma == Forma.CARREGANDO for o in r.olhos)
    humor_vivo(Humor.CARREGANDO, 0.25, r)
    assert r.olhos[0].giro == r.olhos[1].giro == pytest.approx(0.25 * 2 * math.pi * 1.2)
    assert Humor.CARREGANDO not in PODE_PISCAR

def test_cara_carregando():
    assert reacao("carregando").humor == Humor.CARREGANDO      # use o acesso público que reacoes já expõe
```

Em `tests/test_corpo.py`: desenhar um quadro com o humor `CARREGANDO` numa `QImage` não levanta exceção e pinta pixels da cor do olho no visor (siga o padrão dos testes de desenho que já existem lá).

- [ ] **Step 2: Run** `python -m pytest tests/test_rosto.py tests/test_corpo.py -q` — Expected: FAIL.
- [ ] **Step 3: Implement** (inclua `carregando` na lista de caras do topo do `falas_desktop.md`).
- [ ] **Step 4: Run** `python -m pytest tests -q` — Expected: PASS (a suíte toda; a tabela de caras tem testes).
- [ ] **Step 5: Commit** `feat: olhos em rodinha de carregamento`

---

### Task 4: Sair voando pelo topo da tela

**Files:**
- Modify: `blip_desktop/mundo.py`
- Test: `tests/test_mundo.py`

**Interfaces:**
- Produces: `Mundo.subir_e_sair(self) -> None` — liga a hélice (`estado = "helice"`, voo livre) com alvo `(self.x, self.area[1] - 2 * self.lado)`, sem o limite que `voar_para` aplica; ao alcançar o alvo emite o evento `("saiu_topo", 0.0)` e fica parado lá (não pousa, não volta). `Mundo.fora_do_topo -> bool` (property: a base do Blip está acima de `area[1]`). Funciona a partir de `"chao"` ou `"janela"`.

- [ ] **Step 1: Write the failing test**

```python
def test_subir_e_sair_pelo_topo():
    m = Mundo((0, 0, 1920, 1040), 64)            # use o construtor/fixture dos testes existentes
    m.subir_e_sair()
    eventos = []
    for _ in range(60 * 20):
        eventos += m.passo(1 / 60)
        if ("saiu_topo", 0.0) in eventos:
            break
    assert ("saiu_topo", 0.0) in eventos and m.fora_do_topo
    assert m.estado == "helice" and ("pousou", 0.0) not in eventos
```

- [ ] **Step 2: Run** `python -m pytest tests/test_mundo.py -q` — Expected: FAIL.
- [ ] **Step 3: Implement** com um sinalizador `_sair_topo` lido em `_passo_voo`: com ele ligado, ao chegar emite `saiu_topo` em vez da lógica de pouso; `parar`/`agarrar` limpam o sinalizador.
- [ ] **Step 4: Run** — Expected: PASS.
- [ ] **Step 5: Commit** `feat: o Blip sabe sair voando pelo topo da tela`

---

### Task 5: A cena da atualização, as falas e a volta

**Files:**
- Modify: `blip_desktop/diretor.py` (`Evento.ATUALIZAR`, fora do catálogo), `blip_desktop/cenas.py` (cena), `blip_desktop/comportamento.py`, `blip_desktop/config.py` (`atualizando_para`), `falas_desktop.md`
- Test: `tests/test_cenas.py` (ou `tests/test_atualizar_cena.py` novo, com o `ator()` de `test_cenas.py`), `tests/test_config.py`, `tests/test_falas.py` se houver checagem de gatilhos

**Interfaces:**
- Consumes: `Humor.CARREGANDO`/cara `carregando` (Task 3), `Mundo.subir_e_sair`/`fora_do_topo`/evento `saiu_topo` (Task 4).
- Produces (o app usa na Task 7):
  - `Comportamento.definir_atualizacao(self, fase: str, versao: str | None = None) -> None` — fases do `Atualizador`: `"baixando"`, `"pronto"`, `"falhou"`, `"ociosa"`.
  - `Comportamento.pedido_instalar: bool` — vira `True` quando a cena terminou de sair pelo topo.
  - `Comportamento.atualizando: bool` (property: cena ATUALIZAR ativa ou pendente).
  - `Comportamento.anunciar_versao(self, nova: str | None, falhou: bool) -> None` — chamado pelo app antes do primeiro tick: na saída da caixa diz `atualizou` (se `nova`) ou `atualizacao_falhou` (se `falhou`) no lugar de `caixa`/`abrir`.
  - `Comportamento.dizer_nada_novo(self) -> None` — fala `atualizacao_nada` (bandeja).
  - `Config.atualizando_para: str = ""` (lido como string; outro tipo → `""`).
- Falas novas (gatilhos, cada um com ≥ 3 blocos, e linhas na tabela do topo): `atualizacao_achou` (inclui "Achei uma atualização.| Espera um pouco."), `atualizando` (inclui "Atualizando...| Calma aí."), `atualizacao_saindo`, `atualizacao_subindo` (comenta a subida: "Vou ali trocar de versão.| Não mexe em nada.", "Se eu não voltar,| a culpa é do Windows."), `atualizou`, `atualizacao_falhou`, `atualizacao_nada`.
- Comportamento da cena:
  1. `definir_atualizacao("baixando")` marca pendente. Começa assim que: não está em tela cheia/escondido, não está sendo arrastado, `caixa is None`, não dormindo (se dormindo: acorda como num clique, sem a fala `acordou`). Se outra cena está ativa, `diretora.cancelar("atualizar")` e começa.
  2. `expressao("carregando")` mantida enquanto baixa (renovada antes de expirar), fala `atualizacao_achou`; depois `atualizando` a cada 6–9 s (sorteado) depois que a anterior terminou.
  3. Fase `"pronto"`: espera a fala atual terminar, fala `atualizacao_saindo`, espera terminar, `mundo.subir_e_sair()`, fala `atualizacao_subindo` ao decolar (e mais uma se ainda faltar > 2 s de subida). Evento `saiu_topo` → `pedido_instalar = True` (a cena fica parada esperando o app fechar).
  4. Fase `"falhou"`: rosto volta (`expressao("volta")`), fala `atualizacao_falhou`, cena termina.
  5. Enquanto `atualizando`: `apertar` não cancela nem conta clique (vira só um `pulo` leve, sem `papo`), `menu_aberto`/abrir inventário recusado, diretor/ocasiões/espontâneas não rodam, `chamar()` ignorado. Arrastar é permitido **só antes da decolagem** (a cena espera soltar).
  6. Silenciado: tudo igual, `dizer` já não mostra balão — as esperas de fala não podem travar (use `ate_parar_de_falar` só se `dizer` devolveu `True`).
- Esperas: nenhuma `Espera` passa de 12 s; o laço da cena repete `segundos(...)`.

- [ ] **Step 1: Write the failing tests** (cada um com o `ator(falas)` de `test_cenas.py` e `rodar`)

```python
def test_atualizacao_sequencia_completa(falas):
    c = ator(falas)
    c.definir_atualizacao("baixando", "1.1.0")
    rodar(c, 0.2)
    assert c.diretora.ativa == Evento.ATUALIZAR and c.animador.humor_alvo == Humor.CARREGANDO   # use o acesso real ao humor atual
    rodar(c, 20)
    assert not c.pedido_instalar
    c.definir_atualizacao("pronto", "1.1.0")
    for _ in range(round(30 / DT)):
        c.tick(DT, None)
        if c.pedido_instalar:
            break
    assert c.pedido_instalar and c.mundo.fora_do_topo

def test_clique_nao_cancela(falas):
    c = ator(falas); c.definir_atualizacao("baixando", "1.1.0"); rodar(c, 0.5)
    gx, gy = centro_da_cabeca(c)                   # helper a partir de c.cabeca
    c.apertar(gx, gy); c.soltar_botao(gx, gy); rodar(c, 0.5)
    assert c.diretora.ativa == Evento.ATUALIZAR

def test_espera_tela_cheia(falas):
    c = ator(falas); esconder_em_tela_cheia(c)    # mesmo jeito que os testes de tela cheia já fazem
    c.definir_atualizacao("baixando", "1.1.0"); rodar(c, 2)
    assert c.diretora.ativa != Evento.ATUALIZAR
    sair_da_tela_cheia(c); rodar(c, 3)
    assert c.diretora.ativa == Evento.ATUALIZAR

def test_falha_volta_ao_normal(falas):
    c = ator(falas); c.definir_atualizacao("baixando", "1.1.0"); rodar(c, 1)
    c.definir_atualizacao("falhou"); rodar(c, 8)
    assert c.diretora.ativa is None and not c.pedido_instalar

def test_silenciado_ainda_sai(falas):
    c = ator(falas); c.silenciar(True)
    c.definir_atualizacao("baixando", "1.1.0"); rodar(c, 1); c.definir_atualizacao("pronto", "1.1.0")
    rodar(c, 30)
    assert c.pedido_instalar

def test_volta_atualizado_e_falhou(falas):
    for args, gatilho in ((("1.1.0", False), "atualizou"), ((None, True), "atualizacao_falhou")):
        c = Comportamento((0, 0, 1920, 1040), 64, Banco(falas, random.Random(1)), random.Random(1))
        c.abrir_caixa(); c.anunciar_versao(*args)
        ditos = espiar_gatilhos(c)                 # embrulha c.dizer e guarda os gatilhos
        rodar(c, 10)
        assert gatilho in ditos and "caixa" not in ditos

def test_falas_de_atualizacao_existem(falas):
    for g in ("atualizacao_achou", "atualizando", "atualizacao_saindo", "atualizacao_subindo",
              "atualizou", "atualizacao_falhou", "atualizacao_nada"):
        assert len(falas[g]) >= 3                  # ajuste ao formato que carregar_falas devolve
```

Em `tests/test_config.py`: `atualizando_para` ida e volta, e `{"atualizando_para": 5}` → `""`.

- [ ] **Step 2: Run** `python -m pytest tests -q` — Expected: os novos FAIL, o resto PASS.
- [ ] **Step 3: Implement** (`Evento.ATUALIZAR` fora do `CATALOGO`; a cena lê o estado por um atributo do ator, `ator.fase_atualizacao`; a checagem de "pode começar" fica no `tick`, antes do diretor).
- [ ] **Step 4: Run** `python -m pytest tests -q` — Expected: PASS.
- [ ] **Step 5: Commit** `feat: cena da atualizacao com falas, subida e volta na caixa`

---

### Task 6: Abrir com o Windows (registro) e a bandeja

**Files:**
- Create: `blip_desktop/inicio_win.py`
- Modify: `blip_desktop/bandeja.py`
- Test: `tests/test_inicio_win.py`

**Interfaces:**
- Produces:
  - `inicio_win.CHAVE = r"Software\Microsoft\Windows\CurrentVersion\Run"`, `NOME = "Blip"`
  - `ligado(reg=winreg) -> bool`, `ligar(exe: str, reg=winreg) -> bool`, `desligar(reg=winreg) -> bool` — devolvem `False` em `OSError` (sem exceção). `ligar` grava `f'"{exe}"'` como `REG_SZ`.
  - `Bandeja.__init__(self, comportamento, cfg, caminho_cfg, versao: str, instalado: bool, ao_procurar=None, parent=None)`: no topo, ação desabilitada `f"Blip {versao}"`; depois de "Chamar o Blip", se `instalado`: "Abrir com o Windows" (marcável; o estado é relido de `ligado()` no `aboutToShow` do menu; marcar → `ligar(sys.executable)`, desmarcar → `desligar()`) e "Procurar atualização" (chama `ao_procurar`).

- [ ] **Step 1: Write the failing tests** com um registro falso (objeto com `HKEY_CURRENT_USER`, `KEY_SET_VALUE`, `KEY_READ`, `REG_SZ`, `OpenKey`, `SetValueEx`, `QueryValueEx`, `DeleteValue`, `CloseKey` sobre um dict):

```python
def test_ligar_desligar(reg_falso):
    assert not ligado(reg_falso)
    assert ligar(r"C:\P\Blip.exe", reg_falso) and ligado(reg_falso)
    assert reg_falso.valores["Blip"] == '"C:\\P\\Blip.exe"'
    assert desligar(reg_falso) and not ligado(reg_falso)

def test_erros_viram_false(reg_que_falha):
    assert ligar("x", reg_que_falha) is False and desligar(reg_que_falha) is False and ligado(reg_que_falha) is False
```

- [ ] **Step 2: Run** `python -m pytest tests/test_inicio_win.py -q` — Expected: FAIL.
- [ ] **Step 3: Implement** (`import winreg` protegido: fora do Windows `reg=None` e tudo devolve `False`). Ajuste a chamada da `Bandeja` em `app.main` com `versao=__version__, instalado=getattr(sys, "frozen", False)` (o `ao_procurar` é ligado na Task 7).
- [ ] **Step 4: Run** `python -m pytest tests -q` — Expected: PASS.
- [ ] **Step 5: Commit** `feat: abrir com o Windows e versao no menu da bandeja`

---

### Task 7: Ligar tudo no app (instância única, atualizador, instalar e sair)

**Files:**
- Modify: `blip_desktop/app.py`
- Test: `tests/test_app.py`

**Interfaces:**
- Consumes: `Atualizador` (Task 2), `definir_atualizacao`/`pedido_instalar`/`anunciar_versao`/`dizer_nada_novo` (Task 5), `Config.atualizando_para` (Task 5), `Bandeja(..., ao_procurar=)` (Task 6).
- Produces:
  - `instancia_unica(nome: str = "BlipDesktop") -> bool` — `ctypes.windll.kernel32.CreateMutexW(None, False, nome)`; `GetLastError() == 183` → `False`. Fora do Windows → `True`. Guarda o handle num global para não ser liberado.
  - `comando_instalar(caminho: str) -> list[str]` → `[caminho, "/VERYSILENT", "/SUPPRESSMSGBOXES", "/NORESTART", "/SP-"]`.
  - `versao_na_abertura(cfg, atual: str) -> tuple[str | None, bool]` — `(nova, falhou)`: `atualizando_para == atual` → `(atual, False)`; não vazio e diferente → `(None, True)`; vazio → `(None, False)`. O chamador limpa o campo e salva.
- Fluxo em `main()` quando `sys.frozen`: `instancia_unica()` falso → `return 0` antes de criar janelas. Cria `Atualizador(__version__, os.path.join(tempfile.gettempdir(), "BlipUpdate"))`. No `Motor.quadro`: `atualizador.tick(relógio)`; repassa `fase`/`versao` a `comp.definir_atualizacao` quando mudam; `consumir_fim()` → `"falhou"` vai para `definir_atualizacao("falhou")`, `"nada"` → `comp.dizer_nada_novo()`. `comp.pedido_instalar` → grava `cfg.atualizando_para = versao`, salva, `subprocess.Popen(comando_instalar(caminho), creationflags=DETACHED_PROCESS | CREATE_NEW_PROCESS_GROUP, close_fds=True)`, `QApplication.quit()`. Em qualquer modo: `versao_na_abertura` → `comp.anunciar_versao(...)` antes do primeiro quadro.

- [ ] **Step 1: Write the failing tests**

```python
def test_comando_instalar():
    assert comando_instalar(r"C:\T\BlipSetup-1.1.0.exe") == [r"C:\T\BlipSetup-1.1.0.exe", "/VERYSILENT", "/SUPPRESSMSGBOXES", "/NORESTART", "/SP-"]

def test_versao_na_abertura():
    assert versao_na_abertura(Config(atualizando_para="1.1.0"), "1.1.0") == ("1.1.0", False)
    assert versao_na_abertura(Config(atualizando_para="1.1.0"), "1.0.0") == (None, True)
    assert versao_na_abertura(Config(), "1.0.0") == (None, False)

@pytest.mark.skipif(sys.platform != "win32", reason="mutex do Windows")
def test_instancia_unica():
    nome = f"BlipTeste-{os.getpid()}"
    assert instancia_unica(nome) is True and instancia_unica(nome) is False
```

- [ ] **Step 2: Run** `python -m pytest tests/test_app.py -q` — Expected: FAIL.
- [ ] **Step 3: Implement.**
- [ ] **Step 4: Run** `python -m pytest tests -q` — Expected: PASS. Depois, à mão: `python -m blip_desktop` abre normal (sem procura, sem mutex).
- [ ] **Step 5: Commit** `feat: o app procura, baixa e instala a versao nova`

---

### Task 8: Instalador Inno Setup e empacotar com versão

**Files:**
- Create: `ferramentas/blip.iss`
- Modify: `ferramentas/empacotar.py` (nada de versão no PyInstaller; só garantir que `dist/Blip` saia limpo), `.gitignore` se preciso

**Interfaces:**
- Produces: `ISCC.exe /DVersao=X.Y.Z /DRaiz=<raiz do repo> ferramentas\blip.iss` → `dist\BlipSetup-X.Y.Z.exe`.
- Conteúdo pinado:
  - `[Setup]`: `AppId={{<GUID gerado uma vez, fixo>}`, `AppName=Blip`, `AppVersion={#Versao}`, `AppPublisher=Blip`, `DefaultDirName={localappdata}\Programs\Blip`, `DisableDirPage=yes`, `DisableProgramGroupPage=yes`, `PrivilegesRequired=lowest`, `OutputDir={#Raiz}\dist`, `OutputBaseFilename=BlipSetup-{#Versao}`, `SetupIconFile={#Raiz}\build\blip.ico`, `UninstallDisplayIcon={app}\Blip.exe`, `WizardStyle=modern`, `CloseApplications=no`.
  - `[Languages]`: `Name: "pt"; MessagesFile: "compiler:Languages\BrazilianPortuguese.isl"`.
  - `[Tasks]`: `Name: "iniciar"; Description: "Abrir o Blip junto com o Windows"` (marcada por padrão).
  - `[Files]`: `{#Raiz}\dist\Blip\*` → `{app}`, `recursesubdirs createallsubdirs ignoreversion`.
  - `[Icons]`: `{userprograms}\Blip` → `{app}\Blip.exe`.
  - `[Run]`: `{app}\Blip.exe`, `Description: "Abrir o Blip"`, `Flags: nowait postinstall skipifsilent`; e `{app}\Blip.exe`, `Flags: nowait; Check: WizardSilent`.
  - `[Code]`: `InitializeSetup` espera `CheckForMutexes('BlipDesktop')` ficar falso por até 30 s (laço de `Sleep(500)`); se continuar: silencioso → `Result := False`; interativo → `MsgBox` pedindo para fechar o Blip pela bandeja e tentar de novo (Repetir/Cancelar). `CurStepChanged(ssPostInstall)`: só se `not WizardSilent` — tarefa `iniciar` marcada → `RegWriteStringValue(HKCU, '<CHAVE>', 'Blip', '"' + ExpandConstant('{app}\Blip.exe') + '"')`, desmarcada → `RegDeleteValue`. `CurUninstallStepChanged(usPostUninstall)` → `RegDeleteValue`.

- [ ] **Step 1: Instalar o Inno Setup** (pedir o "pode" ao dono): `winget install --id JRSoftware.InnoSetup -e --scope user` (sem `--scope` se a opção falhar). Conferir que `ISCC.exe` existe em `%LOCALAPPDATA%\Programs\Inno Setup 6\` ou `C:\Program Files (x86)\Inno Setup 6\`.
- [ ] **Step 2: Escrever** `ferramentas/blip.iss`.
- [ ] **Step 3: Gerar** `python ferramentas/empacotar.py` e depois `ISCC.exe /DVersao=1.0.0 /DRaiz=C:\dev\blip-desktop ferramentas\blip.iss` — Expected: `dist\BlipSetup-1.0.0.exe` existe.
- [ ] **Step 4: Conferir à mão** (com o dono olhando): instalar → atalho no Iniciar, valor `Blip` no Run, Blip abre; desmarcar pela bandeja → valor some; rodar o mesmo setup com `/VERYSILENT` com o Blip aberto → espera ele fechar (feche pela bandeja dentro de 30 s) e reabre; valor do Run não volta; desinstalar → pasta e valor somem, `%APPDATA%\BlipDesktop` fica.
- [ ] **Step 5: Commit** `feat: instalador Inno Setup por usuario`

---

### Task 9: `publicar.py`, LEIA-ME e folha da cena

**Files:**
- Create: `ferramentas/publicar.py`
- Modify: `LEIA-ME.md`, `ferramentas/folha.py` (cena `ATUALIZAR`)
- Test: `tests/test_publicar.py`

**Interfaces:**
- Produces (`ferramentas/publicar.py`, testável sem rodar nada externo):
  - `trocar_versao(texto_init: str, nova: str) -> str` (troca a linha `__version__ = "..."`)
  - `notas(texto: str, sha: str) -> str` → `f"{texto}\n\nsha256: {sha}"`
  - `achar_iscc() -> str | None` (PATH, `%LOCALAPPDATA%\Programs\Inno Setup 6\ISCC.exe`, `C:\Program Files (x86)\Inno Setup 6\ISCC.exe`)
  - `main(argv)`: `publicar.py X.Y.Z "o que mudou"`. Ordem: branch atual é `main` e árvore limpa (senão sai com mensagem); `versao_tupla(nova) > versao_tupla(atual)`; grava a versão; `python -m pytest tests -q`; `empacotar.py`; ISCC; sha256 do setup; `git commit -am "release: vX.Y.Z"`; `git tag vX.Y.Z`; `git push origin main --tags`; `gh release create vX.Y.Z dist/BlipSetup-X.Y.Z.exe --title "Blip X.Y.Z" --notes <notas>`. Qualquer passo falhou → para e diz qual (se a versão já foi gravada e não commitada, desfaz com `git checkout -- blip_desktop/__init__.py`).
- `folha.py cena SAIDA.gif ATUALIZAR`: finge `definir_atualizacao("baixando")` e, depois de ~4 s, `"pronto"`, para mostrar a rodinha e a subida.
- LEIA-ME: seção **Instalar** (baixar o `BlipSetup` mais novo em `https://github.com/danss0611-tech/blip-desktop/releases/latest`; SmartScreen: "Mais informações" → "Executar assim mesmo"; atualiza sozinho; "Abrir com o Windows" na bandeja) e **Publicar uma versão** (Inno Setup uma vez; o comando). Na tabela da bandeja: versão, "Abrir com o Windows", "Procurar atualização".

- [ ] **Step 1: Write the failing tests** para `trocar_versao`, `notas` e para `main` recusando fora do `main`/árvore suja/versão não maior (injete o executor de comandos: `main(argv, rodar=subprocess.run)` com um falso).
- [ ] **Step 2: Run** `python -m pytest tests/test_publicar.py -q` — Expected: FAIL.
- [ ] **Step 3: Implement** + LEIA-ME + folha.
- [ ] **Step 4: Run** `python -m pytest tests -q` — PASS; `python ferramentas/folha.py cena ferramentas/saida/atualizar.gif ATUALIZAR` gera o gif; olhar o gif.
- [ ] **Step 5: Commit** `feat: comando de publicar versao e LEIA-ME de instalacao`

---

### Task 10: Primeira publicação (com o dono, passo a passo)

Cada item abaixo é externo ou irreversível: **pedir o "pode" do dono antes de cada um**.

- [ ] **Step 1:** Juntar `falas-personalidade` no `main` (o dono escolhe merge ou PR).
- [ ] **Step 2:** Varrer o histórico atrás de dados pessoais e segredos (`git log -p --all` procurando e-mails, tokens, caminhos com nome de usuário, chaves). Mostrar o que achou. Se houver algo, o dono decide: reescrever o histórico ou começar o repositório público com um commit só.
- [ ] **Step 3:** `gh repo create danss0611-tech/blip-desktop --public --source . --push`.
- [ ] **Step 4:** `python ferramentas/publicar.py 1.0.0 "Primeira versão com instalador."` — conferir o release no GitHub (asset e linha `sha256:`).
- [ ] **Step 5:** Teste de atualização de verdade: instalar a 1.0.0, publicar uma 1.0.1 pequena, abrir o Blip instalado e ver a cena inteira até ele voltar na caixa dizendo `atualizou`.
