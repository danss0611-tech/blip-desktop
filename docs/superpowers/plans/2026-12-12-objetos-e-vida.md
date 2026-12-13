# Objetos que ele usa e vida fora do sorteio — plano (rascunho 3)

> Para quem vai aplicar: as Partes 1 e 2 (Tasks 0–11) estão no formato de tarefa e podem ser
> aplicadas de uma vez, sem pausa. As perguntas que estavam em aberto já foram decididas
> (seção "Decisões"). Siga em ordem: teste que falha primeiro (com semente), depois a mudança,
> `python -m pytest tests -q` verde e um commit pequeno em português por passo. A Parte 3 é
> esboço: detalhar em tarefas só depois das fases e do ritmo do plano de continuidade.

**Origem:** rascunho 1 deste plano (2026-12-12), a primeira revisão dele, o rascunho 2 e a
segunda revisão (sessão "Revisar plano objetos-e-vida e trazer ideias de vida", mesmo dia),
todas com as afirmações conferidas no código. Retoma o C7 da `docs/analise-experiencia.md`
(pista fora do sorteio) e a ideia 6 do `ideias.md` (brinquedos que interagem).

**Pré-requisitos** (já aplicados): `2026-12-11-orcamento-de-movimento.md` (foco, orçamento,
`simular.py`), `2026-12-11-falas-vigilancia.md` e `2026-12-11-visual-acabamento.md` (o `PEGA`
dos adereços).

**Plano de continuidade** (`2026-12-11-continuidade.md`): **ainda não aplicado**. Os dois mexem
em `comportamento.py`, `diretor.py` e `falas_desktop.md`, então rodam **em série**. A ordem está
no fim.

**O que mudou no rascunho 3:**
- Dois bugs de hoje entram antes de tudo: o recolher **apaga** o papel escrito (e o rabisco, a
  carta e a caixa com coisas), e mais coisas além do recolher começam com a pessoa digitando.
- O recolher passa a pagar orçamento, e o que está perto dele espera a pessoa sair; sem isso,
  a bola era guardada antes de as Tasks 7 e 8 poderem usá-la.
- A extração dos objetos (Task 6) leva o `_arrasto` e mantém os nomes antigos como
  propriedades: 43 linhas em 7 arquivos de teste leem `_soltos`, `_mao`, `_reservados` e
  `_arrasto`.
- "Mesma semente, mesmo sorteio" vira teste de contagem de chamadas ao rng, gravado na Task 0.
- A reação a ser atingido conta uma vez por arremesso e a bola rebate nele (hoje ela atravessa
  o corpo).
- Entram as 34 ideias da segunda revisão, para irem ao `ideias.md` na Task 11.

---

## O problema de hoje (conferido em 2026-12-12)

- **Só skate, pipa e chapéu têm entrega** (soltar devagar encostado nele): `soltar_solto`,
  `comportamento.py:787-796`. Bola e livro soltos nele só rendem as falas do objeto.
- **As cenas `BOLA`, `LIVRO` e `AVIAO` usam o adereço do bolso** (`cenas.py:640`, `:448`,
  `:564`), mesmo com a bola do inventário parada ao lado dele.
- **Achado no chão já existe, só para o skate:** `SKATE` no sorteio com um skate parado
  (`diretor.py:112`, `comportamento.py:505`) e a volta antes de guardar (40%,
  `comportamento.py:68`, `:1342`).
- **O recolher apaga o que a pessoa fez.** `_esquecido` (`comportamento.py:1298-1304`) só deixa
  de fora a tinta e a pipa com linha. `recolher_item` apaga a instância (`:1363`) e o
  inventário recria o item vazio (`aderecos.py:1652-1664`). Papel escrito (`Papel.texto`,
  `aderecos.py:1326`), rabisco (`pontos`, `:1342`), avião com papel dentro (`texto`, `:205`),
  carta e caixa com coisas dentro (`conteudo`, `:1378`, `:1480`) ou embrulhada (`embrulho`,
  `:1488`) somem depois de 40 s no chão. Nenhum teste cobre isso.
- **Mais coisas começam com a pessoa digitando:**
  - o recolher (`_recolher_passo`, `comportamento.py:1328`, chamado em `:2395`, antes do ramo do
    diretor);
  - o chapéu novo, a troca de chapéu do dia e a fala de marco, que saem só com `self.livre`
    (`:2397-2398`);
  - as falas e cenas pendentes da rede e a pergunta do nome (`_rede_passo`, `:1802-1820`); a
    pergunta abre o balão de escrever, que pega o foco da janela;
  - de passagem: `_marco_passo` marca o marco como comentado **antes** do `dizer`
    (`:979-981`); se o fôlego barra a fala, o comentário se perde.
- **A entrega falha se ele está num micro.** `_pode_receber` exige nenhuma cena ativa
  (`:1037`), e micro também é cena (0,2–2,3 s). Uma em cada ~10 entregas cai num micro, e o
  skate responde `skate_depois` enquanto ele só piscava.
- **A bola não colide com ele.** A física dela só conhece chão e paredes
  (`aderecos.py:157-180`).
- **A pista ainda está no sorteio** (`diretor.py:113`, `cruza`, peso 7), pedida pelo
  "celular" (C7 manda tirar). A cena dura uns 30–45 s, a mais longa do app, e termina
  guardando o skate (`cenas.py:926`, `:936`).
- **A vida acontece numa faixa estreita.** Ato só com ≥ 15 s sem tocar em nada
  (`diretor.py:123`); com 90 s ele fica sonolento e deixa de estar livre
  (`comportamento.py:96`, `:387`). Em foco, o estado mais comum, só saem 7 micros no lugar. O
  que mais muda o dia a dia é o que ele faz **no lugar** com o que está **em volta**; o plano
  novo "Vida no lugar" (ver "Ideias da segunda revisão") ataca isso de frente.
- **Usar o item da pessoa hoje perderia o que ela fez.** `desmontar_skate` recria o objeto
  (`:1165`); cancelar uma cena chama `guardar()` (`:1291`).

## Decisões (eram as perguntas em aberto)

Registrar cada uma em `decisoes-repaginacao.md` quando for aplicada (o quê — por quê — o que
custa se estiver errado).

1. **Pista:** sai só na **segunda entrega** do skate em até 3 min depois de ele descer da
   primeira, com espaço na tela e `cruza` sobrando; gasta um `cruza`. Sem loteria. — A pessoa
   insistiu (provocou) e a maior cena do app fica dentro do teto. — Custo se errado: quase
   ninguém descobre a pista; aí trocar por 1 em 3 entregas, ainda pagando `cruza`.
2. **Cara do tonto:** `Humor.ERRO` (espiral) para o chacoalhado e para a bolada; `CONFUSO`
   fica para a confusão de cabeça (troca rápida de janelas). — A cara foi guardada para "zonzo
   de verdade" (`ideias.md`, nota da primeira impressão) e já não tem vermelho. — Custo: muda
   `tests/test_comportamento.py:221-233`; tirar o `[confuso]` das falas de `tonto`; conferir na
   folha.
3. **O recolher paga orçamento e o que está perto espera a ausência:** o que está a até 3
   lados dele não conta como esquecido enquanto a pessoa está por perto; quando ela fica
   ausente (≥ 70 s sem tocar em nada, antes do sonolento dos 90 s), ele arruma o que está perto
   e depois cochila. O que está longe continua sendo recolhido depois de 40 s, só na pausa. O
   GUARDAR e a volta de skate gastam `anda`; sem orçamento, o item espera. — Inverte a regra
   do orçamento ("GUARDAR não gasta"): o recolher é deslocamento que ele começa sozinho. —
   Custo se errado: itens ficam mais tempo no chão.
4. **Saída longa:** fora deste plano até as fases e o ritmo rodarem 2–3 semanas de uso real
   (Parte 3).

## O que este plano faz

