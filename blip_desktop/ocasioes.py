"""Ocasiões: o Blip reage ao que o PC está fazendo.

Três fontes, uma fila só (Python puro, sem Qt nem Win32):

- **app em uso**: a categoria do programa na frente (editor de texto, navegador, música...),
  depois de alguns segundos nele e com folgas para não virar encheção;
- **rotina do dia**: café de manhã, lanche no almoço, sexta-feira, madrugada...
  (cada uma uma vez por dia, em hora sorteada dentro da faixa);
- **sinais do sistema**: volume no máximo, troca de janela em rajada, Caps Lock esquecido,
  muito copiar e colar, Spotify tocando.

`tick` só é chamado com o Blip livre; devolve a `Ocasiao` a encenar. Com a pessoa em foco
(tecla ou mouse há pouco, `movimento.em_foco`) programa e rotina esperam a pausa; os sinais
não, porque reagem a algo que acabou de acontecer (a cena está em
`cenas.py`, roteiro por nome). O ritmo da pessoa (`ritmo.py`) entra como sinal também:
reencontro, volta do almoço e o espreguiçar depois de muito foco (este, só na pausa). Só lê sinais; nunca guarda o que você digita, copia ou abre:
do programa só entra a categoria; do que é copiado, só quantas vezes.
"""
from __future__ import annotations

import random
from collections import deque
from dataclasses import dataclass


@dataclass(frozen=True)
class Ocasiao:
    chave: str                  # identifica (folgas e rotina do dia)
    gatilho: str                # a fala (falas_desktop.md)
    roteiro: str = "comentar"   # a cena (cenas.ROTEIROS)
    cara: str = ""              # expressão de `reacoes`, quando o roteiro é "comentar"


# ------------------------------------------------------------------ app em uso
EXES: dict[str, str] = {}
for _cat, _nomes in {
    "editor": "notepad.exe notepad++.exe winword.exe wordpad.exe obsidian.exe onenote.exe "
              "typora.exe notion.exe sublime_text.exe",
    "navegador": "chrome.exe msedge.exe firefox.exe brave.exe opera.exe vivaldi.exe arc.exe",
    "musica": "spotify.exe wmplayer.exe music.ui.exe itunes.exe",
    "video": "vlc.exe mpc-hc64.exe mpc-hc.exe potplayermini64.exe",
    "planilha": "excel.exe scalc.exe",
    "apresentacao": "powerpnt.exe simpress.exe",
    "terminal": "windowsterminal.exe cmd.exe powershell.exe pwsh.exe mintty.exe",
    "chat": "discord.exe whatsapp.exe whatsapp.root.exe telegram.exe slack.exe signal.exe",
    # reunião: sem reação (sem APPS) e o Blip fica quieto (recolhimento.py)
    "reuniao": "teams.exe ms-teams.exe zoom.exe webexmta.exe ciscowebexstart.exe "
               "googlemeet.exe gotomeeting.exe",
    "gerenciador": "taskmgr.exe",
    "paint": "mspaint.exe paintstudio.view.exe",
    "pdf": "acrord32.exe acrobat.exe sumatrapdf.exe foxitpdfreader.exe foxitpdfeditor.exe "
           "pdfxedit.exe",
    "email": "outlook.exe olk.exe thunderbird.exe hxoutlook.exe",
    "edicao": "photoshop.exe illustrator.exe gimp-2.10.exe gimp-3.0.exe krita.exe inkscape.exe "
              "affinityphoto.exe affinityphoto2.exe affinitydesigner2.exe paintdotnet.exe "
              "afterfx.exe resolve.exe kdenlive.exe shotcut.exe",
}.items():
    for _n in _nomes.split():
        EXES[_n] = _cat
EXES["adobe premiere pro.exe"] = "edicao"          # o único nome com espaço

APPS: dict[str, Ocasiao] = {
    "editor": Ocasiao("app_editor", "app_editor", "lupa"),
    "navegador": Ocasiao("app_navegador", "app_navegador", cara="atento"),
    "musica": Ocasiao("app_musica", "app_musica", "dancar"),
    "video": Ocasiao("app_video", "app_video", cara="encantado"),
    "planilha": Ocasiao("app_planilha", "app_planilha", cara="pensando"),
    "apresentacao": Ocasiao("app_apresentacao", "app_apresentacao", cara="entediado"),
    "explorador": Ocasiao("app_explorador", "app_explorador", cara="pergunta"),
    "terminal": Ocasiao("app_terminal", "app_terminal", cara="tramando"),
    "chat": Ocasiao("app_chat", "app_chat", cara="segredo"),
    "gerenciador": Ocasiao("app_gerenciador", "app_gerenciador", cara="pego"),
    "paint": Ocasiao("app_paint", "app_paint", cara="animado"),
    "pdf": Ocasiao("app_pdf", "app_pdf", "ler_junto"),
    "email": Ocasiao("app_email", "app_email", cara="entediado"),
    "edicao": Ocasiao("app_edicao", "app_edicao", cara="encantado"),
}

