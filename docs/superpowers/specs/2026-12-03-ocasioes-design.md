# Ocasiões: o Blip reage ao que o PC está fazendo (design curto)

## Intenção
Fazer o Blip parecer vivo no PC *do dono*: ele nota o programa em uso, a hora e o dia, e alguns
sinais comuns do sistema (volume, Caps Lock...) e reage com cena e fala, no jeito dele (seco,
afeto negado, reclama mas faz).

## O que entra
1. **Programa em uso**: categoria pelo nome do executável (editor de texto, navegador, música,
   vídeo, planilha, apresentação, pastas, terminal, chat, Gerenciador de Tarefas, Paint).
   Editor de texto: ele "revisa" com a lupa. Música: dança.
2. **Rotina do dia**: café de manhã (6–11h; segunda tem o seu), lanche no almoço (12–14h),
   café da tarde (15–17h), fim de expediente (18–20h), sexta à noite (17–24h, no lugar do fim de
   expediente), noite (22–24h, boceja), madrugada (0–4h, a cada 45 min, manda dormir).
   Cada faixa acontece uma vez por dia, em hora sorteada dentro dela, e o dia fica gravado na
   config para não repetir ao reabrir.
3. **Sinais do sistema**: volume subiu ao máximo (tapa os ouvidos), 6 janelas em 8 s (tonto),
   Caps Lock ligado por 20 s (avisa), 8 cópias em 1 min (comenta).

## Não entra (anti-objetivos)
- Nada de ler título de janela, conteúdo copiado ou o que se digita: do programa só a categoria;
  da área de transferência só um contador; do teclado só a luz do Caps Lock.
- Nada de mexer em janelas, volume ou cursor: só lê.
- Não vira encheção: folgas entre reações e por categoria, e a agitação da bandeja as escala
  (calmo ×1,8, agitado ×0,6).
- Programas de código (VS Code etc.) ficam de fora a pedido do dono.

## Abordagens consideradas
- **A (escolhida): motor de ocasiões + uma cena genérica** (`Evento.OCASIAO` com roteiros por
  nome). Reusa a Diretora (uma cena por vez, clique cancela, flagra, tela cheia) e as falas. Trade-off:
  o diretor aleatório e o motor são duas fontes de eventos; o motor tem prioridade só quando há
  algo pendente e o Blip está livre.
- B: cada reação como `Evento` novo no catálogo do diretor. Mais uniforme, mas o diretor sorteia
  por peso e cota por hora; reações a fatos do PC precisam disparar *por causa do fato*.
- C: reagir direto no `Comportamento` (sem cena). Mais simples, mas sem gestos nem adereços e sem o
  cancelamento limpo que a Diretora dá.

## Decisões (minhas, para o dono conferir)
- Programa: 6 s na frente antes de comentar; 4 min entre reações a programas; 25 min por
  categoria; 70 % de chance; reavalia a cada minuto enquanto fica no mesmo programa.
- Prioridade: sinal do sistema > rotina do dia > programa. 25 s mínimos entre duas ocasiões.
- Sem calendário (`dia <= 0`, usado nos testes) a rotina não acontece.
- Volume: só reage à *subida* até o máximo (≥ 98 % vindo de < 90 %); abrir o app com o volume já
  no máximo não conta. Folga de 10 min.
- Lê o volume pelo Core Audio via ctypes (sem dependência nova).
- Lanche: adereço novo (`lanche`), desenhado como o café.
- Ocasiões falam sempre que possível (diferente das cenas de adereço, que falam 1 vez em 2). Com o
  Blip silenciado a cena acontece sem balão.

## Fica para o construtor
Ver `docs/superpowers/ideias.md`: mais categorias, modo reunião, sono ciente do teclado.
