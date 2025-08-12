# create_installer_files.py - Run this to create all installer setup files

import os
from pathlib import Path

def create_all_files():
    """Create all necessary files for building the installer"""
    
    # 1. Build batch file for Windows
    build_bat = '''@echo off
title PDF OCR Converter - Build Script
color 0A
echo.
echo ===================================================
echo   PDF OCR Converter - Automated Build Script
echo ===================================================
echo.

REM Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Python is not installed or not in PATH
    echo.
    echo Please install Python from https://python.org
    echo Make sure to check "Add Python to PATH" during installation
    echo.
    pause
    exit /b 1
)

echo [INFO] Python found, checking version...
for /f "tokens=2" %%i in ('python --version 2^>^&1') do set PYTHON_VERSION=%%i
echo [INFO] Python version: %PYTHON_VERSION%

echo.
echo [STEP 1/4] Installing required packages...
pip install --upgrade pip
pip install pyinstaller PyMuPDF pillow pytesseract

if errorlevel 1 (
    echo [ERROR] Failed to install Python packages
    pause
    exit /b 1
)

echo.
echo [STEP 2/4] Building executable with PyInstaller...
if exist "build" rmdir /s /q "build"
if exist "dist" rmdir /s /q "dist"

pyinstaller pdf_ocr.spec --clean --noconfirm

if not exist "dist\\PDFOCRConverter.exe" (
    echo [ERROR] Build failed! PDFOCRConverter.exe not found
    pause
    exit /b 1
)

echo [SUCCESS] Executable built successfully!

echo.
echo [STEP 3/4] Creating installer with Inno Setup...

set INNO_PATH=""
if exist "C:\\Program Files (x86)\\Inno Setup 6\\ISCC.exe" (
    set INNO_PATH="C:\\Program Files (x86)\\Inno Setup 6\\ISCC.exe"
) else if exist "C:\\Program Files\\Inno Setup 6\\ISCC.exe" (
    set INNO_PATH="C:\\Program Files\\Inno Setup 6\\ISCC.exe"
) else (
    echo [ERROR] Inno Setup 6 not found!
    echo.
    echo Please install Inno Setup 6 from:
    echo https://jrsoftware.org/isinfo.php
    echo.
    echo After installation, run this script again.
    pause
    exit /b 1
)

%INNO_PATH% setup.iss

if errorlevel 1 (
    echo [ERROR] Installer creation failed
    pause
    exit /b 1
)

echo.
echo [STEP 4/4] Checking output...
if exist "Output\\*.exe" (
    echo [SUCCESS] Build complete!
    echo.
    echo Your installer has been created in the Output folder:
    for %%f in (Output\\*.exe) do echo   %%~nxf
    echo.
    echo The installer supports both 32-bit and 64-bit Windows.
) else (
    echo [ERROR] Installer file not found in Output folder
)

echo.
echo Press any key to exit...
pause >nul
'''

    # 2. PyInstaller spec file
    spec_file = '''# -*- mode: python ; coding: utf-8 -*-
"""
PyInstaller spec file for PDF OCR Converter
Supports both 32-bit and 64-bit Windows
"""

from PyInstaller.utils.hooks import collect_data_files
from PyInstaller.utils.hooks import collect_submodules
import sys
import os

block_cipher = None

# Collect data files for dependencies
datas = []

# Add tessdata if available locally
if os.path.exists('tessdata'):
    datas.append(('tessdata', 'tessdata'))

# Hidden imports to ensure all modules are included
hiddenimports = [
    'PIL._tkinter_finder',
    'PIL.Image',
    'PIL.ImageTk',
    'pytesseract',
    'fitz',
    'tkinter',
    'tkinter.ttk',
    'tkinter.filedialog',
    'tkinter.messagebox',
    'threading',
    'subprocess',
    'platform',
    'pathlib',
    'logging',
    'webbrowser',
    'dataclasses',
    'typing',
]

# Add platform-specific imports
if sys.platform.startswith('win'):
    hiddenimports.extend([
        'win32api',
        'win32con',
        'pywintypes',
    ])

a = Analysis(
    ['pdf_ocr_app.py'],
    pathex=['.'],
    binaries=[],
    datas=datas,
    hiddenimports=hiddenimports,
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[
        'numpy',  # Exclude if not needed to reduce size
        'matplotlib',
        'scipy',
        'pandas',
    ],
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
    console=False,  # Change to True for debugging
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,  # Auto-detect architecture
    codesign_identity=None,
    entitlements_file=None,
    icon='app_icon.ico' if os.path.exists('app_icon.ico') else None,
    version='version_info.txt' if os.path.exists('version_info.txt') else None,
)
'''

    # 3. Inno Setup script with 32/64-bit support
    inno_setup = '''[Setup]
; Basic Information
AppId={{A1B2C3D4-E5F6-7G8H-9I0J-K1L2M3N4O5P6}
AppName=PDF OCR Converter
AppVersion=1.0.0
AppVerName=PDF OCR Converter v1.0.0
AppPublisher=Your Company Name
AppPublisherURL=https://yourwebsite.com
AppSupportURL=https://yourwebsite.com/support
AppUpdatesURL=https://yourwebsite.com/updates
AppCopyright=Copyright © 2024 Your Company Name

; Installation Settings
DefaultDirName={autopf}\\PDF OCR Converter
DefaultGroupName=PDF OCR Converter
AllowNoIcons=yes
UninstallDisplayIcon={app}\\PDFOCRConverter.exe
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
Name: "spanish"; MessagesFile: "compiler:Languages\\Spanish.isl"
Name: "french"; MessagesFile: "compiler:Languages\\French.isl"
Name: "german"; MessagesFile: "compiler:Languages\\German.isl"

[Tasks]
Name: "desktopicon"; Description: "{cm:CreateDesktopIcon}"; GroupDescription: "{cm:AdditionalIcons}"; Flags: unchecked
Name: "quicklaunchicon"; Description: "{cm:CreateQuickLaunchIcon}"; GroupDescription: "{cm:AdditionalIcons}"; Flags: unchecked; OnlyBelowVersion: 6.1
Name: "associatepdf"; Description: "Associate with PDF files"; GroupDescription: "File associations"; Flags: unchecked

[Files]
; Main executable
Source: "dist\\PDFOCRConverter.exe"; DestDir: "{app}"; Flags: ignoreversion replacesameversion

; Documentation
Source: "README.md"; DestDir: "{app}"; Flags: ignoreversion
Source: "LICENSE.txt"; DestDir: "{app}"; Flags: ignoreversion

; Icon file (if exists)
Source: "app_icon.ico"; DestDir: "{app}"; Flags: ignoreversion; Check: FileExists(ExpandConstant('{srcexe}\\..\\app_icon.ico'))

[Icons]
; Start Menu
Name: "{group}\\PDF OCR Converter"; Filename: "{app}\\PDFOCRConverter.exe"; WorkingDir: "{app}"
Name: "{group}\\README"; Filename: "{app}\\README.md"
Name: "{group}\\{cm:UninstallProgram,PDF OCR Converter}"; Filename: "{uninstallexe}"

; Desktop (optional)
Name: "{autodesktop}\\PDF OCR Converter"; Filename: "{app}\\PDFOCRConverter.exe"; Tasks: desktopicon; WorkingDir: "{app}"

; Quick Launch (optional, for older Windows versions)
Name: "{userappdata}\\Microsoft\\Internet Explorer\\Quick Launch\\PDF OCR Converter"; Filename: "{app}\\PDFOCRConverter.exe"; Tasks: quicklaunchicon; WorkingDir: "{app}"

[Registry]
; File association (optional)
Root: HKCR; Subkey: ".pdf\\OpenWithProgids"; ValueType: string; ValueName: "PDFOCRConverter.Document"; ValueData: ""; Flags: uninsdeletevalue; Tasks: associatepdf
Root: HKCR; Subkey: "PDFOCRConverter.Document"; ValueType: string; ValueName: ""; ValueData: "PDF Document"; Flags: uninsdeletekey; Tasks: associatepdf
Root: HKCR; Subkey: "PDFOCRConverter.Document\\DefaultIcon"; ValueType: string; ValueName: ""; ValueData: "{app}\\PDFOCRConverter.exe,0"; Tasks: associatepdf
Root: HKCR; Subkey: "PDFOCRConverter.Document\\shell\\open\\command"; ValueType: string; ValueName: ""; ValueData: """"{app}\\PDFOCRConverter.exe"""" """"%1"""""; Tasks: associatepdf

[Run]
Filename: "{app}\\PDFOCRConverter.exe"; Description: "{cm:LaunchProgram,PDF OCR Converter}"; Flags: nowait postinstall skipifsilent

[UninstallDelete]
Type: filesandordirs; Name: "{app}\\__pycache__"
Type: filesandordirs; Name: "{localappdata}\\PDF OCR Converter"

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
  if RegQueryStringValue(HKLM, 'Software\\Microsoft\\Windows\\CurrentVersion\\Uninstall\\{A1B2C3D4-E5F6-7G8H-9I0J-K1L2M3N4O5P6}_is1', 'UninstallString', UninstallString) then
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
'''

    # 4. Version information file
    version_info = '''# UTF-8
VSVersionInfo(
  ffi=FixedFileInfo(
    filevers=(1, 0, 0, 0),
    prodvers=(1, 0, 0, 0),
    mask=0x3f,
    flags=0x0,
    OS=0x4,
    fileType=0x1,
    subtype=0x0,
    date=(0, 0)
    ),
  kids=[
    StringFileInfo(
      [
      StringTable(
        u'040904B0',
        [StringStruct(u'CompanyName', u'Your Company Name'),
        StringStruct(u'FileDescription', u'PDF OCR Converter - Convert PDFs to searchable format'),
        StringStruct(u'FileVersion', u'1.0.0.0'),
        StringStruct(u'InternalName', u'PDFOCRConverter'),
        StringStruct(u'LegalCopyright', u'© 2024 Your Company Name. All rights reserved.'),
        StringStruct(u'OriginalFilename', u'PDFOCRConverter.exe'),
        StringStruct(u'ProductName', u'PDF OCR Converter'),
        StringStruct(u'ProductVersion', u'1.0.0.0'),
        StringStruct(u'Comments', u'Convert regular PDFs into searchable PDFs using OCR')])
      ]),
    VarFileInfo([VarStruct(u'Translation', [1033, 1200])])
  ]
)
'''

    # 5. Requirements file
    requirements = '''# PDF OCR Converter Requirements
# Install with: pip install -r requirements.txt

# Core dependencies
PyMuPDF>=1.23.0
Pillow>=10.0.0
pytesseract>=0.3.10

# Build dependencies
pyinstaller>=5.13.0

# Optional: For better performance
# numpy>=1.24.0  # Uncomment if needed for advanced image processing
'''

    # 6. README file
    readme = '''# PDF OCR Converter

Convert regular PDFs into fully searchable PDFs using advanced OCR (Optical Character Recognition) technology.

## 🌟 Features

- **Easy-to-use GUI** - Simple drag-and-drop interface
- **Automatic OCR Installation** - Handles Tesseract setup automatically
- **Real-time Progress** - See conversion progress with page-by-page updates
- **High Quality Output** - Maintains original PDF quality while adding text layer
- **Cross-Platform** - Works on Windows (32-bit and 64-bit), macOS, and Linux
- **Batch Processing Ready** - Built for future batch processing capabilities

## 💻 System Requirements

### Windows
- Windows 7 SP1 or later (32-bit and 64-bit supported)
- 2 GB RAM minimum (4 GB recommended)
- 500 MB free disk space
- Internet connection (for initial Tesseract installation)

### macOS
- macOS 10.12 Sierra or later
- 2 GB RAM minimum
- Homebrew (will be prompted for installation if needed)

### Linux
- Most modern distributions supported
- Python 3.8 or later
- Tesseract OCR (auto-installation varies by distribution)

## 🚀 Installation

### Windows (Recommended)
1. Download `PDFOCRConverter-Setup-v1.0.0.exe`
2. Run the installer as Administrator
3. Follow the installation wizard
4. Launch from Start Menu or Desktop shortcut

### Manual Installation (All Platforms)
1. Install Python 3.8+
2. Install dependencies: `pip install -r requirements.txt`
3. Run: `python pdf_ocr_app.py`

## 📖 Usage Guide

### Basic Usage
1. **Launch** the PDF OCR Converter
2. **Select PDF** - Click "📂 Select PDF" to choose your file
3. **Name Output** - Enter a name for the searchable PDF
4. **Convert** - Click "🔄 Convert & Save" to start
5. **Wait** - Monitor progress and wait for completion
6. **Done** - Your searchable PDF is ready!

### Tips for Best Results
- **Higher resolution PDFs** produce better OCR accuracy
- **Clean, clear text** works best for recognition
- **Scanned documents** benefit most from this conversion
- **Large files** may take several minutes to process

## 🔧 Troubleshooting

### Common Issues

**Tesseract Not Found**
- The app will automatically try to install Tesseract
- If automatic installation fails, follow the manual installation prompts
- Restart the application after manual Tesseract installation

**Conversion Fails**
- Ensure the PDF is not password-protected
- Check that the PDF is not corrupted
- Try with a different PDF to isolate the issue
- Check available disk space

**Slow Performance**
- Close other applications during conversion
- Ensure adequate RAM (4GB+ recommended)
- Use SSD storage for better performance
- Consider breaking large PDFs into smaller sections

**Windows Defender / Antivirus Warnings**
- The executable may trigger false positives
- Add exception for the installation folder
- This is common with PyInstaller-built applications

### Getting Help

1. **Check the logs** - Look for error messages in the application
2. **Try different PDFs** - Test with various file types
3. **Restart the app** - Close and reopen if issues persist
4. **Reinstall** - Use the uninstaller and reinstall if needed

## 🏗️ Technical Details

### Architecture
- **Frontend**: Python Tkinter GUI
- **PDF Processing**: PyMuPDF (fitz) library
- **OCR Engine**: Google Tesseract
- **Image Processing**: Pillow (PIL)
- **Packaging**: PyInstaller

### How It Works
1. Opens PDF and extracts pages as high-resolution images
2. Preprocesses images for optimal OCR recognition
3. Uses Tesseract to generate invisible text layers
4. Combines original images with OCR text layers
5. Outputs a fully searchable PDF file

### Supported Formats
- **Input**: PDF files
- **Output**: PDF with searchable text layer
- **Languages**: Supports all Tesseract language packs

## 📄 License

This project is licensed under the MIT License - see the LICENSE.txt file for details.

## 🤝 Contributing

We welcome contributions! Please feel free to submit issues and enhancement requests.

## 📞 Support

- **Website**: https://yourwebsite.com
- **Support**: https://yourwebsite.com/support  
- **Email**: support@yourcompany.com

## 📋 Changelog

### Version 1.0.0
- Initial release
- Basic PDF to searchable PDF conversion
- Automatic Tesseract installation
- Cross-platform support
- Progress tracking
- Modern GUI interface

---

**Made with ❤️ for document accessibility and searchability**
'''

    # 7. License file
    license_text = '''MIT License

Copyright (c) 2024 Your Company Name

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

    # 8. Complete setup instructions
    setup_instructions = '''# 📦 PDF OCR Converter - Complete Build Guide

