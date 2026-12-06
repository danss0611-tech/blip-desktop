# Diagnóstico do Blip Desktop — rumo à Steam

Varredura feita em 2026-12-05, na v1.4.1 (mais o trabalho da arara ainda sem commit).
Objetivo: o Blip na Steam como **companheiro de PC de escritório**. Este documento diz o que
está bom, o que está fraco, o que cortar ou adiar e em que ordem atacar. As regras que saem
daqui estão no `CLAUDE.md` da raiz.

---

## 1. Veredito em uma frase

A **base técnica é boa** (lógica separada do Qt, 866 testes passando, física e animação
caprichadas, config à prova de queda de energia), mas o produto cresceu como **brinquedo de
um PC só, em português, com rede local e atualizador próprio**. Para a Steam e para o
escritório, falta o que não aparece num GIF: **saber ficar quieto, respeitar a privacidade
por padrão, falar inglês, ter uma tela de opções de verdade e conversar com a Steam**.

---

## 2. O que está bom (manter e proteger)

| O quê | Por que importa |
|---|---|
| **Lógica pura separada do Qt** (`mundo`, `animacao`, `rosto`, `diretor`, `cenas`, `aderecos`, `ocasioes`) | Dá para testar sem tela e trocar a camada de desenho no futuro. É o maior ativo do código. |
| **Testes** (866 passando em ~80 s, com sorteio de semente) | Permite mexer sem medo. Regra: nunca deixar a suíte vermelha. |
| **Personalidade escrita** (`falas_desktop.md`, "Bíblia do Blip": seco, egoísta, zoa o que você faz e nunca quem você é) | É o que diferencia o Blip dos outros bichinhos de tela. Vale mais que qualquer item novo. |
| **Falas num arquivo editável** | Já é meio caminho para tradução e para Workshop. |
| **Clique atravessa o transparente; só a cabeça pega clique** | Requisito número 1 de um companheiro de escritório: não atrapalhar. |
| **Some em tela cheia e cai para 10 q/s** | Certo para jogos e apresentações. |
| **Config gravada com arquivo temporário + troca** | A coleção não se perde se o PC desligar no meio. |
| **Rede conferida** (tamanho máximo, só aceita de quem anunciou, nomes limpos) | Cuidado raro em projeto pessoal. |
| **Registro de decisões** (`docs/superpowers/decisoes-repaginacao.md`, `ideias.md`) | Explica o porquê. Manter o hábito. |
| **Menu admin e folhas de conferência** (`ferramentas/admin.py`, `folha.py`) | Testar visual sem esperar o sorteio. Ótimo para QA antes da Steam. |

---

## 3. O que está fraco (por gravidade)

### 3.1 Bloqueia o "escritório" — resolver primeiro

1. **Ele fala durante reunião.** O Teams está na categoria `chat` (`ocasioes.py:42`): com uma
   chamada na frente, ele *reage*. Num compartilhamento de tela, um balão "Que gosto musical
   exótico." aparece para a reunião toda. Hoje não existe "modo reunião" nem respeito ao
   **Não incomodar** do Windows.
   - Barato e confiável: `SHQueryUserNotificationState` (diz se está em apresentação, em tela
     cheia ou com "Não incomodar") e o registro `CapabilityAccessManager\ConsentStore\microphone`
     (diz se algum app está usando o microfone agora, sem gravar nada).
   - Regra: microfone em uso, câmera em uso, apresentação ou Não incomodar → **sem balão, sem
     cena chamativa**, só respirar e olhar de canto.
2. **Não há atalho para esconder já.** Chefe chegando, reunião começando: precisa de uma tecla
   global (ex.: Ctrl+Alt+B) que esconde e traz de volta.
3. **"Falso erro" e "glitch" assustam quem não conhece.** No PC do trabalho, um Blip fingindo
   pane pode virar chamado para a TI. Ou sai, ou fica só depois que a pessoa já conhece o Blip
   (ex.: depois de 3 dias de uso) e nunca com o mouse parado num documento.
