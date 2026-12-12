#define MyAppName "Hriday ID Card Studio"
#define MyAppVersion "1.0.0"
#define MyAppPublisher "Hriday"
#define MyAppExeName "HridayIDCardStudio.exe"

[Setup]
AppId={{B13D4D2D-EB6B-4F21-9A47-7F52C3B5D9E1}
AppName={#MyAppName}
AppVersion={#MyAppVersion}
AppPublisher={#MyAppPublisher}
DefaultDirName={autopf}\Hriday ID Card Studio
DefaultGroupName={#MyAppName}
OutputDir=Output
OutputBaseFilename=HridayIDCardStudio_Legacy_Setup
Compression=lzma
SolidCompression=yes
WizardStyle=modern
ArchitecturesInstallIn64BitMode=x64

[Files]
Source: "dist\HridayIDCardStudio\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs

[Icons]
Name: "{group}\Hriday ID Card Studio"; Filename: "{app}\{#MyAppExeName}"
Name: "{autodesktop}\Hriday ID Card Studio"; Filename: "{app}\{#MyAppExeName}"; Tasks: desktopicon

[Tasks]
Name: "desktopicon"; Description: "Create a desktop shortcut"; GroupDescription: "Additional icons:"
