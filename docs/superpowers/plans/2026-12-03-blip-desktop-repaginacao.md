# Blip Desktop — Repaginação: plano de implementação

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Trocar o Blip desktop cru por um porte fiel do motor do aparelho (molas, 27 humores, efeitos, mãos), com física, fala com marcações, diretor de eventos, adereços e interação com a tela.

**Architecture:** Tudo que decide é Python puro e testado (`mola`, `rosto`, `animacao`, `mundo`, `fala`, `falas`, `reacoes`, `diretor`, `cenas`, `aderecos`, `comportamento`). O Qt só desenha (`corpo`, `desenho_aderecos`), mostra janelas de tamanho fixo (`janela`, `balao`, `janela_adereco`) e lê o Win32 (`tela_win`). `Comportamento.tick(dt, mouse) -> Saida` é a única porta entre os dois lados.

**Tech Stack:** Python 3.12, PySide6 6.12, pytest, ctypes (Win32). Sem dependências novas.

**Spec:** `docs/superpowers/specs/2026-12-03-blip-desktop-repaginacao-design.md`. Fonte dos números: `C:\dev\Arduino\dan_device\mascote.cpp`, `mascote_regras.cpp`, `reacoes.cpp`, `diretor.cpp`, `fala.cpp`.

## Global Constraints

- Sem som; sem dependência nova; Win32 só via `ctypes`.
- Nunca mover janelas nem o cursor; nunca roubar foco (`WindowDoesNotAcceptFocus`, `WA_ShowWithoutActivating`).
- Tamanhos: Pequeno 48 · Médio 64 (padrão) · Grande 88 px. `k = lado / 64` escala velocidades, gravidade e raios.
- 60 quadros/s com dt real (`QElapsedTimer`, dt cortado em 0,1 s); 30 quadros/s em repouso.
- Coordenadas Win32 ÷ `devicePixelRatio` da tela antes de entrar no Python puro.
- Nomes de módulo em ASCII (`aderecos.py`, não `adereços/`).
- Comentários e nomes em português, como o resto do projeto.
- Rodar todos os testes: `python -m pytest tests -q` (na pasta do projeto).

## Review Focus

1. **Monitor com escala 125/150%**: a janela ativa vem em pixel físico; o Blip tem de sentar na borda certa → teste em `test_tela_win.py` com escala 1,5.
2. **Config antiga** (`{"silenciado":..,"frequencia":..}` sem campos novos ou com lixo) → carrega com padrões; teste em `test_config.py`.
3. **Tela muda no meio** (resolução, monitor desligado, barra de tarefas movida) → o Blip volta para dentro e para o chão; teste em `test_mundo.py::test_area_encolhe_traz_para_dentro`.
4. **Clicar/arrastar no meio de cena com adereço** → cena acaba, adereço some, nada fica pendurado; teste em `test_cenas.py::test_interromper_limpa_aderecos`.
5. **dt gigante** (PC suspenso e voltou, debugger) → nada explode nem atravessa o chão; teste em `test_mundo.py::test_dt_grande_nao_atravessa_chao` e `test_mola.py::test_dt_grande_estavel`.

---

### Task 1: Mola e rosto (porte de `mascote_regras.cpp`)

**Files:**
- Create: `blip_desktop/mola.py`, `blip_desktop/rosto.py`
- Test: `tests/test_mola.py`, `tests/test_rosto.py`

**Interfaces:**
- Produces:
  - `mola.Mola` (dataclass `x: float = 0.0`, `v: float = 0.0`); `mola_passo(m, alvo, dt, freq_hz, amort) -> None` (passinhos ≤ 20 ms, dt cortado em 0,1); `mola_parada(m, alvo) -> bool` (|x−alvo| < 0,01 e |v| < 0,05).
  - `rosto.Humor` (Enum, os 27 nomes de `mascote.h` em maiúsculas sem `HUMOR_`), `rosto.Forma` (PILULA, ARCO, CURVA, CORACAO, XIS, NENHUM), `rosto.Efeito` (NENHUM, MENEIO, SUSTO, SUSPIRO, BOCEJO, TREMOR, REVIRAR, MURCHAR, ESTICAR, BALANCO, ASSOBIO, CORACOES).
  - `rosto.Olho` (dataclass: `w=3, h=4, palp_cima=0, inclina=0, palp_baixo=0, dx=0, dy=0, forma=Forma.PILULA, brilho=False`), `OLHO_CAMPOS = ("w","h","palp_cima","inclina","palp_baixo","dx","dy")`.
  - `rosto.Rosto` (dataclass: `olhos: list[Olho]` (2), `virar=0, sx=1, sy=1, pop=0, queda_e=0, queda_d=0`); `rosto_do_humor(h) -> Rosto` (cópia nova a cada chamada).
  - `palp_cobre(palp, inclina, lado_de_dentro) -> float`; `OLHO_DX = 4.7`; `olho_virado(lado, virar) -> tuple[float, float]` (cx, escala).
  - `EFEITO_DURACAO: dict[Efeito, float]` (segundos); `efeito_aplicar(ef, ts, dur, r) -> tuple[float, float] | None` (devolve olhar mandado ou None); `humor_vivo(h, t, r) -> None`.
  - `RitmoOlhar` (dataclass: `espera_min, espera_max` em s, `ampl_x, ampl_y, base_y, chance_centro, velocidade`); `ritmo_olhar(h)`; `sortear_olhar(r, rx, ry, rcentro) -> tuple[float, float]`.
  - `TROCA_S = 0.14`; `TrocaHumor(h)` com `atual`, `pendente`, `trocando`; `ja(h)`, `pedir(h, agora)`, `alvo() -> Humor`, `tick(agora) -> float` (fator de pálpebra 1→0→1).
  - `PODE_PISCAR: frozenset[Humor]` (a lista de `podePiscar`).

