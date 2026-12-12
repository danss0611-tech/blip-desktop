# Ideias do Blip Desktop

Caderno de ideias: o que já foi feito, o que ficou para depois e o que foi descartado.
(Atualizado em 2026-12-04.)

## Feito

| Ideia | Onde está |
| --- | --- |
| Reage ao programa em uso (editor de texto, navegador, música, vídeo, planilha, apresentação, pastas, terminal, chat, Gerenciador de Tarefas, Paint) | `ocasioes.py` (categorias e folgas), `cenas.py` (roteiros), `tela_win.py` (nome do programa) |
| Rotina do dia completa: café de manhã (e o da segunda), lanche no almoço, café da tarde, fim de expediente, sexta à noite, noite, madrugada | `ocasioes.py` (`ROTINA`), lembra o que já fez hoje em `config.json` |
| Volume no máximo: ele tapa os ouvidos | `sinais_win.py` (lê o volume), `ocasioes.py` |
| Passeio voando com a hélice (ato comum, peso 16 de ~118 entre os atos) | `mundo.voar_para`, cena `PASSEIO_VOANDO` em `cenas.py`, falas `voo` |
| Interações comuns do sistema: troca de janela em rajada, Caps Lock esquecido, muito copiar e colar | `ocasioes.py` |
| Inventário em carrossel: 3 à vista, setas e rodinha, a lista dá a volta; fecha ao afastar o mouse | `carrossel.py`, `inventario.py` |
| Itens novos: balão (sobe, murcha, estoura), skate (rola, kickflip; o Blip anda nele quando recebe ou acha um no chão), pipa (flutua, cauda, puxão), bomba de tinta (manchas que somem, transparentes ao mouse) | `aderecos.py` (`FABRICAS`), `desenho_aderecos.py`, `manchas.py`, `janela_mancha.py`, cena `SKATE` em `cenas.py` |
| Pipa com linha (caída por padrão; empinada pelo cursor ou pelo Blip; cortar e agarrar a linha), skate 1,5× e Blip largado em cima dele, inventário que some ao pegar, recolhimento dos esquecidos (40 s) | `aderecos.py` (`Pipa`), `linhas.py`, `janela_linha.py`, cenas `PIPA` e `GUARDAR` em `cenas.py` |
| Conquistas e chapéus (primeiro lote): 5 chapéus (gorro de Natal, cone de Ano Novo, boné, touca, coroa), segredos que os dão, chapéu que cai e é buscado, chapéus dos outros Blips na rede, pistas, memória (contadores e marcos) | `chapeus.py`, `colecao.py`, `segredos.py`, `memoria.py`, `datas.py`, `chapeu_cabeca.py`, falas `chapeu_*`, `pista_*`, `memoria_*` |
| Primeira impressão visual: contorno escuro, respiração irregular e LED quieto, balão escuro/claro pelo tema do Windows, caras que se distinguem a 48 px, sem vermelho de alarme nem arco-íris, sombra de contato, inventário a 8 pt | `corpo.py`, `animacao.py`, `rosto.py`, `balao.py`, `sinais_win.py`, `inventario.py`; decisões em `decisoes-repaginacao.md` |

## Para depois (aprovadas ou quase)

### Movimento: o que ficou de fora do orçamento (plano `2026-12-11-orcamento-de-movimento.md`)
Da análise (`docs/analise-experiencia.md`), não entrou no plano:
- **Calmo como padrão nos primeiros dias**, e ele ganha espaço conforme a pessoa interage (C3).
- **Discreto / Normal / Animado na primeira abertura**, com o Ctrl+Alt+B e "clique nele para
  acalmar" (C10).
- **Pista de skate fora do sorteio**: só quando a pessoa entrega o skate (C7).
- **Blocos de humor de 10–20 min** (lendo, cochilando, curioso, arrumando) com micro coerentes
  (C8).
- **Estado na rede**: não mandar o "dormindo"; partilhar estado vira opção separada (C5).
- **"Voltou da pausa" como oportunidade de cena**: o momento em que a pessoa volta é melhor que
  o meio da pausa.
- **Vídeo como foco**: assistindo sem tocar em nada conta como pausa; se incomodar, a categoria
  `video` na frente entra no foco.
- **Outro monitor uma vez por dia** (`uma_por_dia=True` no `OUTRA_TELA`), se `cruza` ≤ 3/h ainda
  for muito.

Notado ao aplicar:
- **Rodízio dos micro em foco** (corrigido): em foco sobravam 7 micros no lugar e o histórico
  dos 6 últimos virava rodízio. Fora do foco o mesmo acontece em parte (9 micros, 2–3 sobrando);
  ficou como estava.
- **A agitação quase não muda os atos no uso real**: com pausas curtas (ou longas, em que ele
  dorme), o gargalo é a pausa, não o teto. Na simulação os atos ficam em 1–7/h nos três níveis.
- ~~Falas de vigilância que sobraram nos `app_*`~~ (F1): feito no plano
  `2026-12-11-falas-vigilancia.md`.

