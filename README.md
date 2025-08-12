# PDF OCR Converter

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
