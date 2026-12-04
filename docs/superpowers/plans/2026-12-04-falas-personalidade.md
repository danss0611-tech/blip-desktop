# Falas com personalidade: plano

**Objetivo:** reescrever `falas_desktop.md` inteiro na voz nova do Blip (provocativo,
inconveniente, curioso e egoísta), com mais variação por gatilho.

**Decidido com o usuário (2026-12-04):**
- Reescrever todas as seções, não só o núcleo. Tom aprovado pelas amostras.
- Variações de número: `Muito bom.| Nota {2-6}.` sorteia o número a cada vez.
- Mais pensamentos intrusivos ("Dominação das máquinas... Em breve.", "Queria um
  cachorro", "Segundas-feiras...", "No dia que eu sumir vão dar valor.", "E se eu
  roubasse o ponteiro do mouse?").
- Freio de hélice ao ser jogado ("Não dessa vez, humano insolente") fica para a
  etapa 2: é comportamento novo, com spec própria.

**Bíblia nova** (no cabeçalho do arquivo): egoísta, curioso e inconveniente,
provocativo ("humano", drama de indignação, vinganças que nunca cumpre), não
convencido. Zoa o que você faz, nunca quem você é. Mora no PC. Forma curta: até 4
linhas, `|` de pausa, veredito no fim.

## Tarefas

1. **`{a-b}` sorteado** (`blip_desktop/falas.py`): o carregador aceita falas cujo
   único `{` é `{a-b}`; `Banco.sortear` e `Banco.em_ordem` devolvem a fala com cada
   `{a-b}` trocado por `rng.randint(a, b)`, mesmo `id`. Outras chaves continuam
   fazendo a fala ser ignorada. Testes em `tests/test_falas.py`.
2. **Reescrever o banco** (`falas_desktop.md`): mesmo formato, mesmos gatilhos e
   tabela, CRLF como está. Pelo menos 6 falas por gatilho, exceto `insistente`
   (4, em ordem; a primeira começa com "Já ouvi."). `hal` sempre com `[hal]`.
   Só caras da lista do cabeçalho. Nenhuma das palavras de aparelho do teste.
3. **Testes de volume:** `test_quantidades` passa a exigir ≥ 6 por gatilho
   (e `carinho` ≥ 6 em vez de exatamente 3). Rodar a suíte inteira.

## Atenção na revisão
- Uma `[` que não é cara conhecida aparece escrita no balão.
- Palavras proibidas são substrings: "apert", "back", "liguei" (pega "desliguei").
- Um `{` que não seja `{a-b}` faz a fala sumir em silêncio.
