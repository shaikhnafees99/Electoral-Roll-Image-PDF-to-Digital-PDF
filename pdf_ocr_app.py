import tkinter as tk
from tkinter import filedialog, messagebox, ttk
import threading
import os
import fitz  # PyMuPDF
from PIL import Image
import pytesseract
import shutil
import platform
import subprocess
import sys
from pathlib import Path
import time
from dataclasses import dataclass
from typing import Optional, Callable
import logging
import webbrowser

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

@dataclass
class AppState:
    """Application state management"""
    pdf_path: Optional[str] = None
    is_processing: bool = False
    total_pages: int = 0
    current_page: int = 0

class TesseractManager:
    """Handles Tesseract installation and configuration"""
    
    @staticmethod
    def ensure_tesseract() -> Optional[str]:
        """Ensure Tesseract is installed and return its path"""
        tess_path = shutil.which("tesseract")
        if tess_path:
            logger.info(f"Tesseract found at: {tess_path}")
            return tess_path

        os_name = platform.system()
        
        if os_name == "Windows":
            return TesseractManager._install_windows()
        elif os_name == "Darwin":
            return TesseractManager._install_macos()
        else:
            messagebox.showerror(
                "Unsupported OS",
                f"Automatic install not supported for {os_name}.\n"
                "Please install Tesseract manually."
            )
            sys.exit(1)

    @staticmethod
    def _install_windows() -> Optional[str]:
        """Install Tesseract on Windows or find existing installation"""
        # First, try to find Tesseract in common installation paths
        common_paths = [
            r"C:\Program Files\Tesseract-OCR\tesseract.exe",
            r"C:\Program Files (x86)\Tesseract-OCR\tesseract.exe",
            r"C:\Users\{}\AppData\Local\Tesseract-OCR\tesseract.exe".format(os.environ.get('USERNAME', '')),
            r"C:\tools\tesseract\tesseract.exe"
        ]
        
        for path in common_paths:
            if Path(path).exists():
                logger.info(f"✅ Found existing Tesseract at: {path}")
                # Add to PATH for this session
                tesseract_dir = str(Path(path).parent)
                if tesseract_dir not in os.environ.get('PATH', ''):
                    os.environ['PATH'] = tesseract_dir + os.pathsep + os.environ.get('PATH', '')
                return path
        
        # If not found, try to install
        messagebox.showinfo(
            "Tesseract Not Found",
            "Tesseract OCR was not found in common locations.\n"
            "Attempting to install via winget..."
        )
        
        try:
            # Check if winget is available
            result = subprocess.run(
                ["winget", "--version"], 
                capture_output=True, 
                text=True, 
                timeout=10
            )
            
            if result.returncode != 0:
                return TesseractManager._fallback_windows_install()
            
            # Try to install with winget
            install_result = subprocess.run([
                "winget", "install", "-e", "--id", 
                "UB-Mannheim.TesseractOCR", "--silent", "--accept-source-agreements"
            ], capture_output=True, text=True, timeout=300)
            
            # Even if winget reports an error, check if Tesseract is now available
            time.sleep(3)  # Wait for installation to settle
            
            # Refresh PATH and check again
            for path in common_paths:
                if Path(path).exists():
                    logger.info("✅ Tesseract installation detected")
                    tesseract_dir = str(Path(path).parent)
                    if tesseract_dir not in os.environ.get('PATH', ''):
                        os.environ['PATH'] = tesseract_dir + os.pathsep + os.environ.get('PATH', '')
                    return path
            
            # Check if it's now in PATH
            tess_path = shutil.which("tesseract")
            if tess_path:
                logger.info("✅ Tesseract found in PATH after installation")
                return tess_path
            
            # If still not found, try fallback
            if install_result.returncode != 0:
                logger.warning(f"Winget install had issues (code {install_result.returncode}), trying fallback")
                return TesseractManager._fallback_windows_install()
                        
        except Exception as e:
            logger.warning(f"Winget installation failed: {e}, trying fallback")
            return TesseractManager._fallback_windows_install()
        
        return None
    
    @staticmethod
    def _fallback_windows_install() -> Optional[str]:
        """Fallback installation method for Windows"""
        response = messagebox.askyesno(
            "Manual Installation Required",
            "Automatic installation failed.\n\n"
            "Would you like to:\n"
            "• YES: Open the Tesseract download page for manual installation\n"
            "• NO: Continue and specify Tesseract path manually\n\n"
            "After manual installation, restart this application."
        )
        
        if response:
            # Open download page
            import webbrowser
            webbrowser.open("https://github.com/UB-Mannheim/tesseract/wiki")
            messagebox.showinfo(
                "Manual Installation",
                "Please download and install Tesseract from the opened webpage.\n"
                "Then restart this application."
            )
            sys.exit(0)
        else:
            # Let user specify path
            manual_path = filedialog.askopenfilename(
                title="Select tesseract.exe",
                filetypes=[("Executable files", "*.exe"), ("All files", "*.*")],
                initialdir=r"C:\Program Files"
            )
            
            if manual_path and Path(manual_path).exists():
                if Path(manual_path).name.lower() == "tesseract.exe":
                    logger.info(f"✅ Manual Tesseract path selected: {manual_path}")
                    return manual_path
                else:
                    messagebox.showerror("Invalid File", "Please select tesseract.exe")
            
            messagebox.showerror(
                "Installation Required",
                "Tesseract is required to run this application.\n"
                "Please install it and restart the application."
            )
            sys.exit(1)

    @staticmethod
    def _install_macos() -> Optional[str]:
        """Install Tesseract on macOS using Homebrew"""
        if shutil.which("brew") is None:
            messagebox.showerror(
                "Homebrew Required",
                "Tesseract is missing and Homebrew is not installed.\n"
                "Please install Homebrew first: https://brew.sh/"
            )
            sys.exit(1)
        
        try:
            subprocess.run(["brew", "install", "tesseract"], check=True, timeout=300)
            return shutil.which("tesseract")
        except subprocess.CalledProcessError as e:
            messagebox.showerror("Install Failed", f"Could not install Tesseract:\n{e}")
            sys.exit(1)

