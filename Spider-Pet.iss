; =========================================================
; SCRIPT DE INSTALACIÓN INNO SETUP - SPIDER-PET & EVIE
; Creado por LegIT © 2026
; =========================================================

[Setup]
AppId={{8A81180A-5A08-4B52-9A3E-816223B22C99}
AppName=Spider-Pet Desktop Companion
AppVersion=2026.27.03 (Beta)
AppPublisher=LegIT
AppPublisherURL=https://www.youtube.com
DefaultDirName={autopf}\SpiderPet
DefaultGroupName=Spider-Pet
UninstallDisplayIcon={app}\main.exe
Compression=lzma2/ultra64
SolidCompression=yes
WizardStyle=modern
SetupIconFile=app_icon.ico
LicenseFile=licencia.txt
OutputDir=.
OutputBaseFilename=SpiderPet_Setup_v2026

[Languages]
Name: "spanish"; MessagesFile: "compiler:Languages\Spanish.isl"

[Tasks]
Name: "desktopicon"; Description: "{cm:CreateDesktopIcon}"; GroupDescription: "{cm:AdditionalIcons}"
Name: "autostart"; Description: "Iniciar Spider-Pet automáticamente al encender Windows"; GroupDescription: "Opciones adicionales:"

[Files]
; Copia el ejecutable compilado desde la carpeta dist
Source: "dist\main.exe"; DestDir: "{app}"; Flags: ignoreversion
; Copia el icono para el acceso directo y la app
Source: "app_icon.ico"; DestDir: "{app}"; Flags: ignoreversion

[Icons]
Name: "{group}\Spider-Pet"; Filename: "{app}\main.exe"; IconFilename: "{app}\app_icon.ico"
Name: "{autodesktop}\Spider-Pet"; Filename: "{app}\main.exe"; IconFilename: "{app}\app_icon.ico"; Tasks: desktopicon

[Registry]
; Agrega la llave de autostart en el registro de Windows solo si el usuario marca la casilla
Root: HKCU; Subkey: "Software\Microsoft\Windows\CurrentVersion\Run"; ValueType: string; ValueName: "SpiderPetEvie"; ValueData: """{app}\main.exe"""; Tasks: autostart

[Run]
Filename: "{app}\main.exe"; Description: "Ejecutar Spider-Pet ahora"; Flags: nowait postinstall skipifsilent