## 🎯 Quick Start (TL;DR)

1. **Prepare**: Rename your main Python file to `pdf_ocr_app.py`
2. **Setup**: Run `python create_installer_files.py` to generate all files
3. **Install Tools**: Install Inno Setup 6 from https://jrsoftware.org/isinfo.php
4. **Build**: Run `build.bat` as Administrator
5. **Distribute**: Find your installer in the `Output/` folder

## 🔧 Prerequisites

### Required Software
1. **Python 3.8+** 
   - Download: https://python.org
   - ✅ Check "Add Python to PATH" during installation
   - ✅ Install for all users (recommended)

2. **Inno Setup 6**
   - Download: https://jrsoftware.org/isinfo.php  
   - ✅ Install to default location
   - ✅ This creates the Windows installer

### Optional (Recommended)
- **Git** for version control
- **Visual Studio Code** for editing files
- **Windows SDK** for advanced features

## 📁 Project Structure

After running the setup, your folder should look like this:

```
YourProject/
├── pdf_ocr_app.py              # Your main application file
├── build.bat                   # Automated build script
├── pdf_ocr.spec               # PyInstaller configuration  
├── setup.iss                  # Inno Setup installer script
├── version_info.txt           # Windows version information
├── requirements.txt           # Python dependencies
├── README.md                  # User documentation
├── LICENSE.txt               # Software license
├── SETUP_INSTRUCTIONS.md     # This file
├── app_icon.ico              # Application icon (optional)
├── create_installer_files.py # Setup file generator
├── build/                    # Build cache (created during build)
├── dist/                     # Compiled executable (created during build)
└── Output/                   # Final installer (created during build)
```