**Parte 1 — consertos e base**
1. O recolher não apaga o que a pessoa fez (Task 1).
2. Nada que ele começa sozinho sai com a pessoa digitando (Task 2).
3. O recolher paga orçamento; o que está perto espera a ausência (Task 3).
4. A entrega cancela o micro (Task 4).
5. A pista só na segunda entrega do skate, sem celular (Task 5).
6. Os objetos soltos saem do `Comportamento`, com pegar e largar a **mesma** instância (Task 6).

**Parte 2 — usar o que está na tela**
7. Olhar o que está em volta: micro no lugar, que vale em foco (Task 7).
8. Bola de verdade: entregue e achada perto (Task 8).
9. Livro de verdade: entregue e ao alcance (Task 9).
10. Reação a ser atingido, com rebote (Task 10).
11. Conferência (Task 11).

**Parte 3 — esboço:** saída como estado, canto dele, os outros itens.

## Princípios (valem para toda decisão daqui)

- **Nada novo em foco.** O que ele começa sozinho só sai na pausa (≥ 15 s sem tocar em nada,
  `MEXENDO_S`). "Fora do sorteio" só vale para o que a pessoa provocou **naquele instante**
  (soltou nele, jogou nele, clicou, pediu na bandeja).
- **O alvo é o chão perto dele, nunca o cursor.** Cada item solto é uma janela que pega o
  clique nos próprios pixels (`janela_adereco.py:1-8`; `decisoes-repaginacao.md:32`).
- **O item é da pessoa.** Usar ou guardar não pode perder o que ela fez nem sumir com o item.
  Cancelada, a cena larga o item no chão.
- **Mesmo evento, mesmo peso, mesmo rng.** Usar o item real é variação de uma cena que já
  existe, não entrada nova no sorteio. Com a tela vazia, o caminho de sempre não ganha nenhuma
  chamada ao rng (o rng é um só para diretor, animador, cenas, ocasiões e vizinhos,
  `comportamento.py:220-312`).
- **O `Comportamento` não cresce** (CLAUDE.md §3). Por isso a Task 6 vem antes dos usos.
- **Cena de item dura 4–15 s** (`CENA_MAX_S`, `cenas.py:381`). Adereço na mão tira o app do
  repouso (`comportamento.py:2456`); cena de adereço custa ~12% de um núcleo
  (`decisoes-repaginacao.md:50`).
- **Recompensa sem cobrança:** nada pede, lembra ou conta o que falta.

---

## Task 0: linha de base

**Files:** `ferramentas/simular.py`, `tests/conftest.py`, criar `tests/test_rng_estavel.py`.

- [ ] `python -m pytest tests -q` e anotar.
- [ ] `ferramentas/simular.py` ganha `--itens bola,livro,skate`: solta esses itens do
  inventário no chão no começo. Sem a opção, nada muda.
- [ ] `python ferramentas/simular.py --horas 2`, sementes 1–3, sem e com `--itens`. Anotar no
  fim deste plano ("Números"): eventos por tipo, `anda`/`cruza` por hora, cenas começadas
  durante a digitação (GUARDAR, SKATE, CHAPEU_NOVO, TROCAR_CHAPEU incluídos) e falas digitando.
- [ ] Em `tests/conftest.py`, um `RandomEspiao` (subclasse de `random.Random` que conta as
  chamadas). Em `tests/test_rng_estavel.py`, gravar a contagem de chamadas ao rng de 60 s das
  cenas `BOLA` e `LIVRO` com a tela vazia, semente fixa. As Tasks 8 e 9 não podem mudar esses
  números. (É o teste de "mesmo rng"; a sequência inteira do diretor muda de propósito na Task 5.)
- [ ] Commits: `feat: simular.py --itens (itens do inventário no chão)` e
  `test: contagem de rng das cenas de bola e livro`.

## Task 1: o recolher não apaga o que a pessoa fez

**Files:** `blip_desktop/aderecos.py` (propriedade nova), `blip_desktop/comportamento.py`
(`_esquecido`), `tests/test_inventario.py`.

- `_Pegavel` ganha `guarda_algo` (padrão `False`). Verdadeiro em: `Papel` com texto, `Rabisco`
  com desenho (`pontos` diferente de vazio), `Aviao` com papel dentro (`texto`), `Carta` e
  `CaixaPapelao` com `conteudo` e a caixa embrulhada.
- `_esquecido` não conta item com `guarda_algo`: ele nunca recolhe o que a pessoa fez. Ela
  guarda quando quiser (botão direito).
- [ ] Testes primeiro: papel escrito parado 120 s no chão, em pausa: continua na tela com o
  mesmo texto; papel em branco: é recolhido como hoje; idem rabisco desenhado, carta com item,
  caixa embrulhada.
- [ ] Commit: `fix: ele não guarda (e apaga) papel escrito, rabisco, carta ou caixa com coisas`.

> **Nota da execução:** o teste compara o que a pessoa fez (texto, pontos, conteúdo, embrulho),
> não o `estado_desenho` inteiro: a caixa embrulhada balança (`balanco`) depois de embrulhar.

## Task 2: nada que ele começa sozinho sai com a pessoa digitando

**Files:** `blip_desktop/comportamento.py` (`tick`, `_marco_passo`, `_rede_passo`,
`_atualizar_passo`), `tests/test_inventario.py`, `tests/test_comportamento.py`,
`tests/test_chapeus.py` ou o arquivo de teste do chapéu novo.

- Uma regra só, no `Comportamento`: `pausa = min(self._parado, self.atividade.ocioso) >=
  MEXENDO_S` (15 s, o mesmo dos atos). Sem pausa, não começam:
  - o recolher (`_recolher_passo`);
  - o chapéu novo, a troca do dia e a fala de marco (`:2397-2398`);
  - as falas e a cena pendentes da rede e a pergunta do nome (`_rede_passo`): a pergunta abre um
    balão que pega o foco da janela;
  - a atualização **automática** (`_atualizar_passo`). A atualização que a pessoa pediu na
    bandeja continua imediata.
- O `BUSCAR_CHAPEU` fica como está: o chapéu caiu porque a pessoa jogou ou puxou.
- `_marco_passo`: só marca o marco como comentado se a fala saiu; senão tenta de novo depois de
  `MARCO_GAP_S`.
- [ ] Testes primeiro (cada um com ocioso de **12 s**, que é pausa pelo `em_foco` de 10 s mas
  não pela regra nova, e com 20 s):
  - item esquecido: com 12 s, nenhum GUARDAR; com 20 s, GUARDAR;
  - chapéu novo pendente: com 12 s, nada; com 20 s, `CHAPEU_NOVO`;
  - troca do dia: idem;
  - marco pendente: com 12 s, nada; com 20 s, a fala; com o fôlego barrando, o marco continua
    pendente;
  - pergunta do nome com a rede ligada: com 12 s, nada; com 20 s, a fala;
  - `test_orcamento_hora.py` continua verde.
- [ ] `simular.py`, sementes 1–3: nenhuma dessas cenas começada digitando.
- [ ] Commits: `fix: recolher, chapéu novo, troca do dia e marco esperam a pausa`,
  `fix: pergunta do nome e pendências da rede esperam a pausa`,
  `fix: marco não se perde quando o fôlego barra a fala`.