### Falas: o que ficou de fora (plano `2026-12-11-falas-vigilancia.md`)
Da análise (`docs/analise-experiencia.md`), não entrou no plano:
- **Gênero e artigo com `{nome}`** (F6): ainda há "o {nome}"/"do {nome}" nas falas antigas de
  correio e rede; as novas usam "{nome}" sem artigo.
- **Bordões repetidos e mais variedade nos `app_*`** (F4): seis falas por programa, muitas no
  mesmo molde ("...sobre mim").
- **Voz de tutorial e emoji no correio e na rede** (F5): "Clica no papel para ler", o 💤 que
  sobrou em `rede_dormindo`.
- **Camada de afeto** (F7) e **preparação para tradução** (F8).

Notado de passagem:
- **`test_atualizacao_sequencia_completa` falhou uma vez** na suíte inteira e passou sozinho e
  na rodada seguinte, sem mudança no código da cena: parece depender de tempo ou da ordem.
- **`folha.py balao` só desenha textos fixos.** Um modo que receba ids de fala
  (`folha.py balao SAIDA.png app_editor-2 spotify-3`) ajudaria a conferir fala nova no
  tamanho de verdade (regra 6).
- **O `test_falas_coerencia` não pega xingamento a outro Blip** ("Fraco.", "Amador.",
  "Nerd." saíram à mão); a lista `CONTRA_A_PESSOA` só tem os casos do plano.

### Visual: o que fica para o acabamento (plano `2026-12-11-visual-acabamento.md`)
A primeira impressão (`2026-12-11-visual-primeira-impressao.md`) está aplicada. O plano
seguinte é o acabamento, itens V5, V6, V7 e V10 da análise:
- **V5 — um estilo só**: chapéus em adesivo com degradê e contorno grosso, adereços em linha
  fina, ele flat com o contorno novo; um guia de uma página (um peso de contorno, uma luz,
  uma paleta-mãe) aplicado a tudo.
- **V6 — mãos**: maiores, claras, encostando no objeto; aceno com arco e antecipação.
- **V7 — pulo e passo**: antecipação, esticar na subida, achatar no pouso, passo com contato.
- **V10 — adereços**: a bola parece placa de "proibido", a lupa some no escuro, o fio do balão
  e o vapor somem no branco (redesenhar dentro do guia do V5).

Notado ao aplicar a primeira impressão: o `Humor.ERRO` (agora "tonto") não é pedido por
nenhuma reação, cena ou marca de fala; a cara existe e pode entrar onde ele fica zonzo de
verdade (a troca de janela em rajada usa o `CONFUSO`).

### Chapéus e segredos: o roteiro
- **Datas**: Carnaval (máscara com pluma), Páscoa (orelhas de coelho), Festa Junina (palha, junho
  todo), Dia das Crianças (chapéu de jornal), Halloween (bruxa), aniversário do Blip (coroinha de
  festa).
- **Segredos**: capacete (25 arremessos), boné para trás (50 manobras), cartola (30 dias), gorro
  de pirata (3:33 da madrugada), laço (presente recebido pela rede), auréola (círculo em volta
  dele com o rabisco).
- **Mandar chapéu de presente** pelo correio.
- **Skate, a parte que ficou para depois**: andar rápido e dar um pulo em cima dele.

### Mais reações ao programa em uso
Todas cabem no motor de ocasiões: uma categoria nova é uma linha em `EXES`, uma em `APPS` e
falas em `falas_desktop.md`.
- **Modo reunião**: Zoom, Teams, Meet na frente: ele fica quieto (sem balão) e só olha de canto.
  O mais útil da lista.
- **Leitor de PDF** (Acrobat, SumatraPDF): ele pega o livro e lê junto.
- **E-mail** (Outlook, Thunderbird): "Nenhum é pra mim."
- **Instalador** (`setup.exe`, `msiexec.exe`): "Instalando? Confio. Mais ou menos."
- **Editor de imagem / vídeo** (Photoshop, Premiere, DaVinci): olha de longe, cara de arte.
- **Jogo lançado** (Steam, Epic): "Vai jogar? Fico quieto." (ele já some sozinho em tela cheia)
- **Tempo seguido no mesmo programa**: 1 h no editor: "Levanta. Alonga."; 3 h: um comentário seco.
- **Vai e volta entre dois programas** (A, B, A, B): "Indeciso."
- **Programa novo abriu** (janela que não existia): "Mais uma janela."
- **Editor de código** (VS Code, Visual Studio): deixado de fora de propósito; pode virar opção.
- **Apps da Microsoft Store** (Calculadora, Configurações): rodam dentro do `ApplicationFrameHost`;
  precisam olhar a janela filha para achar o programa de verdade.
- **Detecção por título da janela** (ex.: YouTube vs. resto do navegador): dá mais graça, mas o
  título pode ter coisa privada. Só com opção ligada pelo dono, e sem guardar o texto.