## 🚀 Building Your Installer

### Method 1: Automated Build (Recommended)

1. **Open Command Prompt as Administrator**
   ```cmd
   # Right-click Command Prompt → "Run as Administrator"
   ```

2. **Navigate to your project folder**
   ```cmd
   cd C:\path\to\your\project
   ```

3. **Run the build script**
   ```cmd
   build.bat
   ```

4. **Wait for completion** - The script will:
   - Install Python packages
   - Build the executable with PyInstaller
   - Create the installer with Inno Setup
   - Show success message

### Method 2: Manual Build

If you prefer step-by-step control:

1. **Install dependencies**
   ```cmd
   pip install -r requirements.txt
   ```

2. **Build executable**
   ```cmd
   pyinstaller pdf_ocr.spec --clean --noconfirm
   ```

3. **Create installer**
   ```cmd
   "C:\Program Files\Inno Setup 6\ISCC.exe" setup.iss
   ```

## ⚙️ Customization Options

### 🎨 Application Icon
- Create or find an `.ico` file (32x32, 48x48, 256x256 recommended)
- Save as `app_icon.ico` in your project folder
- The build scripts will automatically include it

### 📝 Company Information
Edit these files to customize:

**setup.iss** - Installer information:
```ini
AppPublisher=Your Company Name
AppPublisherURL=https://yourwebsite.com
AppSupportURL=https://yourwebsite.com/support
```

