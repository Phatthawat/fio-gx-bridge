; Inno Setup script - Factory I/O <-> GX Simulator3 Bridge
#define AppName "FIO GX Bridge"
#define AppVersion "1.2.0"
#define AppExe "FIOGXBridge.exe"

[Setup]
AppId={{6B0E8A3C-4F1D-4C8B-9A57-2E3D1F6C9B41}
AppName={#AppName}
AppVersion={#AppVersion}
AppVerName={#AppName} {#AppVersion}
AppPublisher=Palmmie Automation
AppPublisherURL=https://www.youtube.com/@ensudiochannel5264
DefaultDirName={autopf}\{#AppName}
DefaultGroupName={#AppName}
PrivilegesRequired=lowest
PrivilegesRequiredOverridesAllowed=dialog
OutputDir=..\dist
OutputBaseFilename=FIOGXBridge_Setup_{#AppVersion}
SetupIconFile=app.ico
UninstallDisplayIcon={app}\{#AppExe}
Compression=lzma2/max
SolidCompression=yes
WizardStyle=modern
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible

[Languages]
Name: "english"; MessagesFile: "compiler:Default.isl"

[Tasks]
Name: "desktopicon"; Description: "{cm:CreateDesktopIcon}"; GroupDescription: "{cm:AdditionalIcons}"

[Files]
Source: "..\dist\FIOGXBridge\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs
Source: "..\docs\User_Guide.pdf"; DestDir: "{app}"; DestName: "User_Guide.pdf"; Flags: ignoreversion
Source: "..\Tags_CV_SORTER_Modbus TCP_IP Client_2026-11-29-01-12-10.csv"; DestDir: "{app}\samples"; DestName: "Sample_CV_Sorter_Tags.csv"; Flags: ignoreversion

[Icons]
Name: "{group}\{#AppName}"; Filename: "{app}\{#AppExe}"
Name: "{group}\User Guide"; Filename: "{app}\User_Guide.pdf"
Name: "{group}\Uninstall {#AppName}"; Filename: "{uninstallexe}"
Name: "{autodesktop}\{#AppName}"; Filename: "{app}\{#AppExe}"; Tasks: desktopicon

[Run]
Filename: "{app}\{#AppExe}"; Description: "{cm:LaunchProgram,{#AppName}}"; Flags: nowait postinstall skipifsilent

; Remove leftovers of the old 1-hour trial (<= 1.1.0) on install and uninstall
[InstallDelete]
Type: filesandordirs; Name: "{localappdata}\ENSudio\FIOGXBridge"

[UninstallDelete]
Type: filesandordirs; Name: "{localappdata}\ENSudio\FIOGXBridge"

[Code]
procedure RemoveTrialKey();
begin
  RegDeleteKeyIncludingSubkeys(HKCU, 'Software\ENSudio\FIOGXBridge');
  RegDeleteKeyIfEmpty(HKCU, 'Software\ENSudio');
end;

procedure CurStepChanged(CurStep: TSetupStep);
begin
  if CurStep = ssPostInstall then RemoveTrialKey();
end;

procedure CurUninstallStepChanged(CurUninstallStep: TUninstallStep);
begin
  if CurUninstallStep = usPostUninstall then RemoveTrialKey();
end;