DWELL_APP_S = 6.0          # tempo no programa antes de comentar (Alt+Tab passando não vale)
ESPERA_APP_S = 240.0       # entre duas reações a programas
POR_CATEGORIA_S = 1500.0   # a mesma categoria só de novo depois disso
CHANCE_APP = 0.7
VALIDADE_APP_S = 600.0     # o comentário de programa espera a pausa da pessoa até isso
REAVALIA_S = 60.0          # ficou no mesmo programa: tenta de novo a cada minuto (as folgas mandam)
FATOR_AGITACAO = {"calmo": 1.8, "normal": 1.0, "agitado": 0.6}


def categoria_app(exe: str, classe: str = "") -> str | None:
    """Categoria do programa pelo nome do executável (a pasta do Windows só vale com a janela
    de pastas; o resto do explorer.exe é a barra e a área de trabalho)."""
    e = (exe or "").lower()
    if e == "explorer.exe":
        return "explorador" if classe == "CabinetWClass" else None
    return EXES.get(e)


# ------------------------------------------------------------------ sinais do sistema
@dataclass(frozen=True)
class Sinal:
    ocasiao: Ocasiao
    espera_s: float            # folga entre duas reações ao mesmo sinal
    validade_s: float = 30.0   # espera o Blip ficar livre até isso
    so_na_pausa: bool = False  # em foco espera a pausa (o espreguiçar junto)


SINAIS: dict[str, Sinal] = {
    "volume_max": Sinal(Ocasiao("volume_max", "volume_max", "tampar_ouvidos"), 600.0),
    "troca_rapida": Sinal(Ocasiao("troca_rapida", "troca_rapida", "tonto"), 900.0),
    "caps": Sinal(Ocasiao("caps", "caps_lock", cara="surpreso"), 1200.0),
    "copiou": Sinal(Ocasiao("copiou", "copiou_muito", cara="piscadela"), 1200.0),
    "spotify": Sinal(Ocasiao("spotify", "spotify", cara="pensando"), 2400.0),
    # ritmo da pessoa (ritmo.py): no momento em que ela volta, ou na pausa depois de muito foco
    "voltou_pausa": Sinal(Ocasiao("voltou_pausa", "reencontro", "reencontro"), 0.0, 60.0),
    "voltou_almoco": Sinal(Ocasiao("voltou_almoco", "voltou_almoco", cara="feliz"), 0.0, 60.0),
    "muito_foco": Sinal(Ocasiao("muito_foco", "", "espreguicar_junto"), 0.0, 60.0, True),
}
VALIDADE_SINAL_S = 30.0
VOLUME_MAX, VOLUME_ANTES = 0.98, 0.9      # sobe a ≥ 98 % vindo de < 90 %
TROCAS_N, TROCAS_JANELA_S = 6, 8.0        # 6 janelas diferentes em 8 s
CAPS_S = 20.0                             # Caps Lock ligado por 20 s seguidos
COPIAS_N, COPIAS_JANELA_S = 8, 60.0       # 8 cópias em 1 min
SPOTIFY_S = 15.0                          # Spotify tocando há 15 s seguidos


# ------------------------------------------------------------------ rotina do dia
@dataclass(frozen=True)
class Faixa:
    ocasiao: Ocasiao
    h0: int                    # de h0 (inclusive) a h1 (exclusive)
    h1: int
    dias: frozenset | None = None      # 0 = segunda ... 6 = domingo
    substitui: tuple[str, ...] = ()    # faixas que ficam "feitas" quando esta acontece
    repete_s: float = 0.0              # > 0: vale de novo depois disso (em vez de 1 por dia)

    @property
    def chave(self) -> str:
        return self.ocasiao.chave


