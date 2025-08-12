# setup.py - PyInstaller build script
import os
import sys
from pathlib import Path

def create_build_files():
    """Create all necessary files for building the installer"""
    
    # Create build.bat for easy building
    build_bat = '''@echo off
echo Building PDF OCR Application...
echo.

REM Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python is not installed or not in PATH
    echo Please install Python from https://python.org
    pause
    exit /b 1
)

echo Installing required packages...
pip install pyinstaller PyMuPDF pillow pytesseract

echo.
echo Building executable...
pyinstaller pdf_ocr.spec --clean

echo.
echo Creating installer...
if exist "C:\\Program Files (x86)\\Inno Setup 6\\ISCC.exe" (
    "C:\\Program Files (x86)\\Inno Setup 6\\ISCC.exe" setup.iss
) else if exist "C:\\Program Files\\Inno Setup 6\\ISCC.exe" (
    "C:\\Program Files\\Inno Setup 6\\ISCC.exe" setup.iss
) else (
    echo.
    echo ERROR: Inno Setup not found!
    echo Please install Inno Setup 6 from: https://jrsoftware.org/isinfo.php
    echo Then run this script again.
    pause
    exit /b 1
)

echo.
echo Build complete! Installer created in Output folder.
pause
'''

    # Create PyInstaller spec file
    spec_file = '''# -*- mode: python ; coding: utf-8 -*-
import sys
from pathlib import Path

block_cipher = None

a = Analysis(
    ['pdf_ocr_app.py'],
    pathex=[],
    binaries=[],
    datas=[
        # Include any additional data files here
    ],
    hiddenimports=[
        'PIL._tkinter_finder',
        'pytesseract',
        'fitz',
        'PIL',
        'tkinter',
        'tkinter.ttk',
        'tkinter.filedialog',
        'tkinter.messagebox',
    ],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    win_no_prefer_redirects=False,
    win_private_assemblies=False,
    cipher=block_cipher,
    noarchive=False,
)

pyd = PYZ(a.pure, a.zipped_data, cipher=block_cipher)

exe = EXE(
    pyd,
    a.scripts,
    a.binaries,
    a.zipfiles,
    a.datas,
    [],
    name='PDFOCRConverter',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=False,  # Set to True for debugging
    disable_windowed_traceback=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon='icon.ico' if Path('icon.ico').exists() else None,
    version='version.txt' if Path('version.txt').exists() else None,
)
'''

    # Create Inno Setup script
    inno_setup = '''[Setup]
AppId={{12345678-1234-1234-1234-123456789ABC}
AppName=PDF OCR Converter
AppVersion=1.0.0
AppPublisher=Your Name
AppPublisherURL=https://yourwebsite.com
AppSupportURL=https://yourwebsite.com/support
AppUpdatesURL=https://yourwebsite.com/updates
DefaultDirName={autopf}\\PDF OCR Converter
DefaultGroupName=PDF OCR Converter
AllowNoIcons=yes
LicenseFile=LICENSE.txt
OutputDir=Output
OutputBaseFilename=PDFOCRConverter-Setup-v1.0.0
SetupIconFile=icon.ico
Compression=lzma
SolidCompression=yes
WizardStyle=modern
ArchitecturesAllowed=x86 x64
ArchitecturesInstallIn64BitMode=x64

[Languages]
Name: "english"; MessagesFile: "compiler:Default.isl"

[Tasks]
Name: "desktopicon"; Description: "{cm:CreateDesktopIcon}"; GroupDescription: "{cm:AdditionalIcons}"; Flags: unchecked
Name: "quicklaunchicon"; Description: "{cm:CreateQuickLaunchIcon}"; GroupDescription: "{cm:AdditionalIcons}"; Flags: unchecked; OnlyBelowVersion: 6.1; Check: not IsAdminInstallMode

[Files]
Source: "dist\\PDFOCRConverter.exe"; DestDir: "{app}"; Flags: ignoreversion
Source: "README.md"; DestDir: "{app}"; Flags: ignoreversion
Source: "LICENSE.txt"; DestDir: "{app}"; Flags: ignoreversion
; NOTE: Don't use "Flags: ignoreversion" on any shared system files

[Icons]
Name: "{group}\\PDF OCR Converter"; Filename: "{app}\\PDFOCRConverter.exe"
Name: "{group}\\{cm:UninstallProgram,PDF OCR Converter}"; Filename: "{uninstallexe}"
Name: "{autodesktop}\\PDF OCR Converter"; Filename: "{app}\\PDFOCRConverter.exe"; Tasks: desktopicon

[Run]
Filename: "{app}\\PDFOCRConverter.exe"; Description: "{cm:LaunchProgram,PDF OCR Converter}"; Flags: nowait postinstall skipifsilent

[Code]
function IsX64: Boolean;
begin
  Result := ProcessorArchitecture = paX64;
end;

function IsX86: Boolean;
begin
  Result := ProcessorArchitecture = paX86;
end;

function GetUninstallString(): String;
var
  sUnInstPath: String;
  sUnInstallString: String;
begin
  sUnInstPath := ExpandConstant('Software\\Microsoft\\Windows\\CurrentVersion\\Uninstall\\{12345678-1234-1234-1234-123456789ABC}_is1');
  sUnInstallString := '';
  if not RegQueryStringValue(HKLM, sUnInstPath, 'UninstallString', sUnInstallString) then
    RegQueryStringValue(HKCU, sUnInstPath, 'UninstallString', sUnInstallString);
  Result := sUnInstallString;
end;

function IsUpgrade(): Boolean;
begin
  Result := (GetUninstallString() <> '');
end;

function UnInstallOldVersion(): Integer;
var
  sUnInstallString: String;
  iResultCode: Integer;
begin
  Result := 0;
  sUnInstallString := GetUninstallString();
  if sUnInstallString <> '' then begin
    sUnInstallString := RemoveQuotes(sUnInstallString);
    if Exec(sUnInstallString, '/SILENT /NORESTART /SUPPRESSMSGBOXES','', SW_HIDE, ewWaitUntilTerminated, iResultCode) then
      Result := 3
    else
      Result := 2;
  end else
    Result := 1;
end;

procedure CurStepChanged(CurStep: TSetupStep);
begin
  if (CurStep=ssInstall) then
  begin
    if (IsUpgrade()) then
    begin
      UnInstallOldVersion();
    end;
  end;
end;
'''

    # Create version info file
    version_file = '''# UTF-8
VSVersionInfo(
  ffi=FixedFileInfo(
    filevers=(1, 0, 0, 0),
    prodvers=(1, 0, 0, 0),
    mask=0x3f,
    flags=0x0,
    OS=0x40004,
    fileType=0x1,
    subtype=0x0,
    date=(0, 0)
    ),
  kids=[
    StringFileInfo(
      [
      StringTable(
        u'040904B0',
        [StringStruct(u'CompanyName', u'Your Company'),
        StringStruct(u'FileDescription', u'PDF OCR Converter'),
        StringStruct(u'FileVersion', u'1.0.0.0'),
        StringStruct(u'InternalName', u'PDFOCRConverter'),
        StringStruct(u'LegalCopyright', u'© 2024 Your Company. All rights reserved.'),
        StringStruct(u'OriginalFilename', u'PDFOCRConverter.exe'),
        StringStruct(u'ProductName', u'PDF OCR Converter'),
        StringStruct(u'ProductVersion', u'1.0.0.0')])
      ]), 
    VarFileInfo([VarStruct(u'Translation', [1033, 1200])])
  ]
)
'''

    # Create README
    readme = '''# PDF OCR Converter

Convert regular PDFs into searchable PDFs using OCR (Optical Character Recognition).

## Features

- Easy-to-use graphical interface
- Automatic Tesseract OCR installation
- Progress tracking during conversion
- Cross-platform support (Windows, macOS, Linux)
- High-quality OCR with customizable settings

## System Requirements

- Windows 7 or later (32-bit or 64-bit)
- Internet connection (for initial Tesseract installation)
- Sufficient disk space for temporary files during conversion

## Installation

1. Download and run the installer (PDFOCRConverter-Setup-v1.0.0.exe)
2. Follow the installation wizard
3. The application will automatically handle Tesseract OCR installation

## Usage

1. Launch "PDF OCR Converter"
2. Click "Select PDF" to choose your input file
3. Enter a name for the output file
4. Click "Convert & Save"
5. Wait for the conversion to complete

## Troubleshooting

### Tesseract Issues
- The app will automatically try to install Tesseract OCR
- If automatic installation fails, you'll be guided to manual installation
- Restart the application after manual Tesseract installation

### Performance Tips
- Higher quality PDFs produce better OCR results
- Processing time depends on PDF size and page count
- Close other applications during conversion for better performance

## Technical Details

- Built with Python and Tkinter
- Uses PyMuPDF for PDF handling
- Uses Tesseract OCR for text recognition
- Uses Pillow for image processing

## Support

For support and updates, visit: https://yourwebsite.com/support

## License

This software is licensed under the MIT License. See LICENSE.txt for details.
'''

    # Create LICENSE
    license_text = '''MIT License

Copyright (c) 2024 Your Name

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
'''

    # Create requirements file
    requirements = '''PyMuPDF>=1.23.0
Pillow>=10.0.0
pytesseract>=0.3.10
pyinstaller>=5.13.0
'''

    # Create setup instructions
    setup_instructions = '''# PDF OCR Converter - Build Instructions

## Prerequisites

1. **Python 3.8 or later**
   - Download from: https://python.org
   - Make sure to check "Add Python to PATH" during installation

2. **Inno Setup 6** (for creating the installer)
   - Download from: https://jrsoftware.org/isinfo.php
   - Install to default location

## Building the Application

### Option 1: Automatic Build (Recommended)
1. Open Command Prompt as Administrator
2. Navigate to the project folder
3. Run: `build.bat`
4. The installer will be created in the `Output` folder

### Option 2: Manual Build
1. Install dependencies:
   ```
   pip install -r requirements.txt
   ```

2. Build the executable:
   ```
   pyinstaller pdf_ocr.spec --clean
   ```

3. Create the installer:
   ```
   "C:\\Program Files\\Inno Setup 6\\ISCC.exe" setup.iss
   ```

## File Structure
```
project_folder/
├── pdf_ocr_app.py          # Main application file
├── pdf_ocr.spec            # PyInstaller configuration
├── setup.iss               # Inno Setup script
├── build.bat               # Automated build script
├── version.txt             # Version information
├── requirements.txt        # Python dependencies
├── README.md               # User documentation
├── LICENSE.txt             # License file
├── icon.ico               # Application icon (optional)
└── SETUP_INSTRUCTIONS.md  # This file
```

## Customization

### Application Icon
- Add an `icon.ico` file to the project folder
- The build scripts will automatically include it

### Version Information
- Edit `version.txt` to update version details
- Update version numbers in `setup.iss`

### Company Information
- Replace "Your Company" and "Your Name" in the files
- Update URLs and support information

## Distribution

The final installer will be created as:
`Output/PDFOCRConverter-Setup-v1.0.0.exe`

This installer supports both 32-bit and 64-bit Windows systems and will:
- Install the application to Program Files
- Create desktop and start menu shortcuts
- Handle upgrades automatically
- Provide uninstall functionality

## Troubleshooting

### Build Issues
- Ensure Python is in PATH
- Run Command Prompt as Administrator
- Check that all dependencies are installed

### Inno Setup Issues
- Verify Inno Setup 6 is installed in default location
- Check that setup.iss file paths are correct

### PyInstaller Issues
- Try: `pip install --upgrade pyinstaller`
- Delete `build` and `dist` folders, then rebuild
- Check for antivirus interference
'''

    # Write all files
    files_to_create = {
        'build.bat': build_bat,
        'pdf_ocr.spec': spec_file,
        'setup.iss': inno_setup,
        'version.txt': version_file,
        'README.md': readme,
        'LICENSE.txt': license_text,
        'requirements.txt': requirements,
        'SETUP_INSTRUCTIONS.md': setup_instructions
    }

    print("Creating installer setup files...")
    for filename, content in files_to_create.items():
        with open(filename, 'w', encoding='utf-8') as f:
            f.write(content)
        print(f"✅ Created {filename}")

    print("\n" + "="*50)
    print("📦 INSTALLER SETUP COMPLETE!")
    print("="*50)
    print("\nFiles created:")
    for filename in files_to_create.keys():
        print(f"  ✓ {filename}")
    
    print("\n📋 NEXT STEPS:")
    print("1. Rename your main Python file to: pdf_ocr_app.py")
    print("2. Install Inno Setup 6 from: https://jrsoftware.org/isinfo.php")
    print("3. Run 'build.bat' as Administrator to create the installer")
    print("4. Find your installer in the 'Output' folder")
    print("\n💡 See SETUP_INSTRUCTIONS.md for detailed instructions")

if __name__ == "__main__":
    create_build_files()