class PDFProcessor:
    """Handles PDF processing with OCR"""
    
    def __init__(self, progress_callback: Optional[Callable[[int, int], None]] = None):
        self.progress_callback = progress_callback
    
    def process_pdf(self, input_path: str, output_path: str) -> None:
        """Process PDF with OCR and create searchable version"""
        try:
            doc = fitz.open(input_path)
            total_pages = len(doc)
            
            if self.progress_callback:
                self.progress_callback(0, total_pages)
            
            # Create new PDF for OCR results
            new_pdf = fitz.open()
            
            for page_num, page in enumerate(doc):
                try:
                    # Render page to high-quality image
                    # Higher DPI = better OCR accuracy but slower processing
                    pix = page.get_pixmap(dpi=300)
                    
                    # Convert to PIL Image
                    mode = "RGBA" if pix.n == 4 else "RGB"
                    img = Image.frombytes(mode, [pix.width, pix.height], pix.samples)
                    
                    # Apply image preprocessing for better OCR
                    img = self._preprocess_image(img)
                    
                    # Generate OCR PDF with invisible text layer
                    ocr_pdf_bytes = pytesseract.image_to_pdf_or_hocr(
                        img, 
                        extension="pdf",
                        config="--oem 3 --psm 6"  # Optimized OCR settings
                    )
                    
                    # Insert OCR page into final PDF
                    ocr_pdf = fitz.open(stream=ocr_pdf_bytes, filetype="pdf")
                    new_pdf.insert_pdf(ocr_pdf)
                    ocr_pdf.close()
                    
                    # Update progress
                    if self.progress_callback:
                        self.progress_callback(page_num + 1, total_pages)
                        
                except Exception as e:
                    logger.error(f"Error processing page {page_num + 1}: {e}")
                    # Continue with other pages even if one fails
                    continue
            
            # Save the searchable PDF
            new_pdf.save(output_path, garbage=4, deflate=True)  # Optimize file size
            new_pdf.close()
            doc.close()
            
            logger.info(f"Successfully processed {total_pages} pages")
            
        except Exception as e:
            logger.error(f"PDF processing failed: {e}")
            raise
    
    def _preprocess_image(self, img: Image.Image) -> Image.Image:
        """Apply image preprocessing to improve OCR accuracy"""
        # Convert to grayscale for better OCR
        if img.mode != 'L':
            img = img.convert('L')
        
        # Optional: Apply additional preprocessing here
        # - Noise reduction
        # - Contrast enhancement
        # - Skew correction
        
        return img