ROTINA: tuple[Faixa, ...] = (
    Faixa(Ocasiao("rot_segunda", "rotina_segunda", "cafe"), 6, 11, frozenset({0}), ("rot_manha",)),
    Faixa(Ocasiao("rot_manha", "rotina_manha", "cafe"), 6, 11),
    Faixa(Ocasiao("rot_almoco", "rotina_almoco", "lanche"), 12, 14),
    Faixa(Ocasiao("rot_tarde", "rotina_tarde", "cafe"), 15, 17),
    Faixa(Ocasiao("rot_sexta", "rotina_sexta", "comemorar"), 17, 24, frozenset({4}), ("rot_fim",)),
    Faixa(Ocasiao("rot_fim", "rotina_fim", "espreguicar"), 18, 20),
    Faixa(Ocasiao("rot_noite", "rotina_noite", cara="bocejo"), 22, 24),
    Faixa(Ocasiao("rot_madrugada", "rotina_madrugada", cara="sonolento"), 0, 4, repete_s=2700.0),
)
DUE_MIN_S, DUE_MAX_S = 20.0, 240.0        # a hora exata dentro da faixa é sorteada
ENTRE_OCASIOES_S = 25.0


def dia_da_semana(dia: int) -> int:
    """0 = segunda ... 6 = domingo, a partir de `date.toordinal()` (o dia 1 foi segunda)."""
    return (dia - 1) % 7


@dataclass
class _Pendente:
    ocasiao: Ocasiao
    ate: float
    tipo: str                  # "sinal" | "app"
    categoria: str | None = None
    pausa: bool = False        # sinal que só sai na pausa