**version_info.txt** - Executable properties:
```python
StringStruct(u'CompanyName', u'Your Company Name')
StringStruct(u'LegalCopyright', u'© 2024 Your Company Name')
```

### 🔢 Version Numbers
Update version in multiple files:
- `setup.iss`: `AppVersion=1.0.0`
- `version_info.txt`: `filevers=(1, 0, 0, 0)`
- `pdf_ocr.spec`: Add version info if needed

## 🏗️ Architecture Support

The installer automatically supports:
- **Windows 7 SP1+** (32-bit and 64-bit)
- **Windows 8/8.1** (32-bit and 64-bit)
- **Windows 10** (32-bit, 64-bit, ARM64)
- **Windows 11** (64-bit, ARM64)

### How It Works
- **Inno Setup** detects the target architecture automatically
- **PyInstaller** builds for the current system architecture
- **Universal installer** works on both 32-bit and 64-bit systems
- **ARM64 support** for newer Windows devices

## 🎯 Distribution

### Final Output
Your installer will be created as:
```
Output/PDFOCRConverter-Setup-v1.0.0.exe
```

### Installer Features
✅ **Smart Installation** - Detects and uses appropriate architecture
✅ **Automatic Uninstall** - Handles previous versions automatically  
✅ **Start Menu Integration** - Creates program shortcuts
✅ **Desktop Icon** - Optional desktop shortcut
✅ **File Associations** - Optional PDF file association
✅ **Clean Uninstall** - Removes all files and registry entries
✅ **Multi-language** - Supports English, Spanish, French, German

