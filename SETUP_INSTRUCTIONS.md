# 📦 PDF OCR Converter - Complete Build Guide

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
   cd C:\path	o\your\project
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