- [ ] **Step 1: Testes**
  - `test_mola_chega_no_alvo` (5 Hz/0,55, 2 s em passos de 1/60 → `mola_parada`).
  - `test_mola_passa_do_ponto_quando_amort_menor_que_1` (máximo de x > 1,0 para alvo 1).
  - `test_dt_grande_estavel` (um passo de dt=5 s → |x| ≤ 2, sem NaN).
  - `test_rosto_numeros_do_aparelho`: FELIZ → forma ARCO, sx 1,03, sy 0,97, quedas −0,5; DORMINDO → CURVA, h 2,4, dy 0,6, virar 0,15, quedas 1; CONFUSO → olho[0] w 2,0/h 2,4/dy 0,6, virar −0,2, queda_e −0,3, queda_d 0,6; HAL → olho[0] NENHUM, olho[1] w 1,6 e dx = −4,7/1,85; ORGULHOSO → palp_cima 0,4, palp_baixo 0,3, dy −0,25, virar 0,2, sy 1,04, quedas −0,8.
  - `test_todos_os_humores_tem_rosto` (27 humores, 2 olhos cada).
  - `test_rosto_do_humor_devolve_copia` (mexer no retorno não muda a próxima chamada).
  - `test_olho_virado` (`olho_virado(1, 1)` → escala 0,7; `olho_virado(-1, 1)` → 1,15; `virar=0` → cx = ±4,7, escala 1).
  - `test_efeito_susto_antecipa_e_salta` (ts 0,1: sy < 1; ts 0,4: pop 1 e quedas −1).
  - `test_efeito_bocejo_manda_olhar_pra_cima` (devolve (0, y<0) no meio).
  - `test_troca_so_troca_no_meio` (pedir FELIZ em t=0; `tick(0.05)` → atual NORMAL e fator < 1; `tick(0.08)` → atual FELIZ; `tick(0.2)` → fator 1, trocando False).
  - `test_troca_pedir_de_volta_durante_abertura_nao_pisca_de_novo` (regra de `trocaPedir`).
  - `test_sortear_olhar_centro` (rcentro 0 com chance 3 → (0, base_y)).
- [ ] **Step 2:** `python -m pytest tests/test_mola.py tests/test_rosto.py -q` → FAIL (módulos não existem).
- [ ] **Step 3:** Implementar portando linha a linha `mascote_regras.cpp` (tempos em segundos: `RitmoOlhar` em s, `EFEITO_DURACAO` em s).
- [ ] **Step 4:** Mesmo comando → PASS.
- [ ] **Step 5:** Commit `feat: mola e rosto portados do aparelho`.

### Task 2: Animador (porte de `mascoteAnimRedesenhar`, sem desenho)

**Files:**
- Create: `blip_desktop/animacao.py`
- Test: `tests/test_animacao.py`

**Interfaces:**
- Consumes: Task 1.
- Produces:
  - `Gesto` (Enum): NENHUM, ACENAR, COMEMORAR, COCAR, DANCAR, CINTURA, CRUZAR, ESFREGAR, ROSTO, SEGREDO, ESCONDER, PENDER, PENDURADO.
  - `Quadro` (dataclass): `humor, abertura, olhar: tuple[float,float], rosto: Rosto, balanco: tuple[float,float]` (graus), `led: float, cor_olhos: tuple[int,int,int], maos: tuple[tuple[float,float], tuple[float,float]]` (u do quadro), `corar: bool, bob: float` (u, negativo = sobe), `helice: float` (0 = antenas normais; >0 = girando, fase em rad), `t: float, coracoes_t: float | None, notas_t: float | None, bolha_t: float | None, falando: bool`.
  - `Animador(rng)` com: `humor` (property: o que está na tela), `definir(h)`, `definir_ja(h)`, `efeito(ef, dur=None)`, `efeito_ativo -> Efeito`, `gesto(g, dur)`, `maos_cena(esq, dir)` (pontos em u ou None = repouso; usado por adereços), `olhar_para(x, y, segurar=4.0)`, `seguir(alvo: tuple[float,float] | None)` (alvo contínuo −1..1; None = olhar passeia sozinho), `pular()`, `silaba()`, `impulso(dsx, dsy)` (soma velocidade nas molas sx/sy: pouso, susto), `corar: bool`, `helice: bool`, `passo(dt, andando=0.0, acel=(0.0, 0.0)) -> Quadro` (`andando` −1..1 = velocidade normalizada; `acel` = aceleração do corpo na tela em u/s²), `em_repouso -> bool`.
- Números (de `mascote.cpp`): molas olho 5/0,55, virar 3/0,6, cabeça 4/0,45, pop 5/0,5, antena 3/0,35, balanço 2,5/0,3; `INERCIA_QUEDA = 0.8`, `INERCIA_BAL = 250`; piscar 0,15 s (0,6 s sonolento), espera 2,2–5,6 s, dupla 1 em 6 (espera 0,09 s); respiração período 1,9 s (dormindo 3,6 s), amplitude 0,8 u; passinhos `−|sin(11t)|·|andando|·1,2 u`; ANIMADO quica `−|sin(πt/0,55)|·1,0 u`; pulo 0,42 s de altura 4 u; sílaba 120 ms (LED e olho −18%); LED por humor como em `mascote.cpp:804-814`; mãos de gesto nas posições de `mascote.cpp:766-783` (aproximação 0,3 por quadro a 30 fps → usar `1 − 0.7^(dt·30)`); PENDURADO = mãos em (3,0; 9,0) e (23,0; 9,0); bolha de sono a cada 45–90 s (enche 1,6 s); bocejo do SONOLENTO a cada 9–16 s; cor dos olhos (120,220,255), CORACAO rosa (255,86,150), ERRO/HAL (255,70,70); dança = arco-íris.
- Hélice: `helice=True` faz `Quadro.helice` avançar 18 rad/s e quedas −1.