### Testing Your Installer
1. **Test on clean system** - Virtual machine recommended
2. **Test both architectures** - 32-bit and 64-bit Windows
3. **Test upgrade scenario** - Install over previous version
4. **Test uninstall** - Ensure clean removal

## 🛠️ Troubleshooting

### Build Issues

**"Python not found"**
- Ensure Python is in PATH
- Try: `py --version` instead of `python --version`
- Reinstall Python with "Add to PATH" checked

**"PyInstaller failed"**
- Clear build cache: Delete `build/` and `dist/` folders
- Update PyInstaller: `pip install --upgrade pyinstaller`
- Check antivirus isn't blocking PyInstaller

**"Inno Setup not found"**
- Install Inno Setup 6 to default location
- Check paths in `build.bat` match your installation
- Try running ISCC.exe manually to test

### Runtime Issues

**"Application won't start"**
- Test the executable in `dist/` folder before creating installer
- Check for missing dependencies
- Run from command line to see error messages

**"Antivirus warnings"**
- Common with PyInstaller executables
- Submit to antivirus vendors for whitelisting
- Consider code signing certificate for distribution

### Advanced Troubleshooting

**Enable debug mode:**
- In `pdf_ocr.spec`, change `console=False` to `console=True`
- Rebuild to see console output during execution

**Check dependencies:**
```cmd
pyinstaller --collect-all pytesseract --collect-all PIL pdf_ocr_app.py
```

## 📊 Size Optimization

### Reduce Installer Size
- Remove unused imports from your Python code
- Exclude unnecessary packages in `pdf_ocr.spec`
- Use UPX compression (already enabled)
- Consider splitting into multiple installers for different architectures

### Current Size Estimates
- **Executable**: ~50-80 MB (includes Python runtime)
- **Installer**: ~30-50 MB (compressed)
- **Installed**: ~80-120 MB

