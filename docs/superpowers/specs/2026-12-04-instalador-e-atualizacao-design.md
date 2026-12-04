# Instalador e atualização automática — design

## Por quê

O Blip vai para uns 15 PCs de escritório. Hoje ele é distribuído copiando a pasta `dist/Blip`
(ou o zip) à mão, sem atalho, sem abrir com o Windows e sem desinstalador; cada versão nova
exigiria passar de PC em PC. O dono quer que **instalar seja dois cliques** e que **atualizar não
dependa de ninguém**: o Blip acha a versão nova sozinho e se troca, e isso vira uma cena dele, não
uma janela de sistema.

## Metas

1. Um `BlipSetup.exe` que instala **sem administrador**, cria atalho no menu Iniciar, abre com o
   Windows e aparece em "Aplicativos instalados" para desinstalar.
2. O Blip instalado procura versão nova no **GitHub Releases**, baixa e se atualiza sozinho.
3. A atualização é uma **cena**: olhos viram rodinha de carregamento, balão com falas
   ("Achei uma atualização, espera um pouco", "Atualizando... Calma aí"), ele sobe de hélice
   **para além do topo da tela** comentando o que está acontecendo, e a versão nova chega na
   **caixa de papelão** da abertura (que já existe).
4. Do lado do dono, publicar uma versão é **um comando**.

## Não-metas

- Assinatura digital do .exe (custa caro). O SmartScreen avisa na instalação; aceito.
- Pasta de rede, servidor próprio, winget, MSIX.
- Escolher canal (beta/estável), voltar para versão antiga, atualização em pedaços (delta).
- Instalação para todos os usuários do PC (é por usuário).

## Anti-metas (falharia mesmo "funcionando")

- Uma janela do Windows/instalador aparecendo no meio do trabalho da pessoa durante a atualização.
- O Blip sumir de vez porque a atualização deu errado.
- Reclamar de erro de rede: sem internet ou GitHub bloqueado, ele fica quieto.
- Atualizar no meio de tela cheia (apresentação, vídeo) ou enquanto a pessoa arrasta ele.

## Restrições

- PCs de escritório: sem administrador; firewall pode bloquear o GitHub (aí só não atualiza).
- O repositório precisa estar **público** no GitHub (`danss0611-tech/blip-desktop`, a criar), para
  o Blip baixar sem senha embutida. O dono aceitou ao escolher GitHub Releases. **Antes de
  publicar o repositório, conferir que nada pessoal ou sensível está no histórico.**
- API do GitHub sem token: 60 pedidos/hora por IP. 15 PCs atrás do mesmo IP, 1 pedido ao abrir e
  1 a cada 4 h: folgado.
- Rodando pelo Python (`python -m blip_desktop`, sem `sys.frozen`), **não** procura atualização.
- Estilo do projeto: lógica em Python puro e testável; Qt só nas janelas. TDD.

## Abordagens consideradas

| | O que é | Prós | Contras |
|---|---|---|---|
| **A. Inno Setup (escolhida)** | Um instalador Inno Setup por usuário; a atualização baixa o mesmo `BlipSetup.exe` novo e roda em modo silencioso | Desinstalador, atalhos e registro prontos; troca de arquivos segura (com rollback) feita por ferramenta madura; um arquivo só serve para instalar e atualizar | Instalar o Inno Setup (grátis) no PC do dono |
| B. Python puro | Zip + script de instalação + um segundo programa que troca a pasta | Nada a instalar no PC do dono | Desinstalador, registro e troca de arquivos escritos à mão; antivírus desconfia de programa que se reescreve |
| C. MSIX / winget | Pacote da loja | Atualização nativa | Exige assinatura paga |

O dono escolheu **A**.

## Como fica

### Versão

- `blip_desktop/__init__.py` ganha `__version__ = "1.0.0"` (semver). É a única fonte da versão.
- Tags no git e nos releases: `v1.0.0`.

### Instalador (`ferramentas/blip.iss`, Inno Setup 6)

- `PrivilegesRequired=lowest`; pasta `{localappdata}\Programs\Blip`; `AppId` fixo (GUID) para
  que cada versão nova substitua a anterior.
- Copia todo o `dist/Blip/` (o `Blip.exe`, a `_internal/` e o `falas_desktop.md`).
- Atalho no menu Iniciar.
- **Abrir com o Windows** (pedido do dono): valor `Blip` em
  `HKCU\Software\Microsoft\Windows\CurrentVersion\Run` apontando para o `Blip.exe` instalado.
  - No instalador: tarefa "Abrir o Blip junto com o Windows", marcada por padrão. Só a instalação
    **interativa** grava ou apaga o valor; a **silenciosa** (atualização) não mexe nele, para não
    desfazer o que a pessoa escolheu depois pela bandeja.
  - Na **bandeja**: item marcável "Abrir com o Windows", que lê o valor ao abrir o menu e grava ou
    apaga ao clicar (`winreg`, num módulo pequeno `inicio_win.py`). Só aparece na versão instalada
    (`sys.frozen`); rodando pelo Python, some.
  - Desinstalar apaga o valor.