- [ ] **Step 1: Testes**
  - `test_troca_de_humor_esconde_na_piscada` (definir FELIZ; durante 70 ms a forma ainda é PILULA e `abertura` < 1; aos 200 ms forma ARCO e abertura ≈ 1).
  - `test_medidas_andam_por_mola` (definir_ja NORMAL, definir SURPRESO; 1 quadro depois w < 3,6; 1,5 s depois w ≈ 3,6 ± 0,02).
  - `test_pisca_sozinho` (10 s a 60 fps: pelo menos 1 quadro com abertura < 0,3 e PILULA).
  - `test_pego_nao_pisca` e `test_hal_nao_pisca`.
  - `test_olhar_segue_alvo` (`seguir((1,0))` → olhar[0] > 0,9 em 1 s).
  - `test_olhar_passeia_sem_alvo` (30 s: olhar muda pelo menos 3 vezes).
  - `test_respira` (bob varia ±0,8 u num ciclo; PEGO = 0).
  - `test_acel_do_corpo_mexe_antena` (acel (0, −400) por 0,1 s → queda média sobe).
  - `test_gesto_vence` (gesto ACENAR 1,4 s → depois de 2 s mãos em repouso).
  - `test_repouso` (NORMAL parado 3 s sem olhar mexendo → `em_repouso` vira True em algum quadro; com `andando` 0,5 nunca).
- [ ] **Step 2:** `python -m pytest tests/test_animacao.py -q` → FAIL.
- [ ] **Step 3:** Implementar `Animador` seguindo a ordem de `mascoteAnimRedesenhar` (troca → piscar → alvo do rosto + humor_vivo + efeito → olhar → virar → molas → mãos → LED → sílaba → bob/pulo → antenas com inércia).
- [ ] **Step 4:** PASS.
- [ ] **Step 5:** Commit `feat: animador com molas, piscada e inércia`.

### Task 3: Desenho novo (`corpo.py`) e folha de conferência

**Files:**
- Rewrite: `blip_desktop/corpo.py`
- Create: `ferramentas/folha.py` (gera PNG com todos os humores e um GIF de transição; fora dos testes)
- Rewrite: `tests/test_corpo.py`

**Interfaces:**
- Consumes: `Quadro` (Task 2).
- Produces: `desenhar_blip(p: QPainter, q: Quadro, lado: float) -> None` — desenha o quadro de 26 × 26 u com origem no canto do quadro (efeitos podem sair para y < 0). Constantes de cor `COR_CABECA, COR_MEMBROS, COR_VISOR, COR_ROSA, COR_OLHOS, COR_LED_APAGADO = (48,54,70)`. `BASE_U = 25.0` (linha dos pés, usada pelo mundo e pela janela).
- Regras: suavização ligada; `QRectF/QPointF`; geometria de `geoCabeca`, `baseAntena/pontaAntena`, `desenharOlho` (pálpebras = polígono na cor do visor recortado no retângulo do olho com `p.setClipRect`), coração, X, arco, curva, brilho, bochechas, mãos em repouso atrás e agindo na frente, ZZZ (ciclo 3,6 s), corações subindo (2,4 s), bolinhas de pensamento (1,5 s), notas (1,2 s), bolha. Com `helice > 0`, as antenas desenham como hélice: cada uma vira uma barra horizontal girando no plano (largura `ANT_LEN·|cos(helice)|`) a partir do topo da cabeça.

- [ ] **Step 1: Testes** (QImage 64×64, `QT_QPA_PLATFORM=offscreen` do conftest)
  - `test_visor_no_centro` (pixel (32, 40) ≈ visor).
  - `test_olho_normal_tem_cor_dos_olhos` (há pixel ≈ COR_OLHOS em cada metade do visor).
  - `test_coracao_rosa` (CORACAO → há pixel ≈ COR_ROSA nos olhos).
  - `test_hal_um_olho_so` (metade esquerda do visor sem COR_OLHOS; direita com vermelho).
  - `test_piscando_quase_sem_olho` (abertura 0,05 → contagem de pixels de olho < 15% da do aberto).
  - `test_suavizado` (existe pixel com alfa entre 30 e 220 na borda da cabeça).
  - `test_todos_os_humores_desenham_sem_erro` (27 humores × helice 0 e 2,0).
- [ ] **Step 2:** `python -m pytest tests/test_corpo.py -q` → FAIL.
- [ ] **Step 3:** Implementar. Rodar `python ferramentas/folha.py <saída>` e olhar o PNG.
- [ ] **Step 4:** PASS + folha conferida a olho (caras batem com o aparelho).
- [ ] **Step 5:** Commit `feat: desenho suavizado com os 27 humores`.

### Task 4: Fala com marcações (`reacoes.py`, `fala.py`)

**Files:**
- Create: `blip_desktop/reacoes.py`, `blip_desktop/fala.py`
- Test: `tests/test_fala.py`

**Interfaces:**
- Consumes: `Humor`, `Efeito` (Task 1), `Gesto` (Task 2).
- Produces:
  - `reacoes.Reacao` (dataclass: `humor: Humor | None, gesto: Gesto | None, humor_s, gesto_s, efeito: Efeito | None, efeito_s: float | None, pular=False, olhar: tuple | None = None, volta=False`); `reacao(nome: str, ms: int = 0) -> Reacao | None` com a tabela de `reacaoExpressao` (nomes de `fala_comandos.cpp`, sem acento e sem diferença de maiúscula: `coçando` = `cocando`).
  - `fala.Marca` (dataclass `pos: int, tipo: str ("expressao"|"pensar"), nome: str, ms: int`).
  - `fala.Preparada` (dataclass `letras: str` — texto visível com `\n`, sem tags, sem `|` e sem `~`; `pensa: list[bool]`; `pausas: set[int]` — índices depois dos quais há `|`; `marcas: list[Marca]`).
  - `preparar(texto: str) -> Preparada` (`[som:x]` some; tag desconhecida fica como texto; pensamento vira linha própria e gera Marca "pensar").
  - `Locutor` com `dizer(prep)`, `completar()`, `passo(dt) -> list[Marca]` (marcas disparadas), `silaba -> bool` (True no passo em que saiu uma vogal falada), `visivel() -> list[tuple[str, bool]]` (trechos (texto, é_pensamento)), `falando -> bool`, `acabou -> bool` (passou o tempo de leitura), `tempo_leitura(prep) -> float`.