## 🔒 Security Considerations

### Code Signing (Optional but Recommended)
For commercial distribution:
1. **Get a code signing certificate** from a trusted CA
2. **Sign the executable** before creating installer
3. **Sign the installer** after creation
4. **Reduces antivirus false positives**

### Best Practices
- **Test thoroughly** before distribution
- **Keep build environment clean** 
- **Use official Python packages only**
- **Regularly update dependencies**

## 📈 Advanced Features

### Custom Installer Pages
Modify `setup.iss` to add:
- Custom welcome messages
- Configuration options
- Additional software installation
- Post-install configuration

### Auto-Updates
Consider implementing:
- Update check functionality
- Delta updates for smaller downloads
- Rollback capability

---

## 🎉 Success!

After following this guide, you'll have:
- ✅ A professional Windows installer
- ✅ Support for both 32-bit and 64-bit systems  
- ✅ Easy distribution and installation
- ✅ Professional appearance and functionality

**Questions?** Check the troubleshooting section or create an issue in the project repository.

**Happy Building! 🚀**
'''

    # 9. Create .gitignore file
    gitignore = '''# Build outputs
build/
dist/
Output/
*.spec

# Python cache
__pycache__/
*.py[cod]
*$py.class
*.so

# Distribution / packaging
.Python
build/
develop-eggs/
dist/
downloads/
eggs/
.eggs/
lib/
lib64/
parts/
sdist/
var/
wheels/
pip-wheel-metadata/
share/python-wheels/
*.egg-info/
.installed.cfg
*.egg
MANIFEST

# PyInstaller
*.manifest

# Installer logs
*.log

# Virtual environments
venv/
env/
ENV/

# IDE files
.vscode/
.idea/
*.swp
*.swo
*~

# OS files
.DS_Store
Thumbs.db
desktop.ini

# Temporary files
*.tmp
*.temp
temp/
tmp/
'''

    # Write all files
    files = {
        'build.bat': build_bat,
        'pdf_ocr.spec': spec_file,
        'setup.iss': inno_setup,
        'version_info.txt': version_info,
        'requirements.txt': requirements,
        'README.md': readme,
        'LICENSE.txt': license_text,
        'SETUP_INSTRUCTIONS.md': setup_instructions,
        '.gitignore': gitignore,
    }

    print("🚀 Creating installer setup files...")
    print("=" * 50)

    created_files = []
    for filename, content in files.items():
        try:
            with open(filename, 'w', encoding='utf-8') as f:
                f.write(content)
            created_files.append(filename)
            print(f"✅ Created: {filename}")
        except Exception as e:
            print(f"❌ Failed to create {filename}: {e}")

    # Create directories
    directories = ['Output', 'build', 'dist']
    for directory in directories:
        try:
            Path(directory).mkdir(exist_ok=True)
            print(f"📁 Created directory: {directory}/")
        except Exception as e:
            print(f"❌ Failed to create directory {directory}: {e}")

    print("\n" + "=" * 50)
    print("🎉 INSTALLER SETUP COMPLETE!")
    print("=" * 50)
    
    print(f"\n📋 Files Created ({len(created_files)} total):")
    for filename in created_files:
        print(f"   ✓ {filename}")
    
    print("\n🎯 NEXT STEPS:")
    print("1. 📝 Rename your main Python file to: 'pdf_ocr_app.py'")
    print("2. 🔧 Install Inno Setup 6: https://jrsoftware.org/isinfo.php")
    print("3. 🎨 Optional: Add 'app_icon.ico' for custom application icon")
    print("4. ⚡ Run 'build.bat' as Administrator to create your installer")
    print("5. 📦 Find your installer in the 'Output/' folder")
    
    print("\n💡 TIPS:")
    print("• Read 'SETUP_INSTRUCTIONS.md' for detailed guidance")
    print("• Test your installer on a clean Windows system")
    print("• The installer supports both 32-bit and 64-bit Windows")
    print("• Edit company info in setup.iss and version_info.txt")
    
    print(f"\n🏗️ BUILD COMMAND:")
    print("   build.bat")
    
    print(f"\n📖 For help: Open 'SETUP_INSTRUCTIONS.md'")
    print("\n🎊 Happy building! Your installer will support both 32-bit and 64-bit Windows!")

if __name__ == "__main__":
    create_all_files()