; Instalador do Blip Desktop (Inno Setup 6), por usuário, sem administrador.
;
;   ISCC.exe /DVersao=1.0.0 /DRaiz=C:\dev\blip-desktop ferramentas\blip.iss
;
; Precisa do dist\Blip\ (python ferramentas/empacotar.py) e do build\blip.ico.
; O mesmo setup instala (com janelas) e atualiza (o Blip roda com /VERYSILENT).
; O AppId é fixo: cada versão nova substitui a anterior. NUNCA mude.

#ifndef Versao
  #error Passe /DVersao=X.Y.Z
#endif
#ifndef Raiz
  #define Raiz ".."
#endif

#define Run "Software\Microsoft\Windows\CurrentVersion\Run"

[Setup]
AppId={{4ABFB251-BA78-4B20-AE42-5F6CC3C4BBAE}
AppName=Blip
AppVersion={#Versao}
AppVerName=Blip {#Versao}
AppPublisher=Blip
DefaultDirName={localappdata}\Programs\Blip
DisableDirPage=yes
DisableProgramGroupPage=yes
DisableReadyPage=yes
PrivilegesRequired=lowest
OutputDir={#Raiz}\dist
OutputBaseFilename=BlipSetup-{#Versao}
SetupIconFile={#Raiz}\build\blip.ico
UninstallDisplayIcon={app}\Blip.exe
UninstallDisplayName=Blip
WizardStyle=modern
CloseApplications=no
RestartApplications=no
Compression=lzma2
SolidCompression=yes

[Languages]
Name: "pt"; MessagesFile: "compiler:Languages\BrazilianPortuguese.isl"

[Tasks]
Name: "iniciar"; Description: "Abrir o Blip junto com o Windows"

[Files]
Source: "{#Raiz}\dist\Blip\*"; DestDir: "{app}"; Flags: recursesubdirs createallsubdirs ignoreversion

[Icons]
Name: "{userprograms}\Blip"; Filename: "{app}\Blip.exe"

[Run]
Filename: "{app}\Blip.exe"; Description: "Abrir o Blip"; Flags: nowait postinstall skipifsilent
Filename: "{app}\Blip.exe"; Flags: nowait; Check: WizardSilent

[Code]
const
  MUTEX = 'BlipDesktop';

var
  Instalou: Boolean;               { chegou ao fim da cópia (ssPostInstall) }

function BlipAberto(): Boolean;
begin
  Result := CheckForMutexes(MUTEX);
end;

{ Espera o Blip fechar (na atualização ele mesmo fecha logo depois de rodar o setup). }
function EsperarFechar(Segundos: Integer): Boolean;
var
  I: Integer;
begin
  for I := 1 to Segundos * 2 do
  begin
    if not BlipAberto() then
    begin
      Result := True;
      Exit;
    end;
    Sleep(500);
  end;
  Result := not BlipAberto();
end;

function InitializeSetup(): Boolean;
begin
  Instalou := False;
  if WizardSilent then
  begin
    Result := EsperarFechar(30);           { atualização: o Blip está fechando sozinho }
    Exit;                                  { não fechou: desiste sem mexer em nada }
  end;
  Result := not BlipAberto();
  while not Result do
  begin
    if MsgBox('O Blip está aberto. Feche pelo ícone da bandeja (Sair) e clique em Repetir.',
              mbInformation, MB_RETRYCANCEL) = IDCANCEL then
      Exit;
    Result := EsperarFechar(5);
  end;
end;

{ "Abrir com o Windows": só a instalação com janelas grava ou apaga. A silenciosa
  (atualização) não mexe, para não desfazer o que a pessoa escolheu na bandeja. }
procedure CurStepChanged(CurStep: TSetupStep);
begin
  if CurStep = ssPostInstall then
    Instalou := True;
  if (CurStep = ssPostInstall) and not WizardSilent then
  begin
    if WizardIsTaskSelected('iniciar') then
      RegWriteStringValue(HKCU, '{#Run}', 'Blip', '"' + ExpandConstant('{app}\Blip.exe') + '"')
    else
      RegDeleteValue(HKCU, '{#Run}', 'Blip');
  end;
end;

{ Atualização silenciosa que não chegou ao fim (Blip não fechou, cópia desfeita): o Blip
  velho já tinha saído, então abre ele de novo. Se ainda estiver aberto, o novo só sai. }
procedure DeinitializeSetup();
var
  Exe: String;
  Codigo: Integer;
begin
  if WizardSilent and not Instalou then
  begin
    Exe := ExpandConstant('{localappdata}\Programs\Blip\Blip.exe');
    if FileExists(Exe) then
      Exec(Exe, '', '', SW_SHOWNORMAL, ewNoWait, Codigo);
  end;
end;

function InitializeUninstall(): Boolean;
begin
  Result := not BlipAberto();
  while not Result do
  begin
    if UninstallSilent then
      Exit;
    if MsgBox('O Blip está aberto. Feche pelo ícone da bandeja (Sair) e clique em Repetir.',
              mbInformation, MB_RETRYCANCEL) = IDCANCEL then
      Exit;
    Result := EsperarFechar(5);
  end;
end;

procedure CurUninstallStepChanged(CurUninstallStep: TUninstallStep);
begin
  if CurUninstallStep = usPostUninstall then
    RegDeleteValue(HKCU, '{#Run}', 'Blip');
end;