> **Nota da execução:**
> - A atualização automática entrou no segundo commit (`... e atualização automática esperam a
>   pausa`). O `Comportamento` não sabia se a procura foi pedida: o `Atualizador` guarda
>   `manual` e o app passa `pedida=at.manual`; sem o parâmetro vale "pedida" (a cena imediata
>   de hoje).
> - As falas da rede que respondem ao que a pessoa acabou de fazer (abrir carta, rasgar presente,
>   fechar o rabisco, escolher o nome, resultado do envio) são `provocada=True` e não esperam a
>   pausa (decisão registrada).
> - Testes existentes que contavam com a cena logo que ele ficava livre ganharam a espera de
>   15 s: `test_setima_cutucada_da_bone`, `test_pendente_que_ja_esta_na_tela_sai_da_fila`,
>   `test_pendente_que_ja_esta_na_cabeca_conta_como_feito`,
>   `test_chapeu_novo_cancelado_vai_para_a_cabeca` e a fixture do `test_correio.py` (20 s sem
>   tocar em nada). `test_arremesso_conta_e_comenta_marco` e `test_um_marco_por_vez_com_folga`
>   ganharam a fala do marco no banco: sem ela o marco agora fica pendente (é o conserto).
> - `simular.py` depois: nenhuma dessas cenas começada digitando. Sobrou uma `OCASIAO` de
>   programa (`app_editor`) na semente 1 com itens: as ocasiões usam o foco de 10 s, não a pausa
>   de 15 s (fora da lista desta task; ver Task 11).

## Task 3: o recolher paga orçamento; o que está perto espera a ausência

**Files:** `blip_desktop/comportamento.py` (`_esquecido`, `_recolher_passo`),
`tests/test_inventario.py`, `tests/test_skate.py`.

- Constantes: `PERTO_L = 3.0` (lados) e `ARRUMA_S = 70.0` (sem tocar em nada; menor que o
  `SONOLENTO_S` de 90 s).
- O que está a até `PERTO_L` dele só conta como esquecido com a pessoa ausente há `ARRUMA_S`.
  Ele arruma o que está perto e cochila em seguida (o sono continua só pela ociosidade).
- O que está longe continua: 40 s parado, na pausa (Task 2).
- O GUARDAR e a volta de skate antes de guardar gastam um `anda` do orçamento
  (`self.diretor.orcamento`, mesma agitação e economia). Sem orçamento, o item espera.
- [ ] Testes primeiro:
  - bola a 2 lados, pausa de 40 s: continua no chão; ausência de 75 s: GUARDAR;
  - bola a 6 lados, pausa de 50 s: GUARDAR;
  - `anda` esgotado: nenhum GUARDAR até o orçamento voltar;
  - skate esquecido com a volta sorteada e `anda` esgotado: nada começa.
- [ ] `decisoes-repaginacao.md`: a decisão 3 deste plano.
- [ ] Commit: `feat: recolher paga orçamento e o que está perto espera a pessoa sair`.

> **Nota da execução:** os testes ficaram todos em `tests/test_inventario.py`, ao lado dos
> testes do recolher que já existiam (o `test_skate.py` só testa o `skate.py` puro). O chapéu
> esquecido que ele veste pelo recolher (`_buscar` dentro do `_recolher_passo`) também paga um
> `anda`; o `BUSCAR_CHAPEU` do chapéu que caiu (jogado ou puxado) continua de graça.

## Task 4: a entrega cancela o micro

**Files:** `blip_desktop/comportamento.py` (`_pode_receber` e as entregas), `tests/test_skate.py`,
`tests/test_inventario.py`.

- Se a cena ativa é um **micro** (categoria `MICRO` do `diretor`), a entrega cancela o micro
  (`diretora.cancelar("entrega")`) e segue. Ato e cena de item continuam bloqueando como hoje.
- [ ] Testes primeiro: skate entregue durante um `PISCADELA`: começa `SKATE`, sem
  `skate_depois`; durante uma `BOLA`: `skate_depois`, como hoje.
- [ ] Commit: `fix: entregar durante um micro interrompe o micro`.

## Task 5: a pista só na segunda entrega do skate (C7)

**Files:** `blip_desktop/diretor.py` (`CATALOGO`), `blip_desktop/skate.py` (quando vira pista),
`blip_desktop/cenas.py` (`_pista`), `blip_desktop/comportamento.py` (`_entregar_skate`,
`pode_pista`), `falas_desktop.md`, `tests/test_pista.py`, `tests/test_diretor.py`.

- Sai a `Entrada(E.PISTA, ...)` do `CATALOGO`. A cena fica.
- Regra (decisão 1): a entrega do skate vira `PISTA` se ele desceu de uma volta de skate
  entregue há até 3 min, se a tela tem espaço (`pode_pista` adaptado ao skate entregue) e se há
  `cruza` no orçamento; a pista gasta um `cruza`. Senão, `SKATE`. A conta do "desceu há
  quanto" fica no `skate.py`, puro.
- A cena usa o **skate entregue** (`montar_skate` e `desmontar_skate`) e termina com o skate no
  chão, ao lado dele, não no inventário.