4. **A rede local liga sozinha e escuta em todas as placas** (`rede.py:162`, `0.0.0.0`, UDP
   broadcast a cada 4 s). Em rede de empresa: aviso do firewall no primeiro uso, tráfego que a
   TI não conhece e **qualquer pessoa da rede pode mandar papel ou rabisco para qualquer um**,
   sem bloqueio. Um rabisco ofensivo enviado para o colega já é um problema de RH.
   - Tem que vir **desligada**, ligar só por escolha, e ter **bloquear este Blip**.
5. **Erro some sem rastro.** Rodando por `pythonw`/.exe sem console, uma exceção num quadro
   vai para lugar nenhum. Não existe log. Na Steam, sem log não há como responder a uma
   avaliação negativa "ele travou".

### 3.2 Bloqueia a "Steam"

1. **Só português.** Falas, bandeja, balões, LEIA-ME. A maior parte do público da Steam lê
   inglês. Tradução do humor seco precisa de quem escreve, não de tradutor automático — e o
   código precisa estar pronto para isso (ver regra de textos no `CLAUDE.md`).
2. **Atualizador próprio pelo GitHub** (`atualizacao.py`). Na Steam quem atualiza é a Steam;
   um .exe que baixa e roda outro instalador em silêncio é exatamente o que antivírus e a
   revisão da Valve não gostam. A cena da caixa de papelão é linda: reaproveitar para
   "chegou versão nova" quando a Steam atualizar.
3. **Sem Steamworks.** Faltam as coisas que o jogador espera e que o Blip já quase tem:
   - **Conquistas** ← os segredos e chapéus já são isso;
   - **Nuvem** ← o `config.json` (coleção, memória);
   - **Workshop** ← falas e, depois, chapéus;
   - **Amigos** ← trocar cartas com amigos da Steam no lugar da rede local.
4. **Sem tela de opções e sem primeira abertura.** Tudo está num menu da bandeja. Jogador de
   Steam espera uma janela de opções (e o escritório precisa dela para as escolhas de
   privacidade). A primeira abertura deveria perguntar 3 coisas: idioma, "posso olhar qual
   programa está na frente?", "quer achar outros Blips?".
5. **Pacote pesado e com sobras.** 122 MB na pasta, 34 MB o instalador. Vão junto Qt Quick,
   QML, PDF, teclado virtual e o `opengl32sw.dll` (20 MB) — nada disso é usado. Excluir no
   `empacotar.py` deve tirar uns 40 MB.
6. **Executável sem assinatura feito com PyInstaller.** Gera aviso do SmartScreen e falso
   positivo de antivírus. A Steam ajuda, mas não resolve. Testar no VirusTotal a cada versão e
   considerar certificado de assinatura ou Nuitka.
7. **Referência a personagem de terceiros.** A cara/evento `hal` (olho vermelho, "Olá.") é uma
   homenagem ao HAL 9000. Num produto pago, trocar por algo do próprio Blip (nome interno e
   fala), sem evocar marca alheia.

### 3.3 Saúde do código

1. **`Comportamento` é uma classe de 2.353 linhas e ~200 métodos** (`comportamento.py`).
   Mistura chapéus, pipa, skate, correio, rede, atualização, memória e o próprio bichinho.
   Cada item novo engorda a classe e o `tick` (uma corrente de `elif` com a prioridade
   escondida na ordem). É o maior risco de bug de agora em diante.
   - Caminho: separar em **sistemas** com a mesma cara (`passo(dt, ctx)`, avisos de saída):
     `sistemas/chapeus.py`, `skate.py`, `pipa.py`, `correio.py`, `rede.py`, `atualizacao.py`.
     O `Comportamento` vira o maestro: lê o mouse, decide quem tem a vez, junta a saída.
     Fazer **um sistema por vez**, com a suíte verde a cada passo, sem mudar comportamento.
   - Os vários `consumir_*()` que o `app.py` chama a cada quadro viram **uma fila de avisos**.
2. **`JanelaInventario` (561 linhas) e `Mundo` (520)** vêm logo atrás. Menos urgente.
3. **Fim de linha misturado** (CRLF em uns arquivos, LF em outros, `core.autocrlf=false`). O
   diff atual mostra ~2.800 linhas mudadas onde de verdade são ~830: dificulta revisar.
   Resolver com um `.gitattributes` (`* text=auto eol=lf`) e um commit só de normalização
   — **depois** de commitar a arara, para não misturar.
