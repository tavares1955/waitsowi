[Setup]
AppId=Waitsowi.ScientificDSP
AppName=Waitsowi
AppVersion={#AppVersion}
AppPublisher=Waitsowi project
DefaultDirName={localappdata}\Programs\Waitsowi
DefaultGroupName=Waitsowi
PrivilegesRequired=lowest
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
OutputBaseFilename=Waitsowi-{#AppVersion}-windows-x86_64-setup
Compression=lzma2
SolidCompression=yes
WizardStyle=modern
UninstallDisplayIcon={app}\Waitsowi.exe
VersionInfoProductName=Waitsowi
VersionInfoProductVersion={#AppVersion}
VersionInfoVersion={#AppVersion}
[Languages]
Name: "english"; MessagesFile: "compiler:Default.isl"
Name: "brazilianportuguese"; MessagesFile: "compiler:Languages\BrazilianPortuguese.isl"
[Files]
Source: "{#BuildDir}\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs
[Icons]
Name: "{group}\Waitsowi"; Filename: "{app}\Waitsowi.exe"