- Sem celular: a caixa da pista cai do céu e ele olha para cima.
- Falas (§4.1), reler todos os `pista_*`:
  - `pista_pede` sai (ou vira gesto sem fala);
  - `pista_chegou`: tirar o que supõe pedido ("Minha encomenda.", "Nem deu tempo de reclamar do
    atraso.");
  - `pista_fim`: tirar "O skate volta pra gaveta." (o skate fica no chão).
- Tirar uma entrada do `CATALOGO` muda o sorteio com semente: testes de distribuição do diretor
  podem mudar de número. Rodar o `simular.py` e anotar antes e depois.
- [ ] Testes primeiro:
  - 10 h de diretor com o skate no inventário: nenhuma `PISTA`;
  - primeira entrega: `SKATE`; segunda, 1 min depois de descer, com espaço e `cruza`: `PISTA`
    com o skate entregue, e no fim o skate está no chão;
  - segunda entrega 5 min depois, ou sem `cruza`, ou sem espaço: `SKATE`;
  - nenhuma cena segura `"celular"`.
- [ ] `decisoes-repaginacao.md`: a decisão 1.
- [ ] Commit: `feat: pista só na segunda entrega do skate (fora do sorteio e do celular)`.

> **Nota da execução:**
> - A volta da pista não conta como "primeira entrega" (`entregar(..., primeira=False)`): a
>   entrega seguinte volta a ser `SKATE`, e só a próxima depois dela vira pista de novo.
> - Na cena, depois de abrir a caixa ele anda até o skate entregue e sobe (`_ate_o_skate`, a
>   caminhada da cena SKATE copiada em vez de extraída, para não mexer no `_skate`). O
>   `montar_skate_do_inventario` e o `guardar_skate_dos_pes` saíram (sem uso).
> - Testes que mudaram: o `test_pista.py` começava a pista por `encenar` com o skate no
>   inventário e esperava o celular e o skate de volta ao inventário; agora larga o skate ao
>   lado e marca a entrega. Saiu `test_sem_skate_no_inventario_nao_pede_pista` (entrou
>   `test_pista_fora_do_sorteio`). O `test_maos_seguram.py` deixou de medir o celular (nenhuma
>   cena segura mais).
> - O `pista_*` continua no fôlego como fala dele (o prefixo `pista_` é também o das pistas de
>   chapéu, `pista_<chapeu>`).

## Task 6: os objetos soltos saem do `Comportamento`

**Files:** criar `blip_desktop/objetos.py` e `tests/test_objetos.py`; mexer em
`blip_desktop/comportamento.py` e `blip_desktop/aderecos.py` (um método quieto no `Livro`).
Nenhum teste existente muda.

**Por quê:** as decisões dizem que o resto de chapéu e pipa "sai depois, junto com os objetos
soltos" (`decisoes-repaginacao.md:146`, `:159`), e tudo que vem a seguir mexe nisso.

- **Vai para `objetos.py`** (Python puro, sem PySide6):
  - o registro: `_Solto`, `soltar`, `solto`, `recolher`, `sumir_solto`, os ids **e o
    `_arrasto`** (toda remoção de solto limpa o arrasto: `comportamento.py:806`, `:911`,
    `:1148`, `:1364`);
  - os esquecidos (`_esquecido`, `_contar_esquecidos`, `item_esquecido`, `ainda_esquecido`,
    `zerar_esquecido`), com o que vem de fora (área, lado, linha da pipa, pipa do Blip, posição
    dele, ocioso) por parâmetro;
  - os reservados e o `nomes_fora`;
  - a mão: `_NaMao`, `segurar`, `guardar`, `largar` e o passo do aparecer e sumir.
- **Fica no `Comportamento`:** física do Blip, falas, correio (pôr dentro, espalhar, embrulhar,
  desdobrar), skate nos pés, pipa, o tempo do recolher (`_recolher_em`, `_recolhendo`) e o laço
  dos soltos de `_aderecos_passo` (`:1388-1407`), que mistura física, falas, correio, susto e
  sumiço: ele passa a andar pelo registro do `Objetos`.
- **Os nomes antigos viram propriedades** (`_soltos`, `_mao`, `_reservados`, `_arrasto`, com
  setter onde os testes atribuem) que leem o `Objetos`. Assim as 43 linhas de teste que usam
  esses nomes (`test_correio.py` 24, `test_inventario.py` 10, `test_pista.py` 3, outras 6)
  continuam iguais.
- **O rng:** as chamadas ao rng ficam nas mesmas linhas e na mesma ordem (`:488`, `:732-734`,
  `:1370`). Conferir com o `test_rng_estavel.py` e com o `simular.py`.
- **Em pedaços**, suíte verde e um commit a cada um: (a) esquecidos, (b) registro e arrasto,
  (c) reservados e `nomes_fora`, (d) mão.
- **Novo** (as Tasks 8 e 9 precisam):
  - `pegar_do_chao(ident, qual) -> dict | None`: a instância sai da tela e vai para a mão **sem
    ser recriada**; os avisos pendentes do objeto são esvaziados (como o `empinar` faz,
    `:1064`); o nome entra nos reservados; a mão desenha o estado da instância;
  - `largar_no_chao(x) -> int | None`: a mesma instância volta como solto do inventário, no
    chão, ao lado dele;
  - `perto(nome, x, alcance) -> int | None`: item do inventário daquele tipo, parado no chão,
    não pego, não sumindo, dentro do alcance;
  - no fim de cena (`_limpar_aderecos`), o item **real** que estiver na mão é largado no chão,
    não guardado. O adereço do bolso continua sumindo encolhendo;
  - `Livro.abrir_quieto(sim)`: abre ou fecha sem pulinho e sem aviso de fala. Nunca usar
    `Livro.clicar` nem `alternar` numa cena (`aderecos.py:346-354`): eles enfileiram
    `livro_abriu` e dão um pulinho, e ele comentaria um clique que ninguém deu.
- [ ] Testes primeiro (`test_objetos.py`):
  - pegar e largar devolvem o mesmo objeto (`is`): o livro continua aberto, o papel com o mesmo
    texto;
  - com o item na mão, o nome está em `nomes_fora`;
  - `perto` ignora o que está no ar, pego, sumindo ou fora do alcance;
  - cena cancelada com o livro da pessoa na mão: o livro fica no chão, não volta ao inventário;
  - `abrir_quieto` não gera aviso nem muda `vy`.
- [ ] Conferir com `ferramentas/folha.py` que a bola e o livro na mão são o mesmo desenho do
  chão, encaixados no `PEGA`.
- [ ] Commits: `refactor: esquecidos saem do Comportamento (objetos.py)`, `refactor: registro e
  arrasto dos objetos em objetos.py`, `refactor: reservados e nomes_fora em objetos.py`,
  `refactor: a mão em objetos.py`, `feat: pegar e largar a mesma instância do chão`.

> **Nota da execução:**
> - Os pedaços (a) e (b) saíram nessa ordem, mas o `Objetos` já nasceu dono do dicionário dos
>   soltos no (a) (os esquecidos andam por ele); o (b) trouxe os ids, `soltar`/`solto`/
>   `recolher`/`sumir` e o arrasto. As 10 repetições de "apaga o solto e, se era o do arrasto,
>   o arrasto acaba" viraram `objetos.tirar(ident)` e `objetos.soltar_arrasto(ident)`. O
>   `recolher` continua sem mexer no arrasto (como antes).
> - O `_nome_menu` virou `objetos.nome_menu`; o `Objetos.nomes_fora` não sabe do chapéu na
>   cabeça (o `Comportamento` junta).
> - Fora do plano, para a instância nunca se perder: `segurar` outra coisa, `largar` (chutou) e
>   `pegar_do_chao` com o item da pessoa na mão largam ele no chão antes; `guardar` com ele na
>   mão encolhe e o devolve ao inventário (o nome sai dos reservados quando some).
> - `largar_no_chao(x=None)`: solta da altura da mão (cai e assenta pela física do item), em
>   `x` ou embaixo da mão, dentro da área. O id volta novo.
> - O estado da mão é o `estado_desenho` da instância sem o que só vale no chão (`solto`,
>   `inclina`, `deitado`) e com o `angulo`; a cena mexe nele como mexe no do bolso.
> - Conferido na folha (script de conferência fora do repositório, imagens em
>   `ferramentas/saida/t6/`): bola e livro (aberto e fechado) na mão são o desenho do chão,
>   no mesmo tamanho, no `PEGA`.

## Task 7: olhar o que está em volta (micro no lugar)

**Files:** `blip_desktop/diretor.py` (`Evento.OLHAR_ITEM`, micro, grupo `olhar`, `fica`),
`blip_desktop/cenas.py`, `blip_desktop/comportamento.py` (`_contexto`: permitido só com item
perto), `tests/test_diretor.py`, `tests/test_cenas.py`.

- Micro novo: com um item do inventário parado no chão a até `PERTO_L` dele, ele olha para o
  item um instante; com o livro aberto, espia de canto. **Só olhar**: sem andar, sem fala e sem
  mexer no item (empurrar a bola com o pé seria movimento na tela em foco).
- É `fica`, então vale em foco. Com a Task 3, o que está perto fica no chão enquanto a pessoa
  trabalha, e é aí que ele aparece.
- Sem item perto, ele não está nos `permitidos`. O `_pode` filtra antes do sorteio
  (`diretor.py:210-222`), então com a tela vazia os pesos e o sorteio ficam idênticos.
- Peso baixo (4–6, como o `TIQUE`) para não virar tique.
- [ ] Testes primeiro:
  - sem item: `OLHAR_ITEM` fora dos `permitidos`; 2 h de diretor com a mesma semente dão a mesma
    sequência com e sem a entrada nova no `CATALOGO`;
  - bola a 2 lados, 1 h em foco: `OLHAR_ITEM` aparece, nenhum evento `anda` ou `cruza`, e a
    bola não se mexe.
- [ ] Commit: `feat: ele olha o item parado perto dele (micro no lugar)`.

## Task 8: bola de verdade

**Files:** criar `blip_desktop/usos.py` e `tests/test_usos.py`; mexer em `blip_desktop/cenas.py`
(`_bola`), `blip_desktop/animacao.py` (o gesto da embaixadinha, se não houver),
`blip_desktop/comportamento.py` (entrega: uma chamada no `soltar_solto`), `tests/test_cenas.py`,
`falas_desktop.md`, `blip_desktop/folego.py`.

- **`usos.py`** (puro): `ENTREGA = {"bola": Evento.BOLA, "livro": Evento.LIVRO}` e o pedido da
  cena (o item entregue, pego uma vez). Skate e pipa **ficam como estão**: na falha, o skate
  diz `skate_depois` e para (`comportamento.py:1097`) e a pipa cai para as falas comuns
  (`:797`); o pedido do skate é lido pela cena com `skate_largado()` (`cenas.py:712`) e o da
  pipa é consumido uma vez (`comportamento.py:1053`).
- **Entrega:** solta devagar encostado nele e `_pode_receber()` → pedido + `BOLA`. Fora do
  sorteio e do orçamento: a pessoa provocou.
- **A cena `BOLA` escolhe o jeito no começo, pelo estado (sem rng):**
  - **entregue:** pega a bola da pessoa (`pegar_do_chao`), faz 3–8 embaixadinhas (a bola sobe e
    desce no pé dele; o número sai do rng só neste caminho), chuta pelo chão para o lado com
    mais espaço e corre atrás como hoje. No fim, **larga a bola no chão**;
  - **achada** (o sorteio normal da `BOLA`, mesmo peso, `anda`): se há
    `perto("bola", x, BOLA_ALCANCE_L = 6 lados)`, anda até ela e chuta, em vez de tirar do
    bolso. No fim, larga;
  - **do bolso:** como hoje, sem nenhuma chamada nova ao rng.
- Os três cabem em 4–15 s.
- **Embaixadinha:** se o `animacao.py` não tiver gesto de levantar o pé, criar um (curto, com
  antecipação) e conferir na `folha.py`.
- **Falas (§4.1):** a tabela diz que `bola` é "chutou pelo chão, correu atrás e **pegou de
  volta**", e há "Chutei.| Corri atrás.| Peguei.". Nos jeitos entregue e achada ele não pega.
  - `bola_chao` (achada e entregue terminam com a bola no chão): sozinho, entra no `SOZINHO`;
  - `bola_embaixadinha` (depois das embaixadinhas; se disser quantas, o número vem do código
    com `{quantos}`): provocado, fora do `SOZINHO`;
  - 6 a 8 falas cada, na voz da Bíblia; reler `bola` e `inv_bola` contra os três jeitos e
    anotar na tabela "Quando ele diz".
- [ ] Testes primeiro:
  - bola do inventário solta devagar encostado nele: começa `BOLA`, a bola usada é a mesma
    instância, no fim ela está no chão e não no inventário;
  - bola do inventário parada a 4 lados (perto, que a Task 3 deixa no chão): a `BOLA` do sorteio
    vai até ela (nenhuma `Bola` nova);
  - a 10 lados: bola do bolso;
  - clique no meio: a bola da pessoa fica na tela;
  - ponta a ponta: bola largada a 2 lados, 60 s digitando, depois pausa com semente que sorteia
    `BOLA`: ele usa a bola da pessoa (não foi guardada antes);
  - `test_rng_estavel.py` verde (o caminho do bolso não mudou);
  - os três jeitos duram 4–15 s.
- [ ] Commit: `feat: bola de verdade (entregue e achada perto), largada no chão no fim`.

> **Nota da execução:**
> - Ele não tem pé: as "patinhas" do desenho são as mãos em repouso. A embaixadinha é um toque
>   da mão do lado (`Animador.toque(lado)`: recua para dentro e para baixo em 80 ms e dá um
>   peteleco para fora e para cima), sem mexer no `corpo.py`. A bola é jogada para cima e
>   rebatida pela física dela, à altura da mão (`TOQUE_ALTO_L`), 1 lado de altura por toque.
>   Conferido numa tira de quadros (`ferramentas/saida/t6/embaixadinha.png`).
> - O `ENTREGA` só tem a bola nesta task; o livro entra na Task 9 (senão a entrega do livro
>   começaria a cena do livro do bolso).
> - A cena virou `_bola` (escolhe pelo estado) + `_bola_do_bolso` (o código de antes, mesmas
>   chamadas ao rng na mesma ordem: `test_rng_estavel.py` verde) + `_bola_achada` +
>   `_bola_entregue`, com o "corre atrás" num ajudante (`_correr_atras`) usado pelos três.
> - `bola_embaixadinha` sai sempre que ele deu 3 toques ou mais (provocada), logo depois do
>   chute pelo chão; aí o fim não diz `bola_chao` (uma fala por cena).
> - Os testes ficaram no `tests/test_usos.py` (os da cena também), não no `test_cenas.py`.

## Task 9: livro de verdade

**Files:** `blip_desktop/usos.py`, `blip_desktop/cenas.py` (`_livro`), `tests/test_cenas.py`,
`falas_desktop.md`.

- `LIVRO` é `fica` no `CATALOGO`: ele **não anda** até um livro longe. Usa o da pessoa só
  **entregue** ou **ao alcance** (`perto("livro", x, 1 lado)`: vira e pega, sem andar).
- Lê **esse** livro (a cena de hoje com a instância). Fechado, abre com `abrir_quieto`.
- No fim, devolve **no estado em que achou** (aberto ou fechado). Hoje a cena fecha o livro no
  fim (`cenas.py:478`): isso só vale para o livro do bolso.
- **Falas:**
  - `livro_entregue` (começo da leitura do livro entregue): provocado, fora do `SOZINHO`,
    6 a 8 falas;
  - `livro` e `livro_cochilo` continuam valendo (ele está lendo de verdade). "Capítulo três."
    só fica enquanto não houver marcador de leitura.
- [ ] Testes primeiro:
  - livro solto devagar encostado nele: `LIVRO` com a mesma instância; aberto continua aberto no
    fim, fechado continua fechado;
  - livro a 3 lados: livro do bolso;
  - cancelado: o livro da pessoa fica no chão;
  - nenhuma fala `livro_abriu` ou `livro_fechou` durante a cena;
  - `test_rng_estavel.py` verde.
- [ ] Commit: `feat: livro de verdade (entregue ou ao alcance)`.

> **Nota da execução:**
> - A leitura virou `_ler` (o miolo de antes, mesmas chamadas ao rng: `test_rng_estavel.py`
>   verde); o livro do bolso continua fechando e guardando, o da pessoa (`_livro_da_pessoa`)
>   vira para ele, pega sem andar, abre quieto se estava fechado e, no fim (ou cancelado no
>   meio, pelo `finally`), volta ao estado em que achou e é largado no chão.
> - `livro_entregue` sai logo que ele abre o livro entregue; aí o fim não diz `livro` (uma
>   fala por cena; o cochilo continua com a dele).
> - Os testes ficaram no `tests/test_usos.py`.

## Task 10: reação a ser atingido

**Files:** `blip_desktop/usos.py` (`atingiu(...)`), `blip_desktop/comportamento.py` (uma chamada
no laço dos soltos, ao lado do `_skate_passando`), `blip_desktop/animacao.py` (abaixar),
`falas_desktop.md`, `tests/test_usos.py`, `tests/test_comportamento.py`.

- **Uma reação por arremesso**, não por passagem: a regra do `skate.susto` zera quando o objeto
  se afasta 1 lado (`skate.py:67-68`), e a bola voltando da parede reagiria de novo. O
  `atingiu` marca o arremesso (o solto guarda que já acertou desde que foi solto) e só zera
  quando a pessoa pega o item de novo.
- **Rebote:** no instante do acerto, a bola recebe um impulso de volta (`chutar` com o `vx`
  invertido e amortecido, um pouco para cima), e o livro também volta (`vx` invertido e
  amortecido). Sem isso ele diria "Ai." com a bola atravessando o corpo.
- Por item:
  - **bola:** tonto curto com `Humor.ERRO` (decisão 2);
  - **livro:** "Ai." e olha de onde veio (olhar, sem andar). Consumir o aviso `livro_bateu`
    desse mesmo impacto, senão ele diria "Ai.| Não doeu em mim." logo depois;
  - **avião:** abaixa (o agachar da antecipação do pulo, ou um gesto novo no `animacao.py`),
    sem fala; o avião passa por cima;
  - **skate:** o susto de hoje, sem mudança;
  - **tinta:** como hoje (a mancha vai para o chão ao lado, `comportamento.py:1226`).
- **Tonto chacoalhado** passa para `Humor.ERRO` também (decisão 2): tirar o `[confuso]` das
  falas de `tonto`, atualizar `tests/test_comportamento.py:221-233`, conferir na folha a
  espiral com o `REVIRAR`.
- Tudo no lugar, provocado: fora do orçamento. Só acordado, sem tela cheia, sem outra reação em
  curso. Em reunião, só a cara (o `dizer` já cala).
- Fala com chance (`_falar_solto`, 0,5): `atingido_bola`, `atingido_livro`, 6 a 8 falas cada,
  provocadas (fora do `SOZINHO`), com a marca de cara batendo com a cara do código (§4.1.2).
- [ ] Testes primeiro:
  - bola jogada rápido nele: uma reação e a bola volta; a mesma bola voltando da parede: nada
    novo; jogada de novo pela pessoa: reage de novo;
  - devagar: nada; dormindo: nada;
  - livro jogado nele: uma fala no máximo (sem `livro_bateu` junto);
  - skate: `test_skate.py` verde sem mudança.
- [ ] Commits: `feat: reação a item jogado nele (bola, livro, avião), com rebote` e
  `feat: tonto com a cara de espiral (chacoalhado e bolada)`.

> **Nota da execução:**
> - "Uma reação por arremesso": o solto ganhou `lancado` (a pessoa soltou um item do
>   inventário; acaba quando ele acerta o Blip, para ou é pego de novo). O chute dele numa
>   cena não arma `lancado`, então a bola da cena da bola nunca dá bolada nele.
> - `usos.atingiu` é puro: bola e livro acima de `ATINGE_VEL` (500 × k; a entrega é até 300)
>   com o centro dentro da cabeça (folga de 0,15 lado); avião voando, na altura da cabeça e
>   vindo para ela a até 1,2 lado (ele abaixa antes).
> - O rebote acontece mesmo dormindo ou numa cena (física: nada atravessa o corpo); a reação
>   não. O livro marca `sem_bateu_ate` (2 s) e o `_tratar_avisos` ignora o `livro_bateu`
>   desse impacto. Nos arremessos dos testes o livro não chegou a dar `livro_bateu`; o
>   consumo tem teste direto.
> - Livro: `SURPRESO` 0,8 s e olha para trás do caminho dele. Avião: `Animador.abaixar` (agacha
>   como a antecipação do pulo, mais fundo, 0,9 s), sem fala. Conferido em tiras de quadros
>   (`ferramentas/saida/t6/atingido_bola.png`, `atingido_aviao.png`).
> - Com a fala de tirar do inventário (`inv_livro`) ainda no ar, a de atingido não sai (a
>   folga do `_falar_solto`).
> - A regra 4.1.2 do `CLAUDE.md` usa o tonto com `confuso` como exemplo; o exemplo ficou
>   velho (o código põe `ERRO`). Não mexi no `CLAUDE.md`.

## Task 11: conferência das Partes 1 e 2

- [ ] `python ferramentas/simular.py --horas 2`, sementes 1–3, sem e com `--itens`:
  - `anda`/`cruza` por hora não subiram em relação à Task 0;
  - nenhuma cena começada por ele durante a digitação;
  - anotar os números em "Números", no fim deste plano.
- [ ] `ferramentas/folha.py`: bola e livro na mão (mesmo desenho do chão), embaixadinha, o
  abaixar, a cara de tonto. Olhar as imagens geradas.
- [ ] Reler em voz alta todas as falas de `bola*`, `livro*`, `atingido_*`, `tonto` e `pista_*`
  contra a cena (§4.1). Atualizar a tabela "Quando ele diz" do `falas_desktop.md` com o estado
  de cada gatilho novo.
- [ ] `docs/ARQUITETURA.md`: `objetos.py` e `usos.py`.
- [ ] `ideias.md`:
  - a tabela "Cortado" vai para "Descartadas";
  - a lista "Para depois" e as "Ideias da segunda revisão" vão para "Para depois", agrupadas
    pelos planos novos propostos;
  - o C7 sai da lista do orçamento.
- [ ] `decisoes-repaginacao.md`: as decisões 1–3 e o que mais não for óbvio.
- [ ] Deixar para o dono, sem travar: conferir no app de verdade com `python
  ferramentas/admin.py` (entregar bola e livro, jogar a bola nele, segunda entrega do skate).
- [ ] `python -m pytest tests -q` verde.

> **Nota da execução:**
> - Números em "Números", no fim. Nenhuma cena começada digitando; com itens, o anda do
>   catálogo caiu; sem itens, a média de 9 sementes subiu um pouco (3,4→3,8 anda/h,
>   0,5→0,8 cruza/h), explicado pela PISTA sair dos pesos dos atos. Dois `fix:` saíram daqui: o
>   comentário de programa e rotina espera a pausa de 15 s (era o `app_editor` digitando), e o
>   `simular.py` conta GUARDAR e PISTA no orçamento.
> - Conferência visual sem a `folha.py` de cena (ela só sabe começar cenas pelo sorteio): um
>   script de conferência fora do repositório usa o `_quadro_tela` da folha e gera tiras de
>   quadros em `ferramentas/saida/t6/` (bola e livro na mão, embaixadinha, bolada com a
>   espiral, o abaixar do avião).
> - Falas relidas contra as cenas: `bola` agora é só a do bolso (a tabela diz); `bola_chao`,
>   `bola_embaixadinha`, `livro_entregue`, `atingido_*` têm a linha na tabela com o estado;
>   `tonto` sem `[confuso]`; `pista_*` batem com a caixa caindo do céu e o skate ficando no
>   chão.
> - Fica para o dono, no app de verdade (`python ferramentas/admin.py`): entregar bola e
>   livro, jogar bola, livro e avião nele, a segunda entrega do skate.

---

## Parte 3 — esboço (depois das fases e do ritmo do plano de continuidade)

### Saída como estado (`saida.py`) — só depois de 2–3 semanas das fases e do ritmo
- **Não é cena.** Uma cena ativa trava ocasiões, rotina, cartas e o sono
  (`comportamento.py:2385`, `:2215`).
- **Quando:** não dá para esperar "2 min ausente e ainda acordado": aos 90 s ele já fica
  sonolento. A saída **toma o lugar** da passagem para sonolento: com ausência real, às vezes,
  em vez de ficar sonolento, ele sai pela borda mais perto (um `cruza`). No máximo 1–2 vezes
  por dia; nunca no calmo.
- **Enquanto está fora:** no lugar dele, um bilhete desenhado no chão (sem texto no desenho).
  Clicar chama ele de volta; o botão direito abre o inventário (hoje o inventário só abre na
  cabeça dele, `janela.py:88`). O "Chamar o Blip" da bandeja já traz de volta; a dica da
  bandeja mostra que ele saiu (texto na tabela de textos). O estado "fora" não vai pela rede
  (C5).
- **Volta:** se a pessoa ainda não voltou, em 3–10 min, subindo espiando no lugar (como a volta
  da tela cheia), e pode dormir em seguida. Se ela voltou antes, ele espera a próxima pausa e
  volta espiando, nunca no instante do toque. Reunião, tela cheia, "não incomodar" e "sossegar"
  seguram a volta. Às vezes traz alguma coisa e mostra na mão (some encolhendo, como o café).
- **Falas:** `saida_volta` ("Fui ali.") e `saida_volta_coisa`, separadas. A volta dele e o
  reencontro do ritmo não podem cair juntos.
- **Opção** para desligar, desligada no calmo.

### Canto dele (planta, coleção)
- Fora do inventário: planta não é para jogar.
- Desenho **parado e transparente ao clique** (como as manchas), escondido em tela cheia e no
  atalho, salvo na `Memoria`. Nada que anime sozinho (`comportamento.py:2454`). Como é
  transparente ao clique, não se arrasta: o lado (esquerda ou direita) se escolhe na bandeja.
- **Planta:** cresce em dias de uso. Sem uso, só espera: nunca murcha, nunca pede água.
- **Coleção:** o que ele traz das saídas e os presentinhos (E1), sem contagem e sem "faltam".
- Opção para desligar o canto.

### Os outros itens
Só depois da decisão sobre o correio (C9) e da progressão (continuidade Task 4: caixa, papel,
carta, rabisco e embrulho chegam juntos no dia 10).
- **Avião** entregue: joga de volta pelo chão da tela, longe do cursor; achado perto: relança do
  chão (`decisoes-repaginacao.md:36`). `aviao_longe` diz "Eu dobrei.": gatilho próprio.
- **Caixa:** entra e espia pela fresta. Trava o "mandar" com ele dentro (`aderecos.py:1470`).
- **Papel em branco** pode virar avião. **Papel com texto e carta:** ele olha, vira de lado e
  devolve sem abrir.
- **Rabisco:** olha com a lupa e dá um veredito que não diz o que tem no desenho (§2).
- **Balão:** segura o fio e anda leve, só no chão e dentro do `anda`. Se não alcança o balão no
  teto, tenta, desiste e dá de ombros.
- **Embrulho:** o presente fica ao lado dele, nunca perto do cursor.
- **Equilibrar na cabeça** (C3 da revisão): um item solto em cima dele fica equilibrado; ele
  olha vesgo para cima; no clique ou na pausa, deixa cair de lado. Precisa da cabeça dele como
  apoio na física dos soltos.
- **Combinações** (ideia 6 do `ideias.md`): a bola derruba o livro, o avião bate no balão.

---

## Ideias da segunda revisão (vão para "Para depois" do `ideias.md` na Task 11)

Cada uma passou pelo teste do escritório na revisão; esforço P/M/G. Agrupadas pelo plano novo
que a revisão propôs.

**Plano "Vida no lugar"** (o que mais rende: vale em foco)
- **A1 Repertório mudo (P):** três micros novos no lugar: pensar (olha para cima com a cara
  `pensando`, sem balão), suspirar (`Efeito.SUSPIRO`) e balançar cantarolando sem som.
- **A2 Piscada lenta (P):** com o cursor parado perto, às vezes fecha os olhos bem devagar; mais
  vezes no vínculo "apegado".
- **A3 Posturas de descanso (M):** sentado, de bruços, encostado; troca a cada 10–20 min.
- **A4 Antenas que contam o dia (P):** em pé de manhã, uma caída depois do almoço; o café
  levanta. Sem parecer a cara `indisposto`.
- **A5 Atenção de canto (P):** quando a janela da frente muda, olha para ela uma vez; no máximo
  um olhar a cada 1–2 min. Só o retângulo que já é lido.
- **A6 Cuidado de si (P):** ajeita o chapéu (só com chapéu), lustra o visor.
- **A7 Expediente junto (G):** depois de ~25 min de foco, na pausa pega o livro e lê quieto ao
  lado; precisa de repouso com adereço parado.
- Junto: o repouso com adereço parado na mão (`comportamento.py:2456`).

**Plano "Brinquedos e raros"**
- **C1 Rodinha do mouse (P):** girar em cima dele gira as antenas; rápido demais, fica tonto.
- **C2 Cócegas (P):** cursor indo e voltando rápido em cima dele, sem clicar: ele treme feliz.
- **C6 Pontos secretos (P):** ponta da antena, pé, LED: cada um responde de um jeito.
- **C5 Soluço (P–M):** raro, só na pausa; a pessoa cura com um susto ou um clique.
- **F1 Visitante (P–M):** uma joaninha de pixel pousa na antena, ele fica vesgo, ela vai embora.
- **F2 Espirro (P):** o chapéu voa e ele vai buscar (gasta `anda`; gatilho próprio).
- **F3 Datas pequenas (P):** 1º de abril (dorme de mentira e pisca), sexta-feira 13, dia 256,
  solstícios, bolinho nos marcos de convivência.

**Plano "Afazeres dele"**
- **B1 Jeitos de passear (P):** pé ante pé, marchando, saltitando, de costas.
- **B2 Ginástica dele (P–M):** na pausa depois de muito foco, polichinelos; nunca manda a pessoa
  levantar.
- **B3 Pescaria (M):** pesca um 0, um 1, um pixel, uma meia; mostra e solta.
- **B4 Proezas que dão errado (M):** blocos que caem, malabarismo, pião.
- **B5 Bolhas (P):** abana uma varinha; as bolhas ficam dentro do quadro dele.
- **B6 Assiste junto (M):** com player de vídeo local na frente, senta e assiste quieto.
- **B8 Consequências que ele resolve depois (M):** antena torta depois de um arremesso forte,
  que ele desentorta na pausa; sacode a poeira; lava a caneca.

**Plano "Itens 2"** (depois da progressão)
- **D1 Ioiô (M)**, **D2 Cobertor (P–M**, entregue com ele dormindo, ele se cobre),
  **D3 Cubo mágico (M**, precisa do inventário guardar o estado do item),
  **D4 Lanterna (P**, leitura depois das 22h), **D5 Óculos e fones (M**, acessórios da arara).

**Plano "Lembranças"**
- **F4 Sonha com o dia (P–M):** o sonho mostra o último item que ele usou (o `usos` avisa).
- **E1 Presentinho (M):** raro, ele deixa um achado ao lado; vai para a coleção.
- **E2 O dia dele (M):** na bandeja, três linhas sobre o dia **dele** ("2 cafés. 1 voo.").
- **E3 Álbum (M):** fotos só do desenho dele em momentos marcantes, nunca da tela.
- **F5 Manias que nascem do uso (M):** contadores liberam jeitos novos sem aviso.

**Top 10 da revisão por vida/esforço:** A1, A2, C1+C2+C6, A6, B1, A5, F2, C5, F4, B8.
**Por marco:** semana 1 = A1, A2, A6, C1/C2/C6, B1, C4 + bola e livro entregues (este plano);
mês 1 = fases e vínculo, A3, A5, B8 com F2, F4, B2, D1, D2, E2; mês 3 = F5, E1, E3, D3, D5, F1,
F3, A7, B3, B6.

---

## Cortado (vai para "Descartadas" do `ideias.md` na Task 11)

| Ideia do rascunho 1 | Por quê |
|---|---|
| Consertar um pixel "torto" | Pane fingida no monitor da pessoa. "Falso erro, glitch e HAL saíram de vez… fingir pane vira chamado para a TI" (`decisoes-repaginacao.md:134`) |
| Carta aberta e lida | Ou mostra o texto da pessoa num balão (tela compartilhada), ou finge ler: espionagem (§1.3; F1, `carta_lida`) |
| Rabiscar o papel, dobrar papel com texto | Estraga o que a pessoa escreveu (`escrever_papel`, `comportamento.py:1521`) |
| Mancha de tinta no corpo | Contradiz o desvio da tinta (`comportamento.py:1226`) e as falas "Quase."/"Errou."; lê como sujeira em tela compartilhada |
| Assinar mancha no chão | Pouco ganho e perto do "carimbar adesivo", descartado como intrusivo |
| Varrer a mancha; a vassoura limpar de verdade | A mancha some sozinha em 7 s (`manchas.py:8-9`); fazer ela ficar é sujeira na tela |
| Passe, avião e presente "perto do cursor" | Item solto pega clique (`janela_adereco.py:1-8`; `decisoes-repaginacao.md:32`) |
| Correr atrás do cursor como reação; cutucar o cursor parado | Mouse mexendo é foco (`diretor.py:253`); reação fica fora do orçamento; cursor parado é o de quem digita (C7) |
| Pedir ajuda olhando para o cursor | Pede que a pessoa pare o que faz. Vira "tenta, desiste" (balão, Parte 3) |
| Pular de uma janela para outra | Ler as outras janelas é leitura nova (§2: só com opção) e Win32 a mais (§5); hoje só se lê a da frente (`tela_win.py:122`) |
| Construção, uma peça por dia | Sequência diária disfarçada: vira obrigação de abrir |
| Post-it de tarefas na bandeja | Lista de feito/falta é cobrança, mesmo opcional |
| `tarefas.py` como agenda do dia | Terceiro decisor ao lado do diretor e das fases; tarefa vira viés da fase "arrumado" da continuidade |
| Livro de degrau, empilhar itens para subir | A física dos itens usa o chão (`decisoes-repaginacao.md:36`); `inv_livro` diz "Não é pra empilhar." |
| Livro de travesseiro para cochilar | Sono falso fora do sistema de sono; `livro_cochilo` diz "Eu tava lendo." |
| Ele ir buscar os itens da progressão | A continuidade decidiu: caixa na pausa, a pessoa abre, sem lembrete (`2026-12-11-continuidade.md:234`) |
| Entregar o correio | Rede congelada (C9) |

## Para depois (sem data)

- Andar no topo da janela em que ele já está sentado (o `Mundo` já sabe; só na pausa, `anda`).
- Viagem pela barra de tarefas.
- Favorito: o item que ele mais usou; ele reage diferente quando a pessoa entrega.
- Ler um capítulo por dia, com marcador salvo (o número das falas vem do código).
- Largado em cima da caixa ou do livro, ele entra ou lê (como o "largado em cima do skate").
- Skate e pipa no `usos.ENTREGA`, se um dia isso deixar menos código.

---

## Pontos de atenção

1. **O `Comportamento` não cresce.** Depois da Task 6, uso novo = linha em `usos.py` + método em
   `objetos.py`; no `Comportamento`, só a chamada. A Task 2 acrescenta uma condição de pausa,
   não um sistema.
2. **Mesmo rng.** O `test_rng_estavel.py` (Task 0) guarda o caminho de sempre das cenas de bola
   e livro. A sequência do diretor muda de propósito na Task 5 (sai a pista) e nas Tasks 1–3
   com itens na tela; anotar o antes e o depois no `simular.py`.
3. **Instância, não cópia.** Nada recria o item da pessoa no caminho entre o chão e a mão, e
   nada guarda o que ela escreveu.
4. **Cancelar larga no chão.** Nenhum item da pessoa vai para o inventário sem ela.
5. **Vínculo.** O ganho "item entregue e usado por ele" da continuidade (Task 2 de lá) passa a
   ter de onde vir: `usos` avisa "usou".
6. **Peso.** Cena de item ≤ 15 s; nada persistente que anime sozinho.

## Ordem com o plano de continuidade

1. Partes 1 e 2 deste plano (Tasks 0–11), de uma vez.
2. Continuidade, Tasks 0–1 (fases): o maior ganho de vida por linha; as fases puxam `BOLA` e
   `LIVRO`, que já usam o item real.
3. Plano novo "Vida no lugar" (A1, A2, A4, A5, A6, A3).
4. Continuidade, Tasks 2–6 (vínculo, ritmo, progressão, falas, conferência).
5. Parte 3 deste plano e os outros planos novos.

(A revisão propôs intercalar as fases antes da Task 6; ficou esta ordem para este plano rodar
inteiro numa sessão só.)

## Números

(Preencher na Task 0 e na Task 11: `simular.py --horas 2`, sementes 1–3, sem e com `--itens`.)

**Task 0 (antes de tudo, 2026-12-12).** `--itens bola,livro,skate` larga os três a 20%, 45% e
70% da largura. "anda" é o que o catálogo conta (o `simular.py` não contava o GUARDAR, que até
aqui não gasta orçamento: vai à parte). "Digitando" = cenas que não são micro no lugar,
começadas no modo "digita".

| semente | itens | anda/h | GUARDAR/h | cruza/h | atos/h | digitando (cenas) | falas sozinho digitando |
|---|---|---|---|---|---|---|---|
| 1 | — | 2,0 | 0 | 0,0 | 2,5 | 0 | 0 |
| 1 | bola, livro, skate | 3,0 | 1,5 | 1,0 (PISTA 2) | 2,5 | 2 (GUARDAR 1, OCASIAO 1) | 1 (`app_editor`) |
| 2 | — | 1,0 | 0 | 0,0 | 1,5 | 0 | 0 |
| 2 | bola, livro, skate | 2,0 | 1,5 | 1,5 (PISTA 1) | 2,5 | 4 (GUARDAR 3, SKATE 1) | 0 |
| 3 | — | 4,5 | 0 | 0,5 | 3,5 | 0 | 0 |
| 3 | bola, livro, skate | 4,0 | 1,5 | 1,5 (PISTA 2) | 3,5 | 0 | 0 |

Com itens, os três são guardados na primeira pausa longa (GUARDAR 3 em toda semente); o SKATE
digitando da semente 2 é a volta antes de guardar. `test_rng_estavel.py`: BOLA 158/171/173 e
LIVRO 140/167/148 chamadas ao rng em 60 s (sementes 5/6/7). Suíte: 1208 verdes.

**Task 11 (depois das Partes 1 e 2, 2026-12-12).** Mesmas condições. Agora o `simular.py`
conta o GUARDAR como `anda` e a PISTA como `cruza` (pagam orçamento desde as Tasks 3 e 5):
"anda/h" já inclui o GUARDAR; "catálogo" é o anda/h sem ele, para comparar com a Task 0.

| semente | itens | anda/h | catálogo | GUARDAR/h | cruza/h | atos/h | digitando (cenas) | falas sozinho digitando |
|---|---|---|---|---|---|---|---|---|
| 1 | — | 3,0 | 3,0 | 0 | 0,5 | 2,5 | 0 | 0 |
| 1 | bola, livro, skate | 4,0 | 2,5 | 1,5 | 1,5 | 3,0 | 0 | 0 |
| 2 | — | 2,0 | 2,0 | 0 | 0,0 | 1,5 | 0 | 0 |
| 2 | bola, livro, skate | 3,0 | 1,5 | 1,5 | 0,5 | 1,5 | 0 | 0 |
| 3 | — | 4,5 | 4,5 | 0 | 1,0 | 3,5 | 0 | 0 |
| 3 | bola, livro, skate | 5,0 | 3,5 | 1,5 | 0,0 | 4,0 | 0 | 0 |

- **Digitando:** nenhuma cena começada por ele com a pessoa digitando, nem fala sozinho (eram
  2 e 4 cenas e um `app_editor` nas com itens). O `app_editor` saía entre 10 e 15 s sem tecla:
  as ocasiões de programa e rotina agora esperam a pausa de 15 s.
- **Com itens:** o anda do catálogo caiu nas três (3,0→2,5, 2,0→1,5, 4,0→3,5); o total sobe
  pelo GUARDAR, que agora paga. A PISTA não sai mais sem a segunda entrega; o `cruza` foi de
  1,0/1,5/1,5 para 1,5/0,5/0,0. `OLHAR_ITEM` apareceu 10 e 2 vezes (sementes 2 e 3), sempre
  em foco e no lugar.
- **Sem itens:** anda e cruza subiram 0,5–1,0/h nas sementes 1 e 2. Para separar ruído de
  tendência, rodei mais 6 sementes (4–9) no código de antes (exportado do commit do plano) e no
  de agora: em 9 sementes, anda/h 3,4 → 3,8 e cruza/h 0,5 → 0,8 em média, com sementes indo
  para os dois lados (anda: 7 e 9 caíram, 5, 6 e 8 subiram). A causa das sequências mudarem é a
  PISTA sair do catálogo: antes ela entrava nos pesos dos atos com o skate no inventário (saiu
  no sorteio nas sementes 4 e 9), e tirar o peso dela redistribui os outros atos. Tudo dentro do
  orçamento (8 anda e 3 cruza por hora no normal). Fica anotado: se o uso real mostrar mais
  travessias, baixar o peso de `OUTRA_TELA`/`SENTAR_JANELA` em vez de mexer no teto.

`test_rng_estavel.py` sem mudança (BOLA 158/171/173, LIVRO 140/167/148). Suíte: 1286 verdes.
Saídas em `ferramentas/saida/num/` (fora do git).
