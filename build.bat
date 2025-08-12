@echo off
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

if not exist "dist\PDFOCRConverter.exe" (
    echo [ERROR] Build failed! PDFOCRConverter.exe not found
    pause
    exit /b 1
)

echo [SUCCESS] Executable built successfully!

echo.
echo [STEP 3/4] Creating installer with Inno Setup...

set INNO_PATH=""
if exist "C:\Program Files (x86)\Inno Setup 6\ISCC.exe" (
    set INNO_PATH="C:\Program Files (x86)\Inno Setup 6\ISCC.exe"
) else if exist "C:\Program Files\Inno Setup 6\ISCC.exe" (
    set INNO_PATH="C:\Program Files\Inno Setup 6\ISCC.exe"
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
if exist "Output\*.exe" (
    echo [SUCCESS] Build complete!
    echo.
    echo Your installer has been created in the Output folder:
    for %%f in (Output\*.exe) do echo   %%~nxf
    echo.
    echo The installer supports both 32-bit and 64-bit Windows.
) else (
    echo [ERROR] Installer file not found in Output folder
)

echo.
echo Press any key to exit...
pause >nul
