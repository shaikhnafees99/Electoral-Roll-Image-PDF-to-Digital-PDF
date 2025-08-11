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
import urllib.request
import sys

# If Homebrew-installed tesseract isn't on PATH, uncomment & set the path:
# pytesseract.pytesseract.tesseract_cmd = "/opt/homebrew/bin/tesseract"

pdf_path = None

# -------- Ensure Tesseract Installed --------
def ensure_tesseract():
    if shutil.which("tesseract"):
        return shutil.which("tesseract")  # return path

    os_name = platform.system()
    if os_name == "Windows":
        messagebox.showinfo(
            "Tesseract Not Found",
            "Tesseract OCR is not installed.\nThe installer will be downloaded and run."
        )
        try:
            url = "https://github.com/tesseract-ocr/tesseract/releases/download/5.5.0/tesseract-ocr-w64-setup-5.5.0.20241111.exe"
            installer_path = "tesseract_installer.exe"
            urllib.request.urlretrieve(url, installer_path)
            subprocess.run([installer_path, "/SILENT"], check=True)
            return shutil.which("tesseract")  # recheck
        except Exception as e:
            messagebox.showerror("Install Failed", f"Could not install Tesseract:\n{e}")
            sys.exit(1)

    elif os_name == "Darwin":  # macOS
        if shutil.which("brew") is None:
            messagebox.showerror(
                "Homebrew Required",
                "Tesseract is missing and Homebrew is not installed.\n"
                "Please install Homebrew first: https://brew.sh/"
            )
            sys.exit(1)
        try:
            subprocess.run(["brew", "install", "tesseract"], check=True)
            return shutil.which("tesseract")
        except subprocess.CalledProcessError as e:
            messagebox.showerror("Install Failed", f"Could not install Tesseract:\n{e}")
            sys.exit(1)

    else:
        messagebox.showerror(
            "Unsupported OS",
            f"Automatic install not supported for {os_name}.\nPlease install Tesseract manually."
        )
        sys.exit(1)


def select_pdf():
    global pdf_path
    file_path = filedialog.askopenfilename(filetypes=[("PDF Files", "*.pdf")])
    if not file_path:
        return
    pdf_path = file_path
    base_name = os.path.splitext(os.path.basename(pdf_path))[0]
    entry_filename.delete(0, tk.END)
    entry_filename.insert(0, base_name+'-ocr')
    lbl_selected_file.config(text=f"Selected: {os.path.basename(file_path)}")
    btn_convert.config(state=tk.NORMAL)

def start_conversion():
    if not pdf_path:
        messagebox.showerror("Error", "Please select a PDF first.")
        return

    new_name = entry_filename.get().strip()
    if not new_name:
        messagebox.showerror("Error", "Please enter a file name.")
        return

    output_path = os.path.join(os.path.dirname(pdf_path), f"{new_name}.pdf")

    # disable controls while working
    btn_select.config(state=tk.DISABLED)
    btn_convert.config(state=tk.DISABLED)
    lbl_status.config(text="Processing...", foreground="blue")

    thread = threading.Thread(target=worker, args=(pdf_path, output_path), daemon=True)
    thread.start()

def worker(in_pdf, out_pdf):
    try:
        doc = fitz.open(in_pdf)
    except Exception as e:
        root.after(0, lambda: on_error(f"Failed to open PDF: {e}"))
        return

    try:
        new_pdf = fitz.open()  # empty PDF for merging OCR pages

        for page in doc:
            # render page to image (dpi can be adjusted; 200-300 gives better OCR)
            pix = page.get_pixmap(dpi=300)
            # choose PIL image mode
            mode = "RGBA" if pix.n == 4 else "RGB"
            img = Image.frombytes(mode, [pix.width, pix.height], pix.samples)

            # run Tesseract to create a single-page PDF with invisible text layer
            ocr_pdf_bytes = pytesseract.image_to_pdf_or_hocr(img, extension="pdf")

            # open that pdf bytes with PyMuPDF and insert to final PDF
            ocr_pdf = fitz.open(stream=ocr_pdf_bytes, filetype="pdf")
            new_pdf.insert_pdf(ocr_pdf)
            ocr_pdf.close()

        # save final searchable PDF
        new_pdf.save(out_pdf)
        new_pdf.close()
        doc.close()
        root.after(0, lambda: on_success(out_pdf))

    except Exception as e:
        root.after(0, lambda: on_error(str(e)))

def on_success(out_path):
    btn_select.config(state=tk.NORMAL)
    btn_convert.config(state=tk.NORMAL)
    lbl_status.config(text="Done ✅", foreground="green")
    messagebox.showinfo("Success", f"Searchable PDF saved as:\n{out_path}")

def on_error(msg):
    btn_select.config(state=tk.NORMAL)
    btn_convert.config(state=tk.NORMAL)
    lbl_status.config(text="Error ❌", foreground="red")
    messagebox.showerror("Error", msg)

# ---------- GUI ----------
root = tk.Tk()
root.title("PDF → Searchable PDF")
root.geometry("480x260")
root.resizable(False, False)

# Check Tesseract
tess_path = ensure_tesseract()
if platform.system() == "Windows" and tess_path:
    pytesseract.pytesseract.tesseract_cmd = tess_path

style = ttk.Style()
style.configure("TButton", font=("Segoe UI", 11), padding=6)
style.configure("TLabel", font=("Segoe UI", 10))

ttk.Label(root, text="PDF → Searchable PDF", font=("Segoe UI", 14, "bold")).pack(pady=10)

btn_select = ttk.Button(root, text="📂 Select PDF", command=select_pdf)
btn_select.pack(pady=6)

lbl_selected_file = ttk.Label(root, text="No file selected", foreground="gray")
lbl_selected_file.pack(pady=2)

ttk.Label(root, text="Output File Name:").pack(pady=(10, 0))
entry_filename = ttk.Entry(root, width=50)
entry_filename.pack(pady=5)

btn_convert = ttk.Button(root, text="🔄 Convert & Save", command=start_conversion, state=tk.DISABLED)
btn_convert.pack(pady=12)

lbl_status = ttk.Label(root, text="", font=("Segoe UI", 10))
lbl_status.pack(pady=4)

root.mainloop()
