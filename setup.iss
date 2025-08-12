[Setup]
; Basic Information
AppId={{A1B2C3D4-E5F6-7G8H-9I0J-K1L2M3N4O5P6}
AppName=PDF OCR Converter
AppVersion=1.0.0
AppVerName=PDF OCR Converter v1.0.0
AppPublisher=MasterG NS
AppPublisherURL=https://yourwebsite.com
AppSupportURL=https://yourwebsite.com/support
AppUpdatesURL=https://yourwebsite.com/updates
AppCopyright=Copyright © 2024 MasterG NS

; Installation Settings
DefaultDirName={autopf}\PDF OCR Converter
DefaultGroupName=PDF OCR Converter
AllowNoIcons=yes
UninstallDisplayIcon={app}\PDFOCRConverter.exe
UninstallDisplayName=PDF OCR Converter

; Output Settings
OutputDir=Output
OutputBaseFilename=PDFOCRConverter-Setup-v1.0.0
SetupIconFile=app_icon.ico

; Compression
Compression=lzma/ultra64
SolidCompression=yes
InternalCompressLevel=ultra64
LZMAUseSeparateProcess=yes

; Architecture Support (IMPORTANT: This supports both 32 and 64-bit)
ArchitecturesAllowed=x86 x64 arm64
ArchitecturesInstallIn64BitMode=x64 arm64
MinVersion=6.1sp1

; Visual Settings
WizardStyle=modern
WizardSizePercent=100
WizardResizable=no
DisableWelcomePage=no

; License and Info
LicenseFile=LICENSE.txt
InfoBeforeFile=README.md

[Languages]
Name: "english"; MessagesFile: "compiler:Default.isl"

[Tasks]
Name: "desktopicon"; Description: "{cm:CreateDesktopIcon}"; GroupDescription: "{cm:AdditionalIcons}"; Flags: unchecked
Name: "quicklaunchicon"; Description: "{cm:CreateQuickLaunchIcon}"; GroupDescription: "{cm:AdditionalIcons}"; Flags: unchecked; OnlyBelowVersion: 6.1
Name: "associatepdf"; Description: "Associate with PDF files"; GroupDescription: "File associations"; Flags: unchecked

[Files]
; Main executable
Source: "dist\PDFOCRConverter.exe"; DestDir: "{app}"; Flags: ignoreversion replacesameversion

; Documentation
Source: "README.md"; DestDir: "{app}"; Flags: ignoreversion
Source: "LICENSE.txt"; DestDir: "{app}"; Flags: ignoreversion

; Icon file (if exists)
Source: "app_icon.ico"; DestDir: "{app}"; Flags: ignoreversion; Check: FileExists(ExpandConstant('{srcexe}\..\app_icon.ico'))

[Icons]
; Start Menu
Name: "{group}\PDF OCR Converter"; Filename: "{app}\PDFOCRConverter.exe"; WorkingDir: "{app}"
Name: "{group}\README"; Filename: "{app}\README.md"
Name: "{group}\{cm:UninstallProgram,PDF OCR Converter}"; Filename: "{uninstallexe}"

; Desktop (optional)
Name: "{autodesktop}\PDF OCR Converter"; Filename: "{app}\PDFOCRConverter.exe"; Tasks: desktopicon; WorkingDir: "{app}"

; Quick Launch (optional, for older Windows versions)
Name: "{userappdata}\Microsoft\Internet Explorer\Quick Launch\PDF OCR Converter"; Filename: "{app}\PDFOCRConverter.exe"; Tasks: quicklaunchicon; WorkingDir: "{app}"

[Registry]
; File association (optional) - Fixed ValueData formatting
Root: HKCR; Subkey: ".pdf\OpenWithProgids"; ValueType: string; ValueName: "PDFOCRConverter.Document"; ValueData: ""; Flags: uninsdeletevalue; Tasks: associatepdf
Root: HKCR; Subkey: "PDFOCRConverter.Document"; ValueType: string; ValueName: ""; ValueData: "PDF Document"; Flags: uninsdeletekey; Tasks: associatepdf
Root: HKCR; Subkey: "PDFOCRConverter.Document\DefaultIcon"; ValueType: string; ValueName: ""; ValueData: "{app}\PDFOCRConverter.exe,0"; Tasks: associatepdf
Root: HKCR; Subkey: "PDFOCRConverter.Document\shell\open\command"; ValueType: string; ValueName: ""; ValueData: """{app}\PDFOCRConverter.exe"" ""%1"""; Tasks: associatepdf

[Run]
Filename: "{app}\PDFOCRConverter.exe"; Description: "{cm:LaunchProgram,PDF OCR Converter}"; Flags: nowait postinstall skipifsilent

[UninstallDelete]
Type: filesandordirs; Name: "{app}\__pycache__"
Type: filesandordirs; Name: "{localappdata}\PDF OCR Converter"

[Code]
function IsX64: Boolean;
begin
  Result := ProcessorArchitecture = paX64;
end;

function IsX86: Boolean;
begin
  Result := ProcessorArchitecture = paX86;
end;

function IsARM64: Boolean;
begin
  Result := ProcessorArchitecture = paARM64;
end;

function GetArchitectureString: String;
begin
  if IsARM64 then
    Result := 'ARM64'
  else if IsX64 then
    Result := 'x64'
  else
    Result := 'x86';
end;

function InitializeSetup(): Boolean;
var
  ResultCode: Integer;
  UninstallString: String;
begin
  Result := True;
  
  // Check for existing installation
  if RegQueryStringValue(HKLM, 'Software\Microsoft\Windows\CurrentVersion\Uninstall\{A1B2C3D4-E5F6-7G8H-9I0J-K1L2M3N4O5P6}_is1', 'UninstallString', UninstallString) then
  begin
    if MsgBox('An existing installation was found. Do you want to uninstall it first?', mbConfirmation, MB_YESNO) = IDYES then
    begin
      Exec(RemoveQuotes(UninstallString), '/SILENT', '', SW_SHOWNORMAL, ewWaitUntilTerminated, ResultCode);
    end;
  end;
end;

procedure CurStepChanged(CurStep: TSetupStep);
begin
  if CurStep = ssPostInstall then
  begin
    // Log successful installation
    Log('Installation completed on ' + GetArchitectureString + ' architecture');
  end;
end;