# Regras do Blip Desktop

O Blip é um **companheiro de PC de escritório**, a caminho da Steam. Toda mudança passa por
estas regras. O porquê de cada uma está em `docs/diagnostico-steam.md`.

## 1. O teste do escritório (vale para toda ideia nova)

Antes de fazer uma cena, fala, item ou reação, responder **sim** às quatro:

1. **Não atrapalha?** Não rouba foco, não cobre o que a pessoa está usando, não pega clique
   fora da cabeça dele/do objeto.
2. **Some quando deve?** Em tela cheia, reunião (microfone/câmera em uso), apresentação e
   "Não incomodar" do Windows: sem balão e sem cena chamativa.
3. **Passaria num compartilhamento de tela com o chefe?** Nada que assuste ("seu PC quebrou"),
   envergonhe ou pareça espionagem.
4. **Dá para desligar?** Tudo que fala, se mexe muito ou usa rede tem como ser desligado.

## 2. Privacidade

- Do Windows, **só ler**, e só o mínimo: categoria do programa, nunca o título da janela,
  nunca o texto digitado ou copiado (da área de transferência, só a contagem).
- Ler título de janela, ou qualquer coisa nova, **só com opção ligada pela pessoa**, sem
  guardar o texto.
- **Nada sai do PC sem a pessoa ter ligado.** Rede vem desligada por padrão.
- Quem recebe algo de outro Blip pode **bloquear** quem mandou.
- As falas podem *brincar* com o que ele vê, nunca *afirmar* que leu o que não leu.

## 3. Arquitetura

- **Lógica em Python puro, Qt só no desenho e nas janelas.** Módulo de lógica não importa
  PySide6 (`mundo`, `animacao`, `rosto`, `comportamento`, `diretor`, `cenas`, `aderecos`,
  `ocasioes`, `linhas`, `correio`, `config`...).
- **O `Comportamento` não cresce mais.** Coisa nova vira módulo próprio (um "sistema" com
  `passo(dt, ...)` e avisos de saída); o `Comportamento` só chama e junta. Ao mexer numa parte
  dele, preferir extrair essa parte antes.
- Extrair/refatorar **sem mudar comportamento**, um pedaço por vez, suíte verde a cada passo.
- Item novo do inventário: classe em `aderecos.py` + linha em `FABRICAS`, nome em
  `textos/pt-BR.json` (`item.<nome>`), desenho em `desenho_aderecos.py` (o desenho segue
  `docs/estilo-visual.md` e tem `PEGA` se vai na mão), falas em `falas_desktop.md`, e no
  `correio.OBJETOS` se puder ir na carta.
- Código específico da Steam (Steamworks, nuvem) fica atrás de uma interface, como a `ponte`:
  a build sem Steam tem que continuar rodando.

## 4. Textos

- **Tudo o que a pessoa lê fica fora do código**: falas em `falas_desktop.md`; textos de menu,
  opções e avisos numa tabela de textos (preparado para inglês). Não espalhar string visível
  pelo código Qt.
- Voz do Blip (Bíblia, no topo de `falas_desktop.md`): seco, curto, egoísta, curioso; zoa o que
  a pessoa faz, nunca quem ela é. Ele mora no PC: nada de bateria, bolso ou botão.
- Nada de personagem, marca ou frase famosa de terceiros nas falas e nas caras.

### 4.1 Fala, cara, ação e ambiente contam a mesma coisa

A fala é sorteada só pelo gatilho: ela não sabe o que está na tela. Quem escreve (ou mexe numa
cena) tem que garantir que as quatro coisas batem:

1. **Fala × ação.** Ela não contradiz o que o corpo está fazendo naquele instante. Se a cena
   mostra ele bebendo, nada de "eu não bebo"; se ele está no ar, nada de "pousei".
2. **Fala × cara.** A marca `[nome]` combina com o sentido da frase e com a cara que o código já
   pôs no gatilho (ver o `_reagir`/`expressao` antes do `dizer`). Ex.: em `tonto` o código põe
   a cara de espiral (`Humor.ERRO`), então nenhuma fala ali termina `[feliz]`. Fala sem marca
   herda a cara da cena: conferir se essa cara serve para o texto.
3. **Fala × ambiente.** Não afirma nada sobre o mundo que possa estar falso na tela: objeto que
   não está lá, chapéu que ele pode não estar usando, hora, vapor, chão/janela. Se a fala só
   vale num estado, ela vai para um gatilho só desse estado (ou o estado entra no código),
   em vez de torcer para o sorteio acertar.
4. **Pensamento × situação.** `~pensamento~` e `pensamento`/`sonho` seguem o que ele está
   vivendo (dormindo sonha, lendo pensa no livro), sem voz e sem cara que pareça fala.

Ao criar ou mudar gatilho, cena ou reação: reler **todas** as falas daquele gatilho contra o que
o código mostra no momento do `dizer`, e anotar na tabela de gatilhos do `falas_desktop.md`
o estado em que ele é dito (cara, pose, objeto na mão) quando não for óbvio.

## 5. Peso

- Parado: até ~5% de **um** núcleo; escondido em tela cheia: < 1%. Mediu mais, investiga antes
  de juntar.
- Não desenhar o que não mudou; Win32 nunca por quadro (tela 10×/s, sinais 1×/s).
- Na bateria, gastar menos (meta: teto de 20 q/s).

## 6. Testes e conferência

- `python -m pytest tests -q` **verde antes de cada commit**. Sorteio sempre com semente nos testes.
- Bug: primeiro o teste que falha, depois a correção.
- Mudança visual: conferir com `ferramentas/folha.py` ou `ferramentas/admin.py`, não só com teste.
- Para verificar no app de verdade: `python ferramentas/admin.py` (config separada).

## 7. Repositório

- Fim de linha **LF** (quando o `.gitattributes` entrar, ele manda).
- Commits pequenos, em português, no estilo `feat:`, `fix:`, `test:`, `refactor:`, `release:`.
- Versão nova só por `ferramentas/publicar.py`.
- Decisão que não é óbvia vai para `docs/superpowers/decisoes-repaginacao.md`
  (o quê — por quê — o que custa se estiver errado). Ideia nova ou descartada vai para
  `docs/superpowers/ideias.md`.
- `dist/`, `build/` e `ferramentas/saida/` nunca entram no git.
