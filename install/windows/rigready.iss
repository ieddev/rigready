; RigReady - Windows installer (Inno Setup 6). Built by .github/workflows/programs.yml after PyInstaller.
; Installs per user, without administrator rights: RigReady.exe + _internal\ and hamlib\ (rigctl, LGPL).
; Settings are in %APPDATA%\RigReady and stay when updating or removing.

#ifndef Version
  #define Version "0.0-test"
#endif

[Setup]
AppId={{B7C2A1E4-3D5F-4C8A-9E61-2F7D90C4A0E1}
AppName=RigReady
AppVersion={#Version}
AppVerName=RigReady {#Version}
AppPublisher=PD3PAM
AppPublisherURL=https://github.com/ieddev/rigready
DefaultDirName={autopf}\RigReady
DefaultGroupName=RigReady
DisableProgramGroupPage=yes
PrivilegesRequired=lowest
PrivilegesRequiredOverridesAllowed=dialog
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
OutputDir=..\..\output
OutputBaseFilename=RigReady-setup-{#Version}
SetupIconFile=rigready.ico
UninstallDisplayIcon={app}\RigReady.exe
LicenseFile=..\..\LICENSE
Compression=lzma2
SolidCompression=yes
WizardStyle=modern
CloseApplications=yes

[Languages]
Name: "en"; MessagesFile: "compiler:Default.isl"
Name: "nl"; MessagesFile: "compiler:Languages\Dutch.isl"
Name: "de"; MessagesFile: "compiler:Languages\German.isl"

[CustomMessages]
en.InBrowser=RigReady (in the browser)
nl.InBrowser=RigReady (in de browser)
de.InBrowser=RigReady (im Browser)
en.Example=RigReady (example without a rig)
nl.Example=RigReady (voorbeeld zonder set)
de.Example=RigReady (Beispiel ohne Funkgerät)

[Tasks]
Name: "desktopicon"; Description: "{cm:CreateDesktopIcon}"; GroupDescription: "{cm:AdditionalIcons}"

[Files]
Source: "..\..\dist\RigReady\*"; DestDir: "{app}"; Flags: recursesubdirs createallsubdirs ignoreversion

[Icons]
Name: "{group}\RigReady"; Filename: "{app}\RigReady.exe"
Name: "{group}\{cm:InBrowser}"; Filename: "{app}\RigReady.exe"; Parameters: "--browser"
Name: "{group}\{cm:Example}"; Filename: "{app}\RigReady.exe"; Parameters: "--demo"
Name: "{group}\{cm:UninstallProgram,RigReady}"; Filename: "{uninstallexe}"
Name: "{autodesktop}\RigReady"; Filename: "{app}\RigReady.exe"; Tasks: desktopicon

[Run]
Filename: "{app}\RigReady.exe"; Description: "{cm:LaunchProgram,RigReady}"; Flags: nowait postinstall skipifsilent
