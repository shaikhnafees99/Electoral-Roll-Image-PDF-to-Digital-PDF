import flet as ft
import platform
import shutil
import subprocess
import os
import tempfile
import urllib.request
import pytesseract


def ensure_tesseract(page: ft.Page):
    """Checks if Tesseract is installed, installs silently on Windows if missing."""
    print("🔍 Checking if Tesseract is installed...")

    # If already installed
    if shutil.which("tesseract"):
        path = shutil.which("tesseract")
        print(f"✅ Found Tesseract at: {path}")
        pytesseract.pytesseract.tesseract_cmd = path
        return True

    # Only support Windows auto-install
    if platform.system() != "Windows":
        page.dialog = ft.AlertDialog(title=ft.Text("❌ Unsupported OS: Please install Tesseract manually."))
        page.dialog.open = True
        page.update()
        return False

    # Notify user
    page.snack_bar = ft.SnackBar(ft.Text("⚠ Installing Tesseract in background..."), open=True)
    page.update()

    try:
        # Download latest installer from UB Mannheim GitHub
        tesseract_url = "https://github.com/UB-Mannheim/tesseract/wiki"
        installer_link = "https://github.com/UB-Mannheim/tesseract/releases/download/v5.3.3/tesseract-ocr-w64-setup-5.3.3.20231005.exe"
        temp_installer = os.path.join(tempfile.gettempdir(), "tesseract_installer.exe")
        
        print("⬇ Downloading Tesseract installer...")
        urllib.request.urlretrieve(installer_link, temp_installer)

        print("⚙ Running silent installer...")
        subprocess.run([temp_installer, "/SILENT", "/VERYSILENT", "/SUPPRESSMSGBOXES"], check=True)

        # Verify installation
        path = shutil.which("tesseract")
        if path:
            print(f"✅ Tesseract installed at: {path}")
            pytesseract.pytesseract.tesseract_cmd = path
            return True
        else:
            print("❌ Installed but not found in PATH.")
            return False

    except Exception as e:
        print(f"❌ Installation failed: {e}")
        page.dialog = ft.AlertDialog(title=ft.Text(f"Tesseract install failed: {e}"))
        page.dialog.open = True
        page.update()
        return False



def main(page: ft.Page):
    page.title = "OCR App with Auto Tesseract Installer"

    # Ensure Tesseract is installed before anything
    if not ensure_tesseract(page):
        return  # Stop app if install failed

    def run_ocr(e):
        if not file_picker.result or not file_picker.result.files:
            page.snack_bar = ft.SnackBar(ft.Text("Please select an image."), open=True)
            page.update()
            return

        img_path = file_picker.result.files[0].path
        print(f"📄 Running OCR on: {img_path}")
        text = pytesseract.image_to_string(img_path)
        output.value = text
        page.update()

    file_picker = ft.FilePicker(on_result=lambda e: None)
    output = ft.TextField(label="OCR Output", multiline=True, min_lines=10, expand=True)

    page.overlay.append(file_picker)

    page.add(
        ft.Column(
            [
                ft.ElevatedButton("Select Image", on_click=lambda e: file_picker.pick_files(allow_multiple=False)),
                ft.ElevatedButton("Run OCR", on_click=run_ocr),
                output
            ]
        )
    )


if __name__ == "__main__":
    ft.app(target=main)
