import pytesseract
from PIL import Image
from pdf2image import convert_from_bytes
import io

# Set tesseract path if needed
pytesseract.pytesseract.tesseract_cmd = r"C:\Program Files\Tesseract-OCR\tesseract.exe"

def extract_text_from_file(file_bytes: bytes) -> str:
    try:
        # Convert PDF to list of images
        images =  images = convert_from_bytes(file_bytes, poppler_path=r"D:\poppler-24.08.0\Library\bin")
        full_text = ""
        for image in images:
            text = pytesseract.image_to_string(image)
            full_text += text + "\n"
        return full_text.strip()
    except Exception as e:
        return f"[OCR Error]: {str(e)}"
