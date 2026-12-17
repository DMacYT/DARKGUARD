#ifndef AppVersion
  #define AppVersion "0.1.0"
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
VersionInfoVersion={#AppVersion}
VersionInfoCompany={#AppPublisher}
VersionInfoDescription=DARKGUARD Windows Security
VersionInfoProductName=DARKGUARD
SetupLogging=yes

[Languages]
Name: "russian"; MessagesFile: "compiler:Languages\\Russian.isl"

[Tasks]
Name: "desktopicon"; Description: "Create a desktop shortcut"; GroupDescription: "Additional shortcuts:"; Flags: unchecked
Name: "startmenuicon"; Description: "Create a Start menu shortcut"; GroupDescription: "Additional shortcuts:"; Flags: checkedonce
Name: "launch"; Description: "Launch DARKGUARD after setup"; GroupDescription: "Other options:"; Flags: unchecked

[Files]
Source: "..\dist\DARKGUARD\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs

[Icons]
Name: "{group}\DARKGUARD"; Filename: "{app}\{#AppExeName}"; Tasks: startmenuicon
Name: "{autodesktop}\DARKGUARD"; Filename: "{app}\{#AppExeName}"; Tasks: desktopicon

[Run]
Filename: "{app}\{#AppExeName}"; Description: "Launch DARKGUARD"; Flags: postinstall nowait skipifsilent; Tasks: launch

[UninstallDelete]
Type: filesandordirs; Name: "{app}\_internal"