### Mais interações comuns do sistema
(As que acontecem toda hora, no lugar de bateria, pendrive e lixeira.)
- **Janela de erro/aviso do Windows** (classe `#32770`): ele se assusta, "Não fui eu."
  Barato: a classe da janela já é lida.
- **Mouse sacudido** (procurando o cursor): ele aponta para o cursor, "Está aqui."
  Só precisa da posição do mouse, que já existe.
- **Volume zerado / mudo**: "Silêncio. Respeito."
- **Cliques nervosos** em qualquer lugar (10 em 3 s): "Está nervoso?" (dá para ler o estado do botão
  do mouse sem gancho global.)
- **Voltou depois de bloquear a tela / ficar fora**: "Sentiu minha falta? Não responda."
- **Tempo de PC ligado** (6 h seguidas): comentário sobre a maratona.
- **Monitor novo conectado / tela mudou de tamanho**: "Tela nova."
- **Lembretes de corpo**, bem espaçados: água, postura, olhar longe a cada 50 min de uso. É o
  mais "útil" e o mais fácil de virar chato; precisa de botão de desligar na bandeja.

### Melhorias de base
- **Sono ciente do teclado**: hoje ele cochila após 90 s com o mouse parado, mesmo com você
  digitando num documento. `GetLastInputInfo` diz há quanto tempo não há nenhuma entrada (teclado
  ou mouse) sem registrar o que foi digitado.
- **Rotina por dia fica só na config**; falta uma faixa para datas especiais (ver abaixo).
- **Opção na bandeja** para desligar só as ocasiões (programa em uso, rotina, sistema), sem
  silenciar o resto.
- **Não redesenhar no "segura" da respiração** (plano visual, Task 2): em repouso o relógio
  fica em 30 q/s e a janela chama `update()` todo tick. No "segura" (20% de cada ciclo, 0,5 a
  0,8 s) e entre as olhadelas, o quadro sai igual ao anterior; comparar o `Quadro` com o último
  e pular o `update()` cortaria esses redesenhos (regra 5). Medir antes de fazer.
- **`no_chao` dentro do `Comportamento`** (visual, sombra de contato): hoje o app e o
  `folha.py` avisam o animador com `mundo.estado in ("chao", "janela")` antes do `tick`;
  o lugar natural é ao lado de `self.animador.helice = ...` no `Comportamento` (fica fora
  porque outra sessão mexia nele). E, se a faixa de clique da sombra incomodar, testar
  sombra sem alfa onde não há pé (só nas bordas) ou `WM_NCHITTEST` devolvendo transparente.
- **Adesivo "BLIP" escrito na pista de skate** (`desenho_aderecos.py`, 2 px): mesmo caso do
  "SKATE" da caixa (texto desenhado, ilegível). É o nome, então não precisa de tradução, mas
  um desenho (a carinha dele) leria melhor.
- **Rabisco em miniatura custa ~1,7 ms por desenho** (`desenho_aderecos._rabisco`, já antes
  da repaginação): pinta o desenho 48×32 retângulo a retângulo a cada quadro. Montar a
  miniatura numa `QImage` uma vez por conteúdo e só pintar a imagem.

### Rotina: o que falta
- **Datas especiais**: Natal, Ano Novo, Halloween, aniversário do Blip, dia 1º do mês.
- **Primeira abertura do dia** com "quanto tempo faz" desde a última vez.

## Ideias da primeira rodada (ainda não pedidas)

5. **Mais itens no inventário** (skate, pipa, balão e bomba de tinta já feitos):
   bichinho do Blip que o segue.
6. **Brinquedos que interagem**: a bola derruba o livro, o avião bate no balão.
7. **Mini-jogos de 30 s**: pega-pega com o cursor, jogar a bola no cesto, "quente ou frio".
8. **Humor que dura**: afeto e energia salvos na config (quem faz carinho todo dia ganha um Blip
   mais carinhoso; quem ignora, um mais dramático).
9. **Memória** (feita, ver Feito): ele lembra de quantas vezes foi arremessado, clicado, etc., e comenta.
10. **Conquistas escondidas** que liberam cenas e itens raros (chapéus: primeiro lote feito).
12. **Sons opcionais** (bipe por letra do balão, "boing" no quique), começando desligados.
13. **Atalho global** (feito: Ctrl+Alt+B esconde e traz de volta).
14. **Modo comando**: campo de texto no balão; ligado à `ponte.py` com o Blip dispositivo.
    A `ponte.py` saiu do app (2026-12-05) até existir o aparelho; o módulo e o teste ficam.
15. **Cenas e falas por arquivo**: terceiros criam travessuras sem mexer em Python.

## Descartadas

- **Eventos de sistema raros** (bateria fraca, carregador, pendrive, lixeira cheia): não
  acontecem com frequência; a rodada de "interações comuns" acima toma o lugar.
- **Ele mexer nas janelas de verdade** (empurrar janela, esconder o cursor, carimbar adesivo):
  intrusivo demais.