- Números (`fala.cpp`): início 0,30 s; letra 0,036; vírgula/;/: 0,17; .!? 0,38; `|` 0,54; pensamento 0,020 por letra; "..." = 3 × letra; pensamento começa depois de pausa de pelo menos 0,54 s. Leitura: 1,6 s + 0,06 s/letra, entre 2,5 e 7 s; fade 0,15 s.

- [ ] **Step 1: Testes**
  - `test_preparar_tira_tags_e_guarda_posicao` (`"Tá.[recusando] Não."` → letras `"Tá. Não."`; marca "recusando" na pos 3).
  - `test_pausa_vira_indice` (`"Já ouvi.|\nTodas"` → `pausas == {7}` e letras `"Já ouvi.\nTodas"`).
  - `test_pensamento_linha_propria` (`"Oi. ~nada~"` → letras `"Oi.\nnada"`, pensa só em "nada", Marca pensar na pos 4).
  - `test_som_ignorado` (`"[som:modem]Oi"` → `"Oi"`, sem marcas).
  - `test_ritmo` (`"Oi, tu."`: tempo total até `falando` False = 0,30 + o,i (2×0,036) + `,` 0,17 + espaço/t/u 3×0,036 + `.` 0,38 ± 1 quadro).
  - `test_marca_dispara_na_letra` (marca na pos 3 sai no passo em que a letra 3 aparece, não antes).
  - `test_completar_mostra_tudo_e_dispara_marcas`.
  - `test_tempo_leitura_limites` (texto de 3 letras → 2,5 s; de 200 → 7 s).
  - `test_reacao_tabela` (recusando → RECUSANDO + CRUZAR + olhar (0,8; −0,4); surpreso → efeito SUSTO; comemorando → pular; `reacao("coçando")` == `reacao("cocando")`; ms=3500 em comemorando → humor_s e gesto_s 3,5; volta → `volta=True`; nome desconhecido → None).
- [ ] **Step 2:** `python -m pytest tests/test_fala.py -q` → FAIL.
- [ ] **Step 3:** Implementar.
- [ ] **Step 4:** PASS.
- [ ] **Step 5:** Commit `feat: fala letra a letra com marcações do aparelho`.

### Task 5: Bancos de falas (`falas.py`, `falas_desktop.md`)

**Files:**
- Rewrite: `blip_desktop/falas.py`
- Create: `falas_desktop.md` (raiz do projeto)
- Rewrite: `tests/test_falas.py`