class Ocasioes:
    def __init__(self, rng: random.Random | None = None):
        self._rng = rng or random.Random()
        self.feitos: dict[str, int] = {}       # faixa -> dia (ordinal) em que já aconteceu
        self.ao_marcar = None                  # chamado quando `feitos` muda (para salvar)
        self._fila: list[_Pendente] = []
        self._cat: str | None = None
        self._cat_avalia_em = 0.0
        self._ult_app = -1e9
        self._ult_cat: dict[str, float] = {}
        self._ult_sinal: dict[str, float] = {}
        self._ult_repete: dict[str, float] = {}
        self._ult = -1e9
        self._due: dict[str, float] = {}
        self._hwnd: int | None = None
        self._trocas: deque[float] = deque()
        self._caps_desde: float | None = None
        self._copias: deque[float] = deque()
        self._seq: int | None = None
        self._volume: float | None = None
        self._spotify_desde: float | None = None

    # ------------------------------------------------------------ persistência
    def carregar(self, feitos) -> None:
        """Aceita só {faixa conhecida: dia inteiro} (config estranha é ignorada)."""
        nomes = {f.chave for f in ROTINA}
        if isinstance(feitos, dict):
            self.feitos = {k: v for k, v in feitos.items()
                           if k in nomes and isinstance(v, int) and not isinstance(v, bool)}

    # ------------------------------------------------------------ entradas
    def app(self, agora: float, categoria: str | None, hwnd: int | None = None,
            agitacao: str = "normal") -> None:
        """A cada leitura da janela ativa. `hwnd` None = barra, menu Iniciar, Alt+Tab (não conta)."""
        if hwnd is not None and hwnd != self._hwnd:
            if self._hwnd is not None:
                self._trocas.append(agora)
                while self._trocas and agora - self._trocas[0] > TROCAS_JANELA_S:
                    self._trocas.popleft()
                if len(self._trocas) >= TROCAS_N:
                    self._trocas.clear()
                    self.sinal(agora, "troca_rapida")
            self._hwnd = hwnd
        if categoria != self._cat:
            self._cat, self._cat_avalia_em = categoria, agora + DWELL_APP_S
            self._fila = [p for p in self._fila if p.categoria in (None, categoria)]
        elif categoria is not None and agora >= self._cat_avalia_em:
            self._cat_avalia_em = agora + REAVALIA_S
            self._avaliar_app(agora, categoria, agitacao)

    def _avaliar_app(self, agora: float, cat: str, agitacao: str) -> None:
        f = FATOR_AGITACAO.get(agitacao, 1.0)
        if cat not in APPS or agora - self._ult_app < ESPERA_APP_S * f:
            return
        if agora - self._ult_cat.get(cat, -1e9) < POR_CATEGORIA_S * f:
            return
        if any(p.categoria == cat for p in self._fila) or self._rng.random() >= CHANCE_APP:
            return
        self._fila.append(_Pendente(APPS[cat], agora + VALIDADE_APP_S, "app", cat))

    def sinal(self, agora: float, chave: str) -> None:
        s = SINAIS.get(chave)
        if s is None or agora - self._ult_sinal.get(chave, -1e9) < s.espera_s:
            return
        if any(p.ocasiao is s.ocasiao for p in self._fila):
            return
        self._fila.append(_Pendente(s.ocasiao, agora + s.validade_s, "sinal", pausa=s.so_na_pausa))

    def volume(self, agora: float, nivel: float | None) -> None:
        """Volume mestre (0..1) lido pelo app. Só conta a subida até o máximo."""
        if nivel is None:
            return
        if nivel >= VOLUME_MAX and self._volume is not None and self._volume < VOLUME_ANTES:
            self.sinal(agora, "volume_max")
        self._volume = nivel

    def caps(self, agora: float, ligado: bool) -> None:
        if not ligado:
            self._caps_desde = None
        elif self._caps_desde is None:
            self._caps_desde = agora
        elif agora - self._caps_desde >= CAPS_S:
            self._caps_desde = agora + 1e9           # uma vez por vez que ligou
            self.sinal(agora, "caps")

    def copias(self, agora: float, seq: int | None) -> None:
        """Número de sequência da área de transferência (só conta mudanças; o conteúdo
        nunca é lido)."""
        if seq is None:
            return
        if self._seq is not None and seq != self._seq:
            self._copias.extend([agora] * min(max(seq - self._seq, 1), COPIAS_N))
            while self._copias and agora - self._copias[0] > COPIAS_JANELA_S:
                self._copias.popleft()
            if len(self._copias) >= COPIAS_N:
                self._copias.clear()
                self.sinal(agora, "copiou")
        self._seq = seq

    def spotify(self, agora: float, tocando: bool | None) -> None:
        """Spotify tocando há SPOTIFY_S seguidos: um sinal por vez que começou a tocar."""
        if tocando is None:
            return
        if not tocando:
            self._spotify_desde = None
        elif self._spotify_desde is None:
            self._spotify_desde = agora
        elif agora - self._spotify_desde >= SPOTIFY_S:
            self._spotify_desde = agora + 1e9
            self.sinal(agora, "spotify")

    # ------------------------------------------------------------ saída
    def tick(self, agora: float, hora: int, dia: int, agitacao: str = "normal",
             em_foco: bool = False) -> Ocasiao | None:
        """Com o Blip livre: a ocasião a encenar agora, ou None. Em foco só os sinais saem
        (programa e rotina ficam na fila e na hora sorteada até a pausa)."""
        self._fila = [p for p in self._fila if p.ate > agora]
        if agora - self._ult < ENTRE_OCASIOES_S:
            return None
        for p in self._fila:
            if p.tipo == "sinal" and not (em_foco and p.pausa):
                self._fila.remove(p)
                self._ult_sinal[p.ocasiao.chave] = agora
                return self._disparou(agora, p.ocasiao)
        faixa = self._rotina(agora, hora, dia, em_foco)
        if faixa is not None:
            return self._disparou(agora, faixa.ocasiao)
        if em_foco:
            return None
        for p in self._fila:
            if p.tipo == "app" and p.categoria == self._cat:
                self._fila.remove(p)
                self._ult_cat[p.categoria] = agora
                return self._disparou(agora, p.ocasiao)
        return None

    def _disparou(self, agora: float, o: Ocasiao) -> Ocasiao:
        self._ult = self._ult_app = agora         # uma ocasião segura as de programa por um tempo
        return o

    def _rotina(self, agora: float, hora: int, dia: int, em_foco: bool = False) -> Faixa | None:
        if dia <= 0:                              # sem calendário (testes, relógio quebrado)
            return None
        semana = dia_da_semana(dia)
        for f in ROTINA:
            if not (f.h0 <= hora < f.h1 and (f.dias is None or semana in f.dias)):
                self._due.pop(f.chave, None)
                continue
            if f.repete_s:
                if agora - self._ult_repete.get(f.chave, -1e9) < f.repete_s:
                    continue
            elif self.feitos.get(f.chave) == dia:
                continue
            due = self._due.setdefault(f.chave, agora + self._rng.uniform(DUE_MIN_S, DUE_MAX_S))
            if agora < due or em_foco:              # em foco: espera a pausa (a hora já sorteada fica)
                continue
            del self._due[f.chave]
            if f.repete_s:
                self._ult_repete[f.chave] = agora
            else:
                self.feitos[f.chave] = dia
            for outra in f.substitui:
                self.feitos[outra] = dia
            if not f.repete_s and self.ao_marcar is not None:
                self.ao_marcar()
            return f
        return None
