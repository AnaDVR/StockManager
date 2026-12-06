[Setup]
AppId=StockManager
AppName=StockManager
AppVersion=1.0.0
AppPublisher=StockManager
DefaultDirName={localappdata}\Programs\StockManager
DefaultGroupName=StockManager
OutputDir=..\build\installer
OutputBaseFilename=StockManager_Setup
Compression=lzma2
SolidCompression=yes
WizardStyle=modern
PrivilegesRequired=lowest
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
UninstallDisplayIcon={app}\stockmanager.exe
DisableProgramGroupPage=yes

[Languages]
Name: "spanish"; MessagesFile: "compiler:Languages\Spanish.isl"

[Tasks]
Name: "desktopicon"; Description: "Crear acceso directo en el escritorio"

[Files]
Source: "..\build\windows\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs

[Icons]
Name: "{group}\StockManager"; Filename: "{app}\stockmanager.exe"; WorkingDir: "{app}"
Name: "{autodesktop}\StockManager"; Filename: "{app}\stockmanager.exe"; WorkingDir: "{app}"; Tasks: desktopicon

[Run]
Filename: "{app}\stockmanager.exe"; Description: "Abrir StockManager"; Flags: nowait postinstall skipifsilent