**Interfaces:**
- Produces:
  - `Fala` (frozen dataclass `id: str, gatilho: str, raridade: str, texto: str` — texto bruto com marcações).
  - `carregar_banco_aparelho(caminho) -> list[Fala]`: PAPO/OI por cabeçalho `### ID — RARIDADE` (gatilho "papo"/"oi"); seções por título: "Segurar BACK" → "carinho"; "BACK insistente" → "insistente" (ids `INS-1..4`, em ordem); "7º toque" → "easter"; SONO-01 → "dormir", SONO-02 (cada bloco) → "sonho", SONO-03/04/05 → "acordou"; "Pensamentos soltos" PENSA-* → "pensamento". Descarta texto com `{`. `BLOQUEADAS: frozenset[str]` com os ids que falam de botão/BACK/módulo/captura (montar lendo o banco).
  - `carregar_banco_desktop(caminho) -> list[Fala]`: formato `## gatilho` + blocos ```` ```text ````; raridade COMUM; id `DSK-<gatilho>-<n>`.
  - `FALAS_EMBUTIDAS` (mantém as 3 de hoje, gatilho "papo").
  - `Banco(falas, rng, memoria=16)` com `sortear(gatilho) -> Fala | None` (sem repetir as últimas 16; RARA no máximo 1 vez por sessão) e `em_ordem(gatilho, i) -> Fala | None`.
- `falas_desktop.md` tem os gatilhos: `abrir`, `arrastado`, `jogado`, `tonto`, `pousou_longe`, `hover`, `janela_sentou`, `janela_sumiu`, `cursor_pegou`, `cursor_escapou`, `flagra`, `chamado`, `voltou`, `bola`, `cafe`, `livro`, `livro_cochilo`, `vassoura`, `lupa`, `aviao_longe`, `aviao_perto`, `falso_erro`, `glitch`; 2–4 falas cada, na voz da Bíblia (seco, curto, `|` antes do veredito, afeto negado, marcações quando o corpo ajuda).

- [ ] **Step 1: Testes**
  - `test_banco_real_tem_gatilhos` (com o arquivo real: papo ≥ 10, oi ≥ 5, carinho = 3, insistente = 4 em ordem começando por "Já ouvi.", easter = 1, sonho ≥ 3, acordou ≥ 1, pensamento ≥ 8).
  - `test_bloqueadas_ficam_fora` (nenhuma fala carregada tem "BACK" ou "botão" no texto).
  - `test_texto_mantem_marcacoes` (alguma fala de papo contém `[` ou `|`).
  - `test_banco_desktop_real` (cada gatilho listado acima tem ≥ 2 falas; todas passam por `fala.preparar` sem marca desconhecida).
  - `test_sortear_nao_repete_16` e `test_rara_uma_vez`.
  - `test_arquivo_faltando_usa_embutidas`.
- [ ] **Step 2:** FAIL. **Step 3:** Implementar + escrever `falas_desktop.md`. **Step 4:** PASS.
- [ ] **Step 5:** Commit `feat: bancos de falas por gatilho (aparelho + desktop)`.

### Task 6: Mundo e física (`mundo.py`)

**Files:**
- Create: `blip_desktop/mundo.py`
- Test: `tests/test_mundo.py`

**Interfaces:**
- Produces:
  - `Superficie` (dataclass `x0, x1, y, dono: object`).
  - `Mundo(area: tuple[x, y, w, h], lado: float)`; posição `x` (centro) e `y` (linha dos pés, `BASE_U`); `estado` ∈ {"chao","janela","ar","arrastado","helice"}; `vel -> tuple`, `acel -> tuple` (px/s²), `andando -> float` (−1..1).
  - Comandos: `definir_area(area)`, `definir_lado(lado)`, `definir_janela(sup: Superficie | None)`, `andar_para(x, devagar=False)`, `parar()`, `chegou -> bool`, `pular_para(x, y)` (alvo numa superfície; > 250·k px acima → hélice), `pegar(gx, gy, t)`, `arrastar(gx, gy, t)`, `soltar(t)`, `sumir(alvo: float, lado: str = "baixo")` (0 = no lugar, 1 = sumido; "esquerda"/"direita" saem pela lateral), `sumido -> bool`, `recorte() -> tuple | None` (retângulo de tela onde pode desenhar).
  - `passo(dt) -> list[tuple[str, float]]` com eventos `("pousou", vy)`, `("parede", v)`, `("tonto", 0)`, `("caiu_janela", 0)`, `("chegou", 0)`.
- Números: gravidade 2600·k px/s²; andar mola 1 Hz/0,9, vel máx 45·k px/s (devagar 18·k); quique perde 65% de vy e para abaixo de 120·k px/s; parede perde 50%; atrito no chão 6/s; jogar = média dos últimos 80 ms, teto 2500·k; tonto = ≥ 4 inversões de sinal de vx com |vx| > 800·k em 1,5 s, recarga 10 s; antecipação do pulo 0,12 s; hélice sobe a 140·k px/s balançando ±12·k px; pouso a mais de 400·k px de queda marca `vy` alto (o comportamento decide o susto).

- [ ] **Step 1: Testes**
  - `test_comeca_no_chao` (y = base da área).
  - `test_anda_acelera_e_freia` (andar_para +300: velocidade sobe aos poucos (v em 0,1 s < v em 0,5 s), nunca passa de 45·k·1,05, chega com |v| < 2).
  - `test_cai_com_gravidade_e_quica` (solto a 500 px do chão: primeiro evento "pousou" com vy > 1000·k; quica pelo menos uma vez; para no chão em < 3 s).
  - `test_jogar_usa_velocidade_do_arrasto` (arrastar 200 px em 0,1 s para a direita → vx no soltar ≈ 2000·k ± 15%).
  - `test_parede` (jogado contra a borda: fica dentro, evento "parede").
  - `test_chacoalhar_deixa_tonto` (6 inversões rápidas → um "tonto"; repetir em 5 s → nenhum).
  - `test_senta_e_cai_da_janela` (pula para janela; tirar a janela (`definir_janela(None)`) → "caiu_janela" e volta ao chão).
  - `test_janela_se_move_e_ele_vai_junto`.
  - `test_pulo_alto_vira_helice`.
  - `test_sumir_e_voltar` (sumir 1 → `sumido`; `recorte()` corta na linha do chão).
  - `test_area_encolhe_traz_para_dentro`.
  - `test_dt_grande_nao_atravessa_chao` (dt = 5 s caindo → y = chão).
- [ ] **Step 2:** FAIL. **Step 3:** Implementar. **Step 4:** PASS.
- [ ] **Step 5:** Commit `feat: mundo com andar, gravidade, arrastar e jogar`.

### Task 7: Comportamento (cérebro sem diretor)

**Files:**
- Rewrite: `blip_desktop/comportamento.py`
- Rewrite: `tests/test_comportamento.py`

**Interfaces:**
- Consumes: Tasks 1–6.
- Produces:
  - `Balao` (dataclass `trechos: list[tuple[str, bool]]`, `pensamento: bool`, `opacidade: float`, `id: int` — muda a cada fala nova).
  - `Saida` (dataclass `quadro: Quadro, x: float, y: float, lado: float, recorte: tuple | None, balao: Balao | None, soltos: list` (Task 10), `mao: tuple | None` (Task 10), `escondido: bool, repouso: bool`).
  - `Comportamento(area, lado, banco: Banco, rng, monitor=None)` com: `apertar(gx, gy)`, `mover(gx, gy)`, `soltar_botao(gx, gy)`, `acerta(gx, gy) -> bool` (dentro da cabeça), `silenciar(sim)`, `definir_frequencia(nome)`, `definir_agitacao(nome)` (guardado para a Task 9), `definir_area(area, monitor)`, `definir_lado(lado)`, `chamar()`, `dizer(gatilho) -> bool`, `expressao(nome, ms=0)`, `tick(dt, mouse, hora=12) -> Saida`.
- Regras (spec §9, §10, §13): atento < 150·k px com 1 s de folga; susto se o cursor entra a < 90·k a > 1500·k px/s, recarga 8 s; hover 2 s → PERGUNTA olhando pra cima; toque < 0,4 s sem arrastar (limite 5 px) = cutucada (1ª–2ª papo, 3ª–6ª insistente em ordem + BRAVO, 7ª easter, 8ª+ RECUSANDO calado; intervalo 8 s; zera em 30 s); tocar falando = completar, não conta; segurar 0,6 s parado = carinho (FELIZ 2,6 s + corar + efeito CORACOES 2,6 s + fala "carinho"); arrastar = PEGO + gesto PENDURADO + fala "arrastado" (1 em 3); pousou após jogado = meneio curto + fala "jogado" (1 em 2); tonto = CONFUSO 2,5 s + REVIRAR + fala "tonto"; queda > 400·k = susto + fala "pousou_longe" (1 em 2); sono 90 s → SONOLENTO, +90 s → DORMINDO (+ fala "dormir" se não silenciado); dormindo: "sonho" (pensamento sem voz, apagado) a cada 40 s; mouse mexe → SONOLENTO 2 s → BOCEJO + ESTICAR → NORMAL; clique dormindo → SURPRESO + "acordou". Fala espontânea "papo": Pouco 900 s, Normal 240 s, Muito 90 s; só com mouse parado ≥ 5 s; ignorada (sem clique até a próxima) dobra até 4×; clique zera. Ao abrir: sobe do chão (sumir 1 → 0), pulo e fala "oi". Marcas da fala → `reacao()` → animador (humor por `humor_s` e depois volta ao humor de repouso; `volta` cancela). Sílaba do locutor → `animador.silaba()`. Silenciado: sem espontânea, sem pensamentos, sem balão nas reações.

- [ ] **Step 1: Testes** (com `rng=random.Random(1)`, área 1920×1040, lado 64, banco com falas de teste por gatilho)
  - `test_atento_perto_sem_surpresa` (cursor parado a 100 px: humor ATENTO; nunca SURPRESO).
  - `test_susto_quando_chega_rapido` (cursor salta de 600 px para 50 px em 1 quadro → SURPRESO ou efeito SUSTO; de novo em 3 s → não).
  - `test_cutucadas_escalam` (7 toques a cada 1 s: falas na ordem papo, papo, INS-1..4, easter; humor BRAVO a partir da 3ª).
  - `test_cutucada_zera_depois_de_30s`.
  - `test_segurar_e_carinho` (apertar, 0,7 s parado → corar True e efeito CORACOES; soltar não conta cutucada).
  - `test_toque_durante_fala_completa` (falando → toque → `balao.trechos` completo, contador de cutucada igual).
  - `test_arrastar_e_jogar` (apertar, mover 50 px, mover mais → estado "arrastado" e humor PEGO; soltar → cai e volta a NORMAL no chão).
  - `test_ciclo_de_sono` (mouse parado: 91 s SONOLENTO, 181 s DORMINDO; mexer → SONOLENTO; 3 s depois NORMAL).
  - `test_clique_acorda_com_susto`.
  - `test_espontanea_com_recuo` (Normal: 1ª fala ≤ 241 s com mouse parado; ignorada → próxima só depois de ≥ 480 s; um clique volta a 240 s).
  - `test_mouse_mexendo_nao_fala_sozinho`.
  - `test_marca_da_fala_muda_rosto` (dizer fala `"Não.[recusando] Nunca."` → em algum quadro humor RECUSANDO; ~2 s depois volta a NORMAL).
  - `test_silenciado_sem_balao_espontaneo`.
  - `test_abrir_sobe_e_diz_oi`.
- [ ] **Step 2:** FAIL. **Step 3:** Implementar. **Step 4:** PASS (e apagar testes antigos que não valem mais).
- [ ] **Step 5:** Commit `feat: comportamento com cutucada, carinho, arrasto e sono`.

### Task 8: Janelas, bandeja, config e app (o app volta a rodar)

**Files:**
- Rewrite: `blip_desktop/janela.py`; Create: `blip_desktop/balao.py`
- Modify: `blip_desktop/config.py`, `blip_desktop/bandeja.py`, `blip_desktop/app.py`
- Rewrite: `tests/test_janela.py`; Modify: `tests/test_config.py`

**Interfaces:**
- Consumes: `Comportamento`, `Saida`, `desenhar_blip`.
- Produces:
  - `config.Config` + `tamanho: str = "medio"`, `agitacao: str = "normal"`; `TAMANHOS = {"pequeno": 48, "medio": 64, "grande": 88}`, `AGITACOES = ("calmo", "normal", "agitado")`; valores inválidos → padrão.
  - `janela.geometria(x, y, lado) -> tuple[QRect, QPointF]`: janela de 2,2·lado × 2,0·lado; canto do quadro dentro dela em (0,6·lado, 0,9·lado) + parte fracionária; `QRect` inteiro só para mover.
  - `JanelaBlip(comp)`: `aplicar(saida)` (move, guarda o quadro, `update()`), repassa mouse para `comp.apertar/mover/soltar_botao` só quando `comp.acerta`; recorta a pintura em `saida.recorte`.
  - `balao.posicao_balao(blip: QRect, balao: QSize, tela: QRect) -> QPoint` (mesma regra de hoje: cima, baixo, direita, esquerda) e `JanelaBalao`: `mostrar(balao: Balao, blip_rect, tela)` (calcula tamanho só quando `balao.id` muda; pop por mola 0,85→1; rabinho para o Blip; pensamento = nuvem com bolinhas; texto de pensamento em cinza (150,158,175)), `esconder()`.
  - `app.main()`: `QTimer` `PreciseTimer` 16 ms (33 ms quando `saida.repouso`); dt por `QElapsedTimer`; tela do Blip pela posição; bandeja liga `silenciar`, `definir_frequencia`, `definir_agitacao`, tamanho (`comp.definir_lado` + `janela.definir_lado`), `chamar`, sair.
- Menu da bandeja: Silenciar · Fala ▸ · Agitação ▸ · Tamanho ▸ · Chamar o Blip · Sair. Ícone desenhado com `desenhar_blip` (NORMAL).

- [ ] **Step 1: Testes**
  - `test_balao_*` (os 4 de hoje continuam).
  - `test_geometria_fixa` (mesmo lado, x 100,0 e 100,6 → mesmo tamanho; diferença do canto ≤ 1 px no `QRect` e a parte fracionária no `QPointF`).
  - `test_janela_nao_muda_de_tamanho_com_balao` (aplicar saída com e sem balão → `size()` igual).
  - `test_clique_fora_da_cabeca_ignorado` (`QTest.mouseClick` em canto transparente → comp não recebe `apertar`).
  - `test_config_antiga_ganha_padroes` e `test_config_lixo` (Review Focus 2).
- [ ] **Step 2:** FAIL. **Step 3:** Implementar. **Step 4:** PASS + rodar `python -m blip_desktop` e conferir na tela (screenshot): tamanho, balão, arrastar, jogar, carinho.
- [ ] **Step 5:** Commit `feat: janela fixa a 60 fps, balão próprio e bandeja nova`.

### Task 9: Diretor e cenas sem adereço

**Files:**
- Create: `blip_desktop/diretor.py`, `blip_desktop/cenas.py`
- Modify: `blip_desktop/comportamento.py`
- Test: `tests/test_diretor.py`, `tests/test_cenas.py`

**Interfaces:**
- Produces:
  - `diretor.Evento` (Enum): micro OLHAR_EM_VOLTA, PISCADELA, ANTENA_TREME, BOCEJO, ESPREGUICAR, COCAR, TIQUE, PASSEAR; atos ACENAR, DANCAR, ASSOBIAR, CANTAROLAR, TRAMAR, BOLA, CAFE, LIVRO, VASSOURA, LUPA, AVIAO, SENTAR_JANELA, CACAR_CURSOR, ESPIAR_BORDA, ESCONDER_BARRA, GLITCH, FALSO_ERRO, HAL; PENSAMENTO. Catálogo com pesos e grupos da spec §11.
  - `diretor.Contexto` (dataclass `agitacao: str, pode_falar: bool, mouse_parado_s: float, permitidos: frozenset[Evento], tem_janela: bool, cursor_cacavel: bool, dia: int, hora: int`). Entre 22h e 4h: peso de BOCEJO ×3 e PENSAMENTO com intervalo ×0,7 (spec §10).
  - `Diretor(rng, agora=0.0)`: `tick(agora, ctx) -> Evento | None`, `clique(agora)`.
  - `cenas.Ator` (Protocol com o que as cenas usam: `animador`, `mundo`, `dizer(gatilho) -> bool`, `expressao(nome, ms)`, `cursor`, `mao(nome | None, estado)`, `soltar_adereco(obj)`, `area`).
  - Cena = função geradora `def cena_x(ator) -> Generator[Espera, None, None]`; `Espera` = `segundos(s)`, `ate_chegar()`, `ate_parar_de_falar()`, `ate_pousar()`. `Diretora` (roda uma cena): `iniciar(evento, ator)`, `passo(dt) -> bool` (True enquanto roda), `cancelar(motivo: str)` ("clique" | "arrasto" | "flagra"); `ativa -> Evento | None`; `CENAS: dict[Evento, Callable]` registrado por evento.
- Regras: só com o Blip livre; `mouse_parado_s < 5` → só micro; ≥ 20 → tudo; entre 5 e 20 → micro e atos com intervalo ×2; clique → próximo ato ≥ 10 s; Agitação Calmo/Normal/Agitado = cota 6/12/20 por hora e intervalo ×1,5/×1/×0,6; anti-repetição (últimos 6, grupo diferente; senão só "não repetir o último"); raros com bilhete diário (GLITCH 1/200, FALSO_ERRO 1/200, HAL 1/500; 1 vez por dia); evento fora de `permitidos` nunca sai. TRAMAR é travessura: clique durante ela = flagra (PEGO + "flagra").
- Cenas desta task: todos os micro e ACENAR, DANCAR, ASSOBIAR, CANTAROLAR, TRAMAR, GLITCH, FALSO_ERRO, HAL, PENSAMENTO (balão de nuvem com uma fala "pensamento").

- [ ] **Step 1: Testes**
  - `test_so_micro_com_mouse_mexendo` (1 h simulada com `mouse_parado_s=1` → nenhum ato).
  - `test_cota_por_hora` (Normal, mouse parado, 1 h → atos ≤ 12; Agitado ≤ 20; Calmo ≤ 6).
  - `test_nao_repete_seguidos` (200 sorteios → nunca o mesmo evento duas vezes seguidas).
  - `test_permitidos` (só PISCADELA permitido → só sai PISCADELA ou None).
  - `test_clique_segura_ato_10s`.
  - `test_raros_bilhete_diario` (com rng que libera: no máximo 1 por dia).
  - `test_cada_cena_termina` (para cada evento registrado: roda com ator real em ≤ 15 s simulados e o Blip volta livre, sem gesto, humor de repouso).
  - `test_flagra_na_travessura` (TRAMAR rodando + clique → humor PEGO e fala "flagra").
- [ ] **Step 2:** FAIL. **Step 3:** Implementar e ligar no `Comportamento.tick` (diretor só quando livre). **Step 4:** PASS.
- [ ] **Step 5:** Commit `feat: diretor de eventos e cenas de ócio`.

### Task 10: Adereços (bola, café, livro, vassoura, lupa, avião)

**Files:**
- Create: `blip_desktop/aderecos.py`, `blip_desktop/desenho_aderecos.py`, `blip_desktop/janela_adereco.py`
- Modify: `blip_desktop/cenas.py`, `blip_desktop/comportamento.py`, `blip_desktop/janela.py`, `blip_desktop/app.py`
- Test: `tests/test_aderecos.py`, `tests/test_cenas.py`

**Interfaces:**
- Produces:
  - `aderecos.Bola(x, y, raio)` com `vx, vy`, `passo(dt, area)` (gravidade 2600·k, quique 0,55, atrito no chão 1,2/s, paredes 0,6), `parada -> bool`, `peteleco(gx, gy)`; `aderecos.Aviao(x0, y0, direcao, k)` com `passo(dt)` (planeio: vx 260·k, y desce 40·k px/s + onda de 30·k px, 2 Hz; pousa no chão da área), `pousou -> bool`; `aderecos.Solto` (dataclass `id: int, nome: str, x, y, angulo, estado: dict`).
  - `Saida.mao = (nome, estado: dict, ponto_u: tuple)` para adereço na mão; `Saida.soltos: list[Solto]`.
  - `desenho_aderecos.desenhar_adereco(p, nome, u, estado)` para "bola", "cafe" (caneca + vapor por `estado["t"]`), "livro" (aberto/fechado, `estado["pagina"]`), "vassoura" (+ pozinho), "lupa" (cabo + aro; a lente fica por cima do olho direito, e a cena aumenta esse olho com `Rosto` w/h ×1,8 enquanto a lupa está no rosto), "aviao".
  - `JanelaAdereco`: janela pequena (2·raio + margem), transparente a clique (`WA_TransparentForMouseEvents` e `WindowTransparentForInput`), exceto a bola parada.
  - Cenas: BOLA, CAFE, LIVRO (1 em 3 cochila: SONOLENTO → livro escorrega → SUSTO + "livro_cochilo"), VASSOURA, LUPA, AVIAO, como na spec §11, cada uma 4–15 s, com 1 fala do gatilho do adereço em 1 de cada 2 vezes.
- [ ] **Step 1: Testes**
  - `test_bola_rola_e_para` (chutada a 600·k px/s → para em < 8 s dentro da área).
  - `test_aviao_pousa` (sempre pousa em < 6 s, dentro da área).
  - `test_cada_cena_de_adereco_termina_sem_sobras` (ao fim: `mao is None`, `soltos == []`).
  - `test_interromper_limpa_aderecos` (Review Focus 4: clique e arrasto no meio de BOLA e LIVRO → em ≤ 0,3 s `mao is None` e `soltos == []`).
  - `test_desenho_aderecos_sem_erro` (cada nome desenha num QImage e pinta algum pixel).
- [ ] **Step 2:** FAIL. **Step 3:** Implementar. **Step 4:** PASS + GIF de cada cena com `ferramentas/folha.py --cena <nome>` conferido.
- [ ] **Step 5:** Commit `feat: cenas com adereços`.

### Task 11: Tela (janela ativa, tela cheia, cursor, bordas)

**Files:**
- Create: `blip_desktop/tela_win.py`
- Modify: `blip_desktop/comportamento.py`, `blip_desktop/cenas.py`, `blip_desktop/app.py`
- Test: `tests/test_tela_win.py`, `tests/test_cenas.py`

**Interfaces:**
- Produces:
  - `InfoJanela` (dataclass `hwnd: int, rect: tuple[float, float, float, float]` (lógico), `maximizada: bool, minimizada: bool, classe: str`).
  - `TelaWin(proprias: Callable[[], set[int]])` com `janela_ativa(escala: float) -> InfoJanela | None` (ctypes: `GetForegroundWindow`, `IsWindowVisible`, `IsIconic`, `IsZoomed`, `GetClassNameW`, `DwmGetWindowAttribute(9)`, fallback `GetWindowRect`); `TelaFalsa` para testes.
  - `elegivel(info, monitor, area, lado) -> Superficie | None` (regras da spec §12: não shell (`Progman`, `WorkerW`, `Shell_TrayWnd`), não própria, não maximizada/minimizada, largura ≥ 300·k, topo ≥ topo da área + lado + 8; superfície = topo da janela, de x0 = esquerda + 0,6·lado até x1 = direita − 160·k).
  - `tela_cheia(info, monitor) -> bool` (rect cobre o monitor com tolerância de 2 px, e não é shell).
  - `Comportamento.definir_janela_ativa(info | None)` (chamado pelo app a cada 100 ms).
  - Cenas: SENTAR_JANELA (pula/hélice até a superfície; fica 20–60 s olhando o cursor; se a janela sai do primeiro plano por > 3 s, pula para o chão; se some, cai + "janela_sumiu"), CACAR_CURSOR (só com cursor parado ≥ 3 s a < 300·k px do Blip e abaixo do meio da tela; anda devagar TRAMANDO; pula no cursor; mãos fecham no ponto; se o cursor mexe antes → PEGO + "cursor_escapou"; senão ORGULHOSO + "cursor_pegou"), ESPIAR_BORDA (sai pela lateral mais próxima, some 10–30 s, volta espiando com sumir 0,5; clique enquanto espia → "chamado"), ESCONDER_BARRA (sumir baixo 1 → espera 8–20 s → espia 0,62 → volta com pulo + "voltou").
  - Tela cheia: `Saida.escondido = True` (some pela borda de baixo), diretor e fala pausados; ao acabar, volta espiando.
- [ ] **Step 1: Testes**
  - `test_elegivel_regras` (shell → None; maximizada → None; estreita → None; topo colado no topo da tela → None; normal → Superficie com x1 = direita − 160·k).
  - `test_escala_150` (Review Focus 1: rect físico (300, 300, 1500, 900) com escala 1,5 → superfície y = 200).
  - `test_tela_cheia` (rect = monitor → True; janela comum → False; `Progman` do tamanho do monitor → False).
  - `test_sentar_e_descer_ao_trocar_de_janela` e `test_janela_fecha_ele_cai`.
  - `test_cacar_cursor_pega_e_escapa`.
  - `test_tela_cheia_esconde_e_pausa_diretor`.
  - `test_espiar_e_chamar_de_volta`.
- [ ] **Step 2:** FAIL. **Step 3:** Implementar. **Step 4:** PASS.
- [ ] **Step 5:** Commit `feat: interação com janela ativa, cursor e tela cheia`.

### Task 12: Verificação final e documentação

**Files:**
- Modify: `LEIA-ME.md`
- Use: `ferramentas/folha.py`

- [ ] **Step 1:** `python -m pytest tests -q` → tudo PASS.
- [ ] **Step 2:** Gerar folha de caras + GIFs (troca de humor, andar, cair/quicar, carinho, uma cena de adereço) e conferir a olho.
- [ ] **Step 3:** Rodar o app de verdade; screenshot conferindo: tamanho 64 px no rodapé, balão acima, sentar numa janela (Bloco de Notas), clique passando pelo transparente, tela cheia (F11 no navegador) esconde.
- [ ] **Step 4:** Medir CPU (`Get-Process pythonw` 60 s parado e 60 s com cena) → < 2% e < 5%.
- [ ] **Step 5:** Atualizar `LEIA-ME.md` (o que ele faz, cliques, bandeja, `falas_desktop.md` editável). Commit `docs: LEIA-ME da repaginação`.
