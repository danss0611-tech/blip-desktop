# Balão de fala e falas do desktop — design curto

Data: 2026-12-03. Tamanho: mudança pequena (dois módulos, um arquivo de falas, testes).

## Por quê

O balão atual é seco: caixa escura com bico triangular, letras que "estalam", anda colado no
Blip (pula junto, troca de lado de repente) e some só com um fade. O dono quer **fluidez** e
**estética melhor**. E as falas ainda trazem coisas do aparelho (bateria, bolso, botões
físicos, "Liguei", "aparelhinho", "abrir um módulo"): no PC elas não fazem sentido.

## Metas

- Balão no **estilo A, "Visor"** (escolhido pelo dono, entre A Visor / B Claro / C Neon).
- Movimento contínuo: entra, segue, troca de lado e sai sem saltos.
- Todas as falas fazem sentido no PC; as do aparelho que servem continuam, as outras saem;
  falas novas sobre a vida no PC.

## Não-metas

- Mudar o ritmo da fala (letras, pausas, tempo de leitura) ou as regras de quando ele fala.
- Som, temas de cor, configuração do estilo na bandeja.

## Anti-metas (falharia mesmo funcionando)

- Balão que "nada" atrás do Blip a ponto de ficar longe dele ou sair da tela.
- Texto que pula de linha ou muda de lugar enquanto aparece.
- Gastar CPU visível com o balão parado na tela.
- Fala que soe como aparelho, ou que fuja da voz: seco, curto, veredito no fim, afeto negado.

## Abordagens

**Visual** (o dono escolheu): A Visor — escuro, da família do visor do rosto; B Claro — balão
de quadrinho, perde contraste em janelas brancas; C Neon — contorno na cor dos olhos, chama
atenção demais para algo que aparece toda hora. **Escolhido: A.**

**Falas** (minha recomendação, sem objeção do dono):
1. *Um arquivo só* — `falas_desktop.md` passa a ter todos os gatilhos; o app para de ler
   `blip_banco_de_falas.md`. Uma fonte, editável, nada de aparelho volta sozinho. Custo: falas
   novas do aparelho não chegam mais de graça (teriam de ser triadas de qualquer jeito).
2. *Dois arquivos + lista de bloqueio maior* — menos mudança agora, mas toda fala de aparelho
   copiada depois vaza até alguém bloquear; seções sem ID (carinho, insistente, sonho) só se
   bloqueiam por posição.
**Escolhido: 1.**

## Balão (balao.py)

Aparência (valores da prévia aprovada; ajuste fino na conferência):
- Corpo com cantos de raio 12, preenchimento em degradê vertical (30,37,56) → (14,18,30),
  borda 1,2 px na cor da cabeça a 30%, sombra suave preta (~35%, 3 px para baixo).
- Bico **curvo** (curvas, não triângulo), fundido ao corpo, apontando para a cabeça.
- Letra Segoe UI Variable Text 10 (cai para Segoe UI), texto (234,238,248), entrelinha ×1,06,
  folga 12 px dos lados e 9 em cima/embaixo; trechos de pensamento em itálico (150,160,182).
- Pensamento: nuvem de bolhas em volta de um corpo arredondado e 3 bolinhas decrescentes da
  nuvem até a cabeça.

Movimento:
- **Entrada**: cresce a partir do bico com mola que passa um pouco do tamanho e volta
  (~0,6 → 1) e aparece em ~0,12 s. Pensamento: a nuvem cresce e as 3 bolinhas surgem uma a uma.
- **Letras**: cada letra entra com fade curto (~0,12 s) e sobe ~2 px até o lugar; o lugar de
  cada letra é o mesmo do texto inteiro (medido uma vez por fala, como hoje). Clique que
  completa a frase: as letras restantes entram juntas com o mesmo fade.
- **Seguir**: o balão vai até o lugar dele com mola suave (sem quique visível); o atraso tem
  limite (elástico) para nunca ficar longe da cabeça. O bico se recalcula a cada quadro.
- **Trocar de lado** (em cima → embaixo/lado): desliza pela mesma mola; o bico muda de lado.
- **Saída**: encolhe na direção do bico e apaga (~0,16 s). Tela cheia/escondido: some na hora.
- Enquanto o balão anima, o relógio fica em 60 q/s; parado e escondido, nada muda no consumo.

## Falas (falas_desktop.md e falas.py)

- `falas_desktop.md` recebe os gatilhos que hoje vêm do aparelho: `papo`, `abrir` (junta o
  antigo `oi`), `pensamento`, `sonho`, `acordou`, `carinho`, `insistente` (em ordem),
  `easter`, `glitch`, `falso_erro`, `hal`, `noite`.
- Raridade no próprio arquivo: subtítulo `### RARA` (ou `### ÚNICA`) vale para os blocos
  seguintes da seção; sem subtítulo é comum.
- **Saem** (aparelho): PAPO-03 (bolso), PAPO-07 (você aperta), HUM-06 (aquele botão),
  SONHO "um botão a mais", SONHO "bateria infinita", OI-03 (Liguei), OI-04 ("Bom dia" a
  qualquer hora), e do desktop "Livro bom. Não tem botão em lugar nenhum."
- **Viram versão de PC**: PAPO-13 "aparelhinho" → "programinha"; POP-05 "abrir um módulo" →
  a do clipe de papel com "escrevendo uma carta"; HUM-02 "apertar nada" → "clicar em nada";
  SONO-05 "computador grande… você apertou" → algo como "robô de verdade… mexeu o mouse";
  PENSA-01 bateria → pixel; PENSA-06 "apertar um botão" → "clicar em algo"; PENSA-10 "ele
  aperta" → "ele mexe no mouse"; INS-2 "botão… apertando mais forte" → versão sobre cliques.
- **Ficam** as demais do aparelho (papo, carinho, insistente, easter, travessuras, pensamentos,
  cultura pop, "Eu voltarei"). OI-05 ("Ainda por aqui?… Depois cama.") e HUM-07 vão para `noite`.
- **Novas** (minha conta, ~20): papo e pensamentos sobre a vida no PC — abas abertas, lixeira,
  atualização do Windows, Ctrl+Z, papel de parede, ícones, barra de tarefas, arquivo não salvo,
  notificações, "desliga e liga de novo"; sonhos de PC; algumas de `noite` e `abrir`.
- `noite` passa a ser usada (hoje é carregada e nunca dita): entre 22h e 4h, parte das falas
  espontâneas sai de `noite` — minha decisão, a spec original já pedia "mais sono à noite".
- Código: `falas.py` lê só o arquivo do desktop (com as embutidas se ele faltar); some o
  leitor do banco do aparelho e a lista de bloqueio; abertura diz `abrir`. A cópia
  `blip_banco_de_falas.md` sai desta pasta (continua no projeto do aparelho e no histórico).
- Teste novo: nenhuma fala do arquivo cita bateria, bolso, aparelho, módulo, "apert", "Liguei"
  ou BACK; todo gatilho que o código usa tem fala.

## Fica com quem constrói

Números finos das molas e da sombra (decididos na conferência visual), guardar em cache o que
for estático no desenho se a medição de CPU pedir, o texto exato das falas novas (na voz do
Blip, até 4 linhas curtas), LEIA-ME atualizado.
