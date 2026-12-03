# Blip Desktop

O Blip na tela do PC: sem moldura, sempre por cima, e sem ronco.

**Abrir:** dê dois cliques em `abrir_blip_desktop.bat` (instala o PySide6 na primeira vez).
Ou, nesta pasta: `python -m blip_desktop`.

**O que ele faz**
- Os olhos seguem o mouse; chegou perto, ele fica atento.
- Clique nele: carinho com corações. Arraste: ele vai para onde você quiser e cai na borda de baixo.
- Passeia pela borda de baixo, pisca e dorme depois de 2 minutos com o mouse parado.
- De vez em quando fala, com as falas de `blip_banco_de_falas.md` (cópia do banco do aparelho).
- Ícone na bandeja: Silenciar, frequência da fala (pouco/normal/muito) e Sair.

**Config:** `%APPDATA%\BlipDesktop\config.json`.

**Testes:** `python -m pytest tests -v`

**Futuro:** `blip_desktop/ponte.py` é a interface vazia para falar com o Blip dispositivo.