class PDFOCRApp:
    """Main application class"""
    
    def __init__(self):
        self.state = AppState()
        self.processor = PDFProcessor(progress_callback=self._update_progress)
        self._setup_gui()
        self._setup_tesseract()
    
    def _setup_tesseract(self):
        """Initialize Tesseract"""
        tess_path = TesseractManager.ensure_tesseract()
        if platform.system() == "Windows" and tess_path:
            pytesseract.pytesseract.tesseract_cmd = tess_path
    
    def _setup_gui(self):
        """Initialize the GUI"""
        self.root = tk.Tk()
        self.root.title("PDF Image → Digital PDF")
        self.root.geometry("500x320")
        self.root.resizable(False, False)
        
        # Configure styles
        style = ttk.Style()
        style.configure("TButton", font=("Segoe UI", 11), padding=8)
        style.configure("TLabel", font=("Segoe UI", 10))
        style.configure("Title.TLabel", font=("Segoe UI", 14, "bold"))
        
        self._create_widgets()
    
    def _create_widgets(self):
        """Create GUI widgets"""
        # Title
        ttk.Label(
            self.root, 
            text="PDF → Searchable PDF", 
            style="Title.TLabel"
        ).pack(pady=12)
        
        # File selection
        self.btn_select = ttk.Button(
            self.root, 
            text="📂 Select PDF", 
            command=self._select_pdf
        )
        self.btn_select.pack(pady=8)
        
        # Selected file label
        self.lbl_selected_file = ttk.Label(
            self.root, 
            text="No file selected", 
            foreground="gray"
        )
        self.lbl_selected_file.pack(pady=4)
        
        # Output filename
        ttk.Label(self.root, text="Output File Name:").pack(pady=(12, 0))
        self.entry_filename = ttk.Entry(self.root, width=55, font=("Segoe UI", 10))
        self.entry_filename.pack(pady=6)
        
        # Convert button
        self.btn_convert = ttk.Button(
            self.root, 
            text="🔄 Convert & Save", 
            command=self._start_conversion,
            state=tk.DISABLED
        )
        self.btn_convert.pack(pady=12)
        
        # Progress bar
        self.progress_var = tk.DoubleVar()
        self.progress_bar = ttk.Progressbar(
            self.root,
            variable=self.progress_var,
            maximum=100,
            length=400
        )
        self.progress_bar.pack(pady=8)
        self.progress_bar.pack_forget()  # Hide initially
        
        # Status label
        self.lbl_status = ttk.Label(
            self.root, 
            text="Ready", 
            font=("Segoe UI", 10)
        )
        self.lbl_status.pack(pady=6)
        
        # Info label
        info_text = ("Tip: Higher quality PDFs produce better OCR results.\n"
                    "Processing time depends on PDF size and complexity.")
        ttk.Label(
            self.root, 
            text=info_text, 
            font=("Segoe UI", 8), 
            foreground="gray",
            justify=tk.CENTER
        ).pack(pady=8)
    
    def _select_pdf(self):
        """Handle PDF file selection"""
        file_path = filedialog.askopenfilename(
            title="Select PDF file",
            filetypes=[("PDF Files", "*.pdf"), ("All Files", "*.*")]
        )
        
        if not file_path:
            return
        
        self.state.pdf_path = file_path
        
        # Generate default output filename
        base_name = Path(file_path).stem
        self.entry_filename.delete(0, tk.END)
        self.entry_filename.insert(0, f"{base_name}_searchable")
        
        # Update UI
        filename = Path(file_path).name
        if len(filename) > 50:
            filename = filename[:47] + "..."
        
        self.lbl_selected_file.config(
            text=f"Selected: {filename}",
            foreground="black"
        )
        self.btn_convert.config(state=tk.NORMAL)
        self.lbl_status.config(text="Ready to convert", foreground="blue")
    
    def _start_conversion(self):
        """Start the PDF conversion process"""
        if not self.state.pdf_path:
            messagebox.showerror("Error", "Please select a PDF file first.")
            return
        
        output_name = self.entry_filename.get().strip()
        if not output_name:
            messagebox.showerror("Error", "Please enter an output filename.")
            return
        
        # Ensure .pdf extension
        if not output_name.lower().endswith('.pdf'):
            output_name += '.pdf'
        
        output_path = Path(self.state.pdf_path).parent / output_name
        
        # Check if output file already exists
        if output_path.exists():
            if not messagebox.askyesno(
                "File Exists", 
                f"'{output_name}' already exists. Overwrite?"
            ):
                return
        
        # Disable controls and show progress
        self._set_processing_state(True)
        
        # Start processing in background thread
        thread = threading.Thread(
            target=self._process_pdf_worker,
            args=(self.state.pdf_path, str(output_path)),
            daemon=True
        )
        thread.start()
    
    def _process_pdf_worker(self, input_path: str, output_path: str):
        """Worker thread for PDF processing"""
        try:
            self.processor.process_pdf(input_path, output_path)
            self.root.after(0, lambda: self._on_success(output_path))
        except Exception as e:
            self.root.after(0, lambda: self._on_error(str(e)))
    
    def _update_progress(self, current: int, total: int):
        """Update progress bar (called from worker thread)"""
        self.state.current_page = current
        self.state.total_pages = total
        
        if total > 0:
            progress = (current / total) * 100
            self.root.after(0, lambda: self._update_progress_ui(current, total, progress))
    
    def _update_progress_ui(self, current: int, total: int, progress: float):
        """Update progress UI (called on main thread)"""
        self.progress_var.set(progress)
        self.lbl_status.config(
            text=f"Processing page {current} of {total}...",
            foreground="blue"
        )
    
    def _set_processing_state(self, processing: bool):
        """Enable/disable controls based on processing state"""
        self.state.is_processing = processing
        
        state = tk.DISABLED if processing else tk.NORMAL
        self.btn_select.config(state=state)
        self.btn_convert.config(state=state)
        self.entry_filename.config(state=state)
        
        if processing:
            self.progress_bar.pack(pady=8)
            self.progress_var.set(0)
            self.lbl_status.config(text="Starting conversion...", foreground="blue")
        else:
            self.progress_bar.pack_forget()
    
    def _on_success(self, output_path: str):
        """Handle successful conversion"""
        self._set_processing_state(False)
        self.lbl_status.config(text="Conversion completed! ✅", foreground="green")
        
        # Show success message with option to open file location
        result = messagebox.askquestion(
            "Success",
            f"Searchable PDF saved successfully!\n\n{Path(output_path).name}\n\n"
            "Would you like to open the containing folder?",
            icon='question'
        )
        
        if result == 'yes':
            self._open_file_location(output_path)
    
    def _on_error(self, error_msg: str):
        """Handle conversion error"""
        self._set_processing_state(False)
        self.lbl_status.config(text="Conversion failed ❌", foreground="red")
        
        logger.error(f"Conversion error: {error_msg}")
        messagebox.showerror(
            "Conversion Error",
            f"Failed to convert PDF:\n\n{error_msg}\n\n"
            "Please check that the PDF is not corrupted and try again."
        )
    
    def _open_file_location(self, file_path: str):
        """Open file location in system file manager"""
        try:
            if platform.system() == "Windows":
                subprocess.run(["explorer", "/select,", file_path])
            elif platform.system() == "Darwin":
                subprocess.run(["open", "-R", file_path])
            else:
                subprocess.run(["xdg-open", str(Path(file_path).parent)])
        except Exception as e:
            logger.warning(f"Could not open file location: {e}")
    
    def run(self):
        """Start the application"""
        try:
            self.root.mainloop()
        except KeyboardInterrupt:
            logger.info("Application interrupted by user")
        except Exception as e:
            logger.error(f"Application error: {e}")
            messagebox.showerror("Application Error", f"An unexpected error occurred:\n{e}")

def main():
    """Main entry point"""
    try:
        app = PDFOCRApp()
        app.run()
    except Exception as e:
        logger.error(f"Failed to start application: {e}")
        if hasattr(tk, 'messagebox'):
            messagebox.showerror("Startup Error", f"Failed to start application:\n{e}")

if __name__ == "__main__":
    main()