- Desinstalador padrão em "Aplicativos instalados". Desinstalar **não** apaga
  `%APPDATA%\BlipDesktop` (config), *chamada minha*: é pequeno e reinstalar mantém as escolhas.
- Em português (`Languages: brazilianportuguese`).
- Ao final da instalação **interativa**: caixinha "Abrir o Blip" marcada. Na instalação
  **silenciosa** (a da atualização): abre o Blip sozinho ao terminar.
- **Esperar o Blip fechar**: o Blip cria um mutex com nome fixo (`BlipDesktop`) ao abrir (que
  também impede abrir dois Blips). O `[Code]` do instalador, em `InitializeSetup`, espera esse
  mutex sumir por até 30 s antes de copiar; se ainda existir (instalação manual com o Blip aberto),
  no modo interativo pede para fechar, e no silencioso desiste sem mexer em nada.
  *Chamadas minhas:* abrir um segundo Blip com um já aberto só sai, em silêncio. Rodando pelo
  Python (`sys.frozen` falso) o mutex não é criado, para um teste no PC do dono não travar o
  instalador.
- Saída: `dist/BlipSetup-1.0.0.exe`.

### Falas na versão instalada

As falas vêm com cada versão (o dono edita no repositório e publica). A cópia ao lado do .exe é
trocada a cada atualização; `caminho_falas()` não muda. *Chamada minha:* sem cópia personalizada
por PC (uma cópia inteira em APPDATA ficaria sem as falas de versões novas; não vale a mistura).

### Procurar e baixar (`blip_desktop/atualizacao.py`, Python puro + uma thread)

- `procurar()`: GET `https://api.github.com/repos/danss0611-tech/blip-desktop/releases/latest`
  (timeout 10 s, `User-Agent: BlipDesktop/<versão>`). Lê `tag_name`, o asset `BlipSetup-*.exe`
  (url e tamanho) e o SHA-256 que o `publicar.py` escreve no corpo do release numa linha
  `sha256: <hex>`. Retorna a versão nova só se ela for **maior** que `__version__` (comparação
  semver numérica). Qualquer erro (rede, JSON, sem asset, sem sha): retorna nada, em silêncio.
- `baixar(url, destino, progresso)`: baixa para `%TEMP%\BlipUpdate\BlipSetup-x.y.z.exe` em
  pedaços, confere tamanho e SHA-256; arquivo errado é apagado e conta como falha.
- Tudo rodando numa thread comum (não Qt); o `app.py` consulta o estado a cada quadro
  (`ociosa / procurando / achou / baixando(fração) / pronto(caminho) / falhou`).
- Quando: 60 s depois de abrir (deixa a caixa e a chegada acontecerem) e depois a cada 4 h.
  Bandeja ganha **"Procurar atualização"** (manual; se não houver, ele diz uma fala curta de
  "nada novo") e mostra a versão atual numa linha desabilitada no topo do menu, *chamadas minhas*:
  ajudam a saber o que cada PC está rodando.
- Ao achar, **baixa logo**, sem perguntar (decisão do dono: "Calma aí").

### A cena (`Evento.ATUALIZAR` em `cenas.py` / `comportamento.py`)

Começa quando o download começa, com prioridade sobre o diretor. **Espera** (não começa) se ele
estiver em tela cheia/escondido, sendo arrastado, dormindo (acorda primeiro), ou no meio de uma
cena (cancela a cena do diretor normalmente, como o clique faz, e começa). Durante a cena:
clique não interrompe, inventário não abre, diretor e ocasiões não sorteiam nada.
*Chamadas minhas:* a espera não tem prazo enquanto o app estiver aberto; nada da atualização
pendente é guardado ao fechar (na próxima abertura ele procura de novo e baixa de novo). Com o
Blip **silenciado**, a cena acontece igual (rodinha, subida, caixa), só sem balões; o mesmo vale
para a resposta "nada novo" da bandeja.

1. **Achou.** Olhos viram a **rodinha de carregamento** (nova forma de olho `Forma.CARREGANDO`:
   um arco de ~270° girando dentro do contorno do olho, os dois olhos no mesmo ângulo) — cara nova
   `carregando`, que também vale nas falas com `[carregando]`. Fala `atualizacao_achou`.
2. **Baixando.** Fica no chão (ou na janela onde estiver), olhos girando; a cada ~6–9 s uma fala
   de `atualizando`. Se o download terminar antes da primeira fala acabar, segue mesmo assim depois
   que ela termina.
3. **Saindo.** Download pronto: fala `atualizacao_saindo` (comenta o que está acontecendo), liga a
   hélice e **sobe reto até sair inteiro pelo topo da tela** (precisa de um modo novo no `mundo`:
   voar até um ponto acima da área, sem o limite de `voar_para`). Enquanto sobe, uma ou duas falas
   de `atualizacao_subindo`, o balão acompanhando enquanto der. Saiu da tela: o app grava
   `atualizando_para = "x.y.z"` na config, roda
   `BlipSetup-x.y.z.exe /VERYSILENT /SUPPRESSMSGBOXES /NORESTART /SP-` (processo separado,
   desanexado) e fecha.
4. **Volta.** A versão nova abre pelo instalador, a caixa de papelão desce como em toda abertura;
   ao sair da caixa, se `atualizando_para` bate com `__version__`, diz `atualizou` (no lugar de
   `caixa`/`abrir`) e limpa o campo.

**Se o download falhar** (rede caiu, hash errado): olhos voltam ao normal, fala
`atualizacao_falhou` (curta, sem drama técnico), tenta de novo no próximo ciclo de 4 h.
**Se o instalador falhar** depois que o Blip saiu: o Inno desfaz a cópia e o Blip velho fica
intacto, mas fechado; ele volta quando o PC ligar de novo (atalho de inicialização) ou a pessoa
abrir pelo menu. Se na abertura `atualizando_para` existir e **não** bater com `__version__`,
limpa o campo e diz `atualizacao_falhou` depois da caixa. *Risco aceito, chamada minha*: um vigia
extra para reabrir o Blip não compensa.

### Falas novas (`falas_desktop.md`, na voz do Blip)

Gatilhos: `atualizacao_achou`, `atualizando`, `atualizacao_saindo`, `atualizacao_subindo`,
`atualizou`, `atualizacao_falhou`, `atualizacao_nada` (procurou pela bandeja e não tem). Vários
blocos cada, entrados na tabela de gatilhos do topo. Exemplos do dono: "Atualizando...| Calma aí.",
"Achei uma atualização.| Espera um pouco." Exemplos de saída: "Vou ali trocar de versão.| Não mexe
em nada.", "Se eu não voltar,| a culpa é do Windows."

### Publicar (`ferramentas/publicar.py`)

`python ferramentas/publicar.py 1.1.0 "o que mudou"`:

1. Recusa se a árvore git estiver suja ou se a versão não for maior que a atual.
2. Escreve `__version__`, roda os testes, roda `empacotar.py`, roda o `ISCC.exe` com
   `/DVersao=1.1.0` (acha o ISCC no caminho padrão do Inno Setup ou no PATH).
3. Calcula o SHA-256 do setup; commit "release: v1.1.0", tag `v1.1.0`, push.
4. `gh release create v1.1.0 dist/BlipSetup-1.1.0.exe --title "Blip 1.1.0" --notes "<o que mudou>\n\nsha256: <hex>"`.

`publicar.py` só publica a partir do branch `main` (recusa em outro).

O primeiro uso é feito uma vez, junto com o dono, e cada passo externo espera o "pode" dele:
(1) o trabalho atual (branch `falas-personalidade`) entra no `main`; (2) varredura do histórico
atrás de dados pessoais ou segredos — se aparecer algo, para e o dono decide entre reescrever o
histórico ou começar o repositório público com um commit só; (3) criar o repositório público
`danss0611-tech/blip-desktop` e enviar; (4) publicar a 1.0.0. A versão 1.0.0 instalada à mão nos 15 PCs é a última que precisa de alguém.

### LEIA-ME

Seção "Instalar" (baixar o `BlipSetup` do release, o aviso do SmartScreen com "Mais informações →
Executar assim mesmo") e "Publicar uma versão" (instalar o Inno Setup uma vez, o comando).

## Testes

- `atualizacao.py`: comparação de versões; leitura do JSON do release (com/sem asset, sem sha,
  tag estranha); download com hash certo/errado (servidor falso local ou `urlopen` trocado);
  agenda de 60 s / 4 h.
- Cena: com um estado de atualização falso, a sequência achou → baixando (falas periódicas) →
  saindo → fora do topo → pedido de "instalar e sair"; espera tela cheia/arrasto; clique não
  cancela; falha volta ao normal.
- `mundo`: subir para fora do topo termina com o Blip inteiro acima da área.
- `rosto`: `Forma.CARREGANDO` existe, cara `carregando` resolve.
- Config: `atualizando_para` lido/gravado e tolerante a lixo.
- `inicio_win.py`: ligar/desligar/consultar o valor do Run (com um registro falso nos testes; a
  chave de verdade só à mão).
- Folha de conferência: `python ferramentas/folha.py cena SAIDA.gif ATUALIZAR` para ver a rodinha
  e a subida.
- Instalador e `publicar.py`: conferidos à mão (instalar, abrir com o Windows, atualizar de 1.0.0
  para 1.0.1 de verdade, desinstalar).

## Fica com quem construir

- Desenho exato da rodinha (espessura, velocidade, se tem "rabo" esmaecido).
- Velocidade da subida e quantas falas cabem nela.
- Nomes internos, divisão de funções, como a thread conversa com o motor.
- Texto das falas além dos exemplos (na voz do `falas_desktop.md`).
