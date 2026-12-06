; Installateur Windows de l'application Smart Grid (version simple).
; Prerequis sur l'ordinateur cible : Python 3.10 ou plus recent (python.org, case "Add Python to PATH").
; Compilation : installer Inno Setup 6 (jrsoftware.org), ouvrir ce fichier, menu Build > Compile.
; Ce fichier doit rester dans le dossier installer/ du depot : les chemins sont relatifs a ce dossier.

#define AppName "Smart Grid : stocker ou non"
#define AppVersion "1.0"

[Setup]
AppId={{B6C1E4A2-5D7F-4E3B-9A18-2F0C6D8E7A41}
AppName={#AppName}
AppVersion={#AppVersion}
DefaultDirName={localappdata}\SmartGrid
DefaultGroupName=Smart Grid
PrivilegesRequired=lowest
OutputDir=output
OutputBaseFilename=SmartGrid_Setup
Compression=lzma2
SolidCompression=yes
WizardStyle=modern
DisableProgramGroupPage=yes

[Languages]
; Si la compilation signale que French.isl est introuvable, supprimer ces deux lignes (l'installateur sera en anglais).
Name: "french"; MessagesFile: "compiler:Languages\French.isl"

[Tasks]
Name: "desktopicon"; Description: "Creer un raccourci sur le Bureau"; GroupDescription: "Raccourcis :"

[Files]
Source: "..\src\*"; DestDir: "{app}\src"; Excludes: "__pycache__,*.pyc"; Flags: recursesubdirs ignoreversion
Source: "..\models\*.joblib"; DestDir: "{app}\models"; Flags: ignoreversion
Source: "..\data\processed\dataset.parquet"; DestDir: "{app}\data\processed"; Flags: ignoreversion
Source: "..\requirements.txt"; DestDir: "{app}"; Flags: ignoreversion
Source: "..\.streamlit\config.toml"; DestDir: "{app}\.streamlit"; Flags: ignoreversion
Source: "lancer.bat"; DestDir: "{app}"; Flags: ignoreversion
Source: "setup_env.bat"; DestDir: "{app}"; Flags: ignoreversion

[Icons]
Name: "{autoprograms}\Smart Grid"; Filename: "{app}\lancer.bat"; WorkingDir: "{app}"
Name: "{autodesktop}\Smart Grid"; Filename: "{app}\lancer.bat"; WorkingDir: "{app}"; Tasks: desktopicon

[Run]
; Cree l'environnement Python et installe les bibliotheques (quelques minutes, fenetre de commandes visible).
Filename: "{app}\setup_env.bat"; WorkingDir: "{app}"; StatusMsg: "Installation des bibliotheques Python (quelques minutes)..."; Flags: waituntilterminated
Filename: "{app}\lancer.bat"; WorkingDir: "{app}"; Description: "Lancer l'application maintenant"; Flags: postinstall nowait skipifsilent

[UninstallDelete]
Type: filesandordirs; Name: "{app}\.venv"
Type: filesandordirs; Name: "{app}\logs"

[Code]
function InitializeSetup(): Boolean;
var
  rc: Integer;
begin
  Result := True;
  if not (Exec('cmd.exe', '/c python --version', '', SW_HIDE, ewWaitUntilTerminated, rc) and (rc = 0)) then
    if not (Exec('cmd.exe', '/c py -3 --version', '', SW_HIDE, ewWaitUntilTerminated, rc) and (rc = 0)) then
    begin
      MsgBox('Python 3.10 ou plus recent est necessaire. Installez-le depuis python.org (cochez "Add Python to PATH"), puis relancez cet installateur.', mbError, MB_OK);
      Result := False;
    end;
end;
