# Prompt: entradas do dia e primeira vez (Blip Desktop)

Cole o texto abaixo numa sessão nova, aberta em `C:\DEV\BlipDesktop`.

---

Estou no projeto **Blip Desktop** (`C:\DEV\BlipDesktop`): um companheiro de PC de escritório,
em Python + PySide6, a caminho da Steam. Responda em português.

**Sua tarefa:** aplicar o plano `docs/superpowers/plans/2026-12-13-entradas-e-primeira-vez.md`
**inteiro, do começo ao fim, sem parar para me perguntar nada.** As decisões já estão no plano.

Antes de começar, leia nesta ordem:
1. `CLAUDE.md` (as regras do projeto; valem acima de tudo);
2. o plano inteiro, principalmente "Como não ficar chato" e "Decisões";
3. `docs/superpowers/ideias.md`, seção "Entradas e primeira vez";
4. o topo do `falas_desktop.md` (formato e Bíblia da voz dele) e `docs/estilo-visual.md`.

## Como trabalhar

- **Sem interrupções.** Quando o código não bater com o plano ou faltar um detalhe, escolha o
  caminho mais simples que cumpra o `CLAUDE.md` e a seção "Como não ficar chato", anote em
  `docs/superpowers/decisoes-repaginacao.md` (o quê — por quê — o que custa se estiver errado)
  e siga. Só pare se a suíte quebrar de um jeito que você não consiga consertar sem desfazer
  trabalho que não é seu.
- **Em ordem, uma tarefa por vez** (Task 0 a 14). Em cada uma: teste que falha primeiro (sorteio
  com semente), depois a mudança, `python -m pytest tests -q` verde e um commit pequeno em
  português (`feat:`, `fix:`, `test:`, `refactor:`), com o texto do commit que o plano sugere.
  Marque a caixinha `- [x]` no plano ao terminar cada passo.
- **Mudança visual:** gere o GIF ou PNG com `ferramentas/folha.py` (acrescente o modo que
  faltar) e olhe antes do commit. As saídas ficam em `ferramentas/saida/` (fora do git).
- **Arquitetura:** lógica em Python puro (`entradas.py`, `primeira_vez.py`, `cenas_entrada.py`);
  Qt só no desenho e nas janelas. O `Comportamento` não cresce: ganha só `abrir(entrada)` e as
  ligações. `test_rng_estavel.py` não pode mudar.
- **Textos:** tudo o que a pessoa lê fica fora do código (falas no `falas_desktop.md`, interface
  no `textos/pt-BR.json`). Toda fala nova passa pela regra 4.1 do `CLAUDE.md` (fala × ação ×
  cara × ambiente) e entra na tabela de gatilhos com o estado em que é dita.
- **O que mais importa para mim:** as entradas **não podem ficar chatas**. Variedade, nada de
  padrão previsível, nunca a mesma entrada duas aberturas seguidas, e uma entrada normal de
  base para que as especiais sejam notícia. A Task 1 tem testes de propriedade para isso: não
  afrouxe nenhum para passar.
- A Task 12 (avião gigante) é a mais arriscada: faça o teste de viabilidade que o plano pede
  e, se nenhuma opção cumprir a regra de não pegar clique fora do desenho, deixe a entrada de
  fora, anote o motivo nas decisões e no `ideias.md` e siga para a Task 13.

## Estado do repositório

- Branch atual: `objetos-e-vida`. Pode haver trabalho da continuidade (fases: `fase.py`,
  `diretor.py`, `comportamento.py`) em andamento. **Não desfaça nem commite trabalho que não é
  seu.** Confira `git status` antes de começar: se `blip_desktop/fase.py` ainda não estiver
  commitado, esse é o único caso em que você deve parar e me avisar antes da Task 1 (o plano
  depende da Task 1 da continuidade).
- Crie uma branch `entradas` a partir da atual e trabalhe nela.
- `dist/`, `build/` e `ferramentas/saida/` nunca entram no git. Fim de linha LF.

## Entrega

No fim: a suíte verde, a seção "Números" do plano preenchida (simulador das entradas, sementes
1–3), o `LEIA-ME.md`, o `docs/ARQUITETURA.md`, o `CHANGELOG.md` e o `ideias.md` atualizados, e
um resumo curto para mim com:
- o que ficou de fora e por quê;
- as decisões que você tomou sozinho;
- os GIFs da primeira vez e de cada entrada, para eu conferir.
