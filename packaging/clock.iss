; Build with ISCC 7.1.1; SourceDir and ReleaseDir are absolute paths.
#ifndef AppVersion
  #error AppVersion must be supplied by deploy.ps1
#endif
#ifndef SourceDir
  #error SourceDir must be supplied by deploy.ps1
#endif
#ifndef ReleaseDir
  #error ReleaseDir must be supplied by deploy.ps1
#endif

[Setup]
AppId={{CBAC73BA-51B5-48F4-BED6-C9AE21E32A25}
AppName=Clock
AppVersion={#AppVersion}
AppVerName=Clock {#AppVersion}
VersionInfoVersion={#AppVersion}.0
DefaultDirName={localappdata}\Programs\Clock
DefaultGroupName=Clock
PrivilegesRequired=lowest
ArchitecturesAllowed=x64os
ArchitecturesInstallIn64BitMode=x64os
MinVersion=10.0.22000
OutputDir={#ReleaseDir}
OutputBaseFilename=clock-{#AppVersion}-windows-x64-setup
SetupIconFile=..\build\clock.ico
UninstallDisplayIcon={app}\clock.exe
Compression=lzma2
SolidCompression=yes
WizardStyle=modern
DisableProgramGroupPage=yes
CloseApplications=yes
RestartApplications=no
SetupLogging=yes

[Languages]
Name: "english"; MessagesFile: "compiler:Default.isl"

[Tasks]
Name: "desktopicon"; Description: "Create a desktop shortcut"; Flags: unchecked

[Files]
Source: "{#SourceDir}\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs

[Icons]
Name: "{userprograms}\Clock"; Filename: "{app}\clock.exe"; WorkingDir: "{app}"
Name: "{userdesktop}\Clock"; Filename: "{app}\clock.exe"; WorkingDir: "{app}"; Tasks: desktopicon

[Code]
function InitializeSetup: Boolean;
var
  InstalledVersion: String;
  InstalledPacked, NewPacked: Int64;
begin
  Result := True;
  if RegQueryStringValue(HKCU,
      'Software\Microsoft\Windows\CurrentVersion\Uninstall\{CBAC73BA-51B5-48F4-BED6-C9AE21E32A25}_is1',
      'DisplayVersion', InstalledVersion) then
    if StrToVersion(InstalledVersion, InstalledPacked) and StrToVersion('{#AppVersion}', NewPacked) then
      if ComparePackedVersion(InstalledPacked, NewPacked) > 0 then
      begin
        MsgBox('A newer version of Clock is already installed. Uninstall it before installing this version.', mbError, MB_OK);
        Result := False;
      end;
end;