4. **`ponte.py` (Blip dispositivo) está vazio e é importado pelo app.** Enquanto não existe o
   aparelho, é peso morto. Tirar do app e guardar a ideia no `ideias.md`.
5. **LEIA-ME mistura manual do usuário com manual do programador** (190 linhas). Separar:
   `LEIA-ME.md` (quem usa), `docs/ARQUITETURA.md` (quem mexe), `CHANGELOG.md` (o que mudou
   em cada versão — hoje só existe na nota do release).
6. **Config corrompida volta ao padrão em silêncio** e, na próxima gravação, apaga a coleção.
   Guardar uma cópia `config.bak.json` antes de sobrescrever e tentar ela antes de zerar.

### 3.4 Peso no notebook

5% de um núcleo parado (30 q/s), 12% em cena. No desktop é nada; num notebook na bateria
o dia inteiro, é o tipo de coisa que vira avaliação "gasta bateria". Proposta:
- **Na bateria**: teto de 20 q/s e menos cenas por hora.
- **Repouso de verdade** (só respirando, ninguém por perto há 30 s): 15 q/s.
- Opção "Economia" na tela de opções.

---

## 4. O que cortar ou adiar na versão Steam

| Item | Decisão | Por quê |
|---|---|---|
| Atualizador pelo GitHub | **Cortar da versão Steam** (manter numa build "direta", por chave) | A Steam atualiza. |
| Rede local por padrão | **Desligar por padrão**; depois **trocar por amigos da Steam** | Escritório + moderação. |
| `ponte.py` | **Tirar do app** | Não existe aparelho. |
| Falso erro / glitch / HAL | **Rever**: trocar o HAL, falso erro só para quem já conhece o Blip | Assusta e é IP alheio. |
| Leitura do título do Spotify | **Só com opção ligada** | Título de janela é dado pessoal; e é frágil (depende do Spotify). |
| Arquivo de falas ao lado do .exe | **Mover para pasta do usuário** (`%APPDATA%\BlipDesktop\falas\`) com a padrão embutida | A atualização da Steam sobrescreve a pasta do jogo. |
| Itens novos no inventário | **Congelar** até a fase 2 terminar | Já são 10 itens + chapéus + correio. Falta base, não brinquedo. |
| "Comenta o que você digita" na Bíblia do Blip | **Tirar da Bíblia** | Ele não lê o teclado (só Caps Lock), mas a frase assusta quem lê e induz a escrever falas que sugerem espionagem. |

Nada disso apaga trabalho: o código fica, só deixa de estar ligado por padrão ou de ir na
build da Steam.

---

## 5. Ideias para melhorar (o que faz ele valer a compra)

### Para o escritório (prioridade alta)
- **Modo reunião automático** (microfone/câmera em uso, apresentação, Não incomodar) — o
  mais importante da lista. Ao sair da reunião: "Sobreviveu?".
- **Atalho global** para esconder/chamar.
- **Pausas que você escolhe**: água, alongar, olhar longe. Desligadas por padrão, ligadas na
  primeira abertura se a pessoa quiser. Com o humor dele: "Levanta. Eu fico vigiando o teclado."
- **Sono ciente do teclado** (`GetLastInputInfo`): hoje ele dorme com você digitando.
- **Foco (Pomodoro do Blip)**: você liga, ele fica de guarda quieto 25 min e comemora no fim.
  Encaixa no "companheiro de trabalho" e é fácil de vender numa frase.
- **Volta do almoço / da tela bloqueada**: "Sentiu minha falta? Não responda."

### Para a Steam (prioridade alta)
- **Conquistas = segredos + chapéus** (já existem; é ligar no Steamworks).
- **Nuvem**: a coleção acompanha a pessoa entre o PC de casa e o do trabalho.
- **Cartas para amigos da Steam** em vez da rede local: funciona entre casa e escritório, com
  bloqueio e só entre amigos — resolve a moderação.
- **Workshop de falas**: pacotes de falas ("Blip pirata", "Blip formal"), depois chapéus.
- **Página da loja que mostra o "não atrapalha"**: GIF do clique atravessando, do sumir em
  reunião, do 0% de CPU em tela cheia. É o argumento de venda para escritório.

### Para depois
- Humor que dura (afeto salvo), mini-jogos de 30 s, sons opcionais (desligados por padrão).
- Chapéus de datas (Carnaval, Junina, Halloween...) — ótimo para atualizações sazonais na Steam.

---

## 6. Ordem sugerida (fases)

**Fase 0 — arrumar a casa (1 sessão)**
Commitar a arara; `.gitattributes` + normalizar fim de linha; log de erros em
`%APPDATA%\BlipDesktop\logs`; backup da config; tirar sobras do pacote.

**Fase 1 — saber ficar quieto (escritório)**
Modo reunião (microfone/câmera/apresentação/Não incomodar), Teams fora de `chat`, atalho
global, rede desligada por padrão + bloquear Blip, rever falso erro/HAL, sono ciente do
teclado, economia na bateria.

**Fase 2 — base para crescer**
Quebrar o `Comportamento` em sistemas (um por vez); textos da interface fora do código;
janela de opções e primeira abertura; separar LEIA-ME/ARQUITETURA/CHANGELOG.

**Fase 3 — Steam**
Build Steam sem atualizador; Steamworks (conquistas, nuvem); inglês (falas reescritas, não
traduzidas palavra a palavra); falas na pasta do usuário; assinatura/antivírus; página da loja.

**Fase 4 — o que vende a segunda semana**
Cartas para amigos da Steam, Workshop de falas, chapéus sazonais, Foco/Pomodoro, pausas.

---

## 7. Andamento

**2026-12-05**:
- Fase 0 feita: arara commitada, `.gitattributes` com LF, log de erros, `config.bak.json`,
  sobras do Qt fora do pacote (122 → 80 MB).
- Fase 1 em parte: rede desligada por padrão, modo reunião (`recolhimento.py`: microfone,
  câmera, apresentação, horário silencioso e Teams/Zoom na frente), Teams fora de `chat`,
  Bíblia sem "o que você digita".

- Depois, ainda na Fase 1: atalho global Ctrl+Alt+B (e item na bandeja), bloquear um Blip da
  rede (pela bandeja), sono ciente do teclado (`atividade.py`), teto de 20 q/s na bateria,
  título do Spotify só com opção ligada.

- Falso erro, glitch e HAL saíram (cenas, falas, entradas do diretor e a cara do HAL).

- Fase 2 em andamento: textos da interface numa tabela (`textos/pt-BR.json`), janela de
  opções e primeira abertura, LEIA-ME/ARQUITETURA/CHANGELOG separados, `ponte` fora do app.

**2026-12-06**:
- Fase 1: na bateria (opção "Economizar bateria"), metade das cenas por hora
  (`diretor.ECONOMIA_COTA`). As opções de economia, reunião e atalho já estão na janela de opções.
- Fase 2: o `Comportamento` foi de ~2.540 para ~2.500 linhas, com sistemas próprios para
  reunião (`recolhimento`), teclado (`atividade`), outros Blips (`vizinhos`), atualização
  (`versao_nova`), escolha dos chapéus (`guarda_roupa`), skate (`skate`), linhas da pipa
  (`linhas.LinhasPipa`) e correio (`postagem`). O app lê uma fila só
  de avisos (`Comportamento.avisos()`: envios e balões). Nomes de itens, chapéus e da arara
  foram para a tabela de textos. Um teste instável (frase sorteada sem semente) foi corrigido.

**Falta na Fase 1:** conferir se o "Não incomodar" do Windows 11 aparece no
`SHQueryUserNotificationState` (precisa ligar e desligar o modo à mão e medir; se não aparecer,
falta outra leitura).

**Falta na Fase 2:** seguir tirando sistemas do `Comportamento` (rede e nome; os objetos
soltos, levando junto o resto dos chapéus, da pipa e do correio); `JanelaInventario` e `Mundo` vêm depois.

## 8. Como ler o projeto

O mapa do código está em `docs/ARQUITETURA.md`.
