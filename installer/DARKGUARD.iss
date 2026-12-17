#ifndef AppVersion
  #define AppVersion "0.1.1"
#endif

#define AppName "DARKGUARD"
#define AppPublisher "DMacYT"
#define AppExeName "DARKGUARD.exe"

[Setup]
AppId={{A1C7D6E4-2D5B-4F98-9B33-DA4C9E2F1A70}
AppName={#AppName}
AppVersion={#AppVersion}
AppPublisher={#AppPublisher}
AppPublisherURL=https://github.com/DMacYT/DARKGUARD
AppSupportURL=https://github.com/DMacYT/DARKGUARD/issues
DefaultDirName={autopf}\DARKGUARD
DefaultGroupName={#AppName}
DisableProgramGroupPage=yes
OutputDir=..\dist\installer
OutputBaseFilename=DARKGUARD-Setup-{#AppVersion}
SetupIconFile=..\assets\darkguard.ico
WizardImageFile=..\assets\installer-sidebar.bmp
WizardSmallImageFile=..\assets\installer-small.bmp
WizardStyle=modern
WizardSizePercent=110
UninstallDisplayIcon={app}\{#AppExeName}
Compression=lzma2/ultra64
SolidCompression=yes
ArchitecturesInstallIn64BitMode=x64
PrivilegesRequired=admin
CloseApplications=force
RestartApplications=no
VersionInfoVersion=0.1.1.0
VersionInfoProductVersion={#AppVersion}
VersionInfoCompany={#AppPublisher}
VersionInfoDescription=DARKGUARD Windows Security
VersionInfoProductName=DARKGUARD
SetupLogging=yes

[Languages]
Name: "russian"; MessagesFile: "compiler:Languages\\Russian.isl"

[Tasks]
Name: "desktopicon"; Description: "Создать ярлык на рабочем столе"; GroupDescription: "Дополнительные ярлыки:"; Flags: unchecked
Name: "startmenuicon"; Description: "Создать ярлык в меню Пуск"; GroupDescription: "Дополнительные ярлыки:"; Flags: checkedonce
Name: "launch"; Description: "Запустить DARKGUARD после установки"; GroupDescription: "Дополнительные параметры:"; Flags: unchecked

[Files]
Source: "..\dist\DARKGUARD\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs

[Icons]
Name: "{group}\DARKGUARD"; Filename: "{app}\{#AppExeName}"; Tasks: startmenuicon
Name: "{autodesktop}\DARKGUARD"; Filename: "{app}\{#AppExeName}"; Tasks: desktopicon

[Run]
Filename: "{app}\{#AppExeName}"; Description: "Запустить DARKGUARD"; Flags: postinstall nowait skipifsilent; Tasks: launch

[UninstallDelete]
Type: filesandordirs; Name: "{app}\_internal"
