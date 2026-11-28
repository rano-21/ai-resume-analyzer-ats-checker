import os
from io import BytesIO
from PIL import Image
from docx import Document
import fitz
import pytesseract

windows_tesseract = r"C:\Program Files\Tesseract-OCR\tesseract.exe"
if os.name == "nt" and os.path.exists(windows_tesseract):
    pytesseract.pytesseract.tesseract_cmd = windows_tesseract

def extract_pdf_text_with_ocr(file):
    if file is None:
        return ""
    file.seek(0)
    pdf_bytes = file.read()
    if not pdf_bytes:
        return ""

    extracted_text = []
    try:
        with fitz.open(stream=pdf_bytes, filetype="pdf") as document:
            for page in document:
                text = page.get_text("text").strip()
                if len(text) < 40:
                    pix = page.get_pixmap(matrix=fitz.Matrix(2, 2), alpha=False)
                    image = Image.open(BytesIO(pix.tobytes("png")))
                    text = pytesseract.image_to_string(image, lang="eng").strip()
                if text:
                    extracted_text.append(text)
    except fitz.EmptyFileError:
        return ""

    return "\n\n".join(extracted_text)




def extract_pdf_text(file):
    if file is None:
        return ""
    file.seek(0)
    data = file.read()
    if not data:
        return ""
    try:
        with fitz.open(stream=data, filetype="pdf") as document:
            return "".join(page.get_text("text") for page in document)
    except fitz.EmptyFileError:
        return ""


def extract_docx_text(file):
    if file is None:
        return ""
    file.seek(0)
    data = file.read()
    if not data:
        return ""

    document = Document(BytesIO(data))
    parts = [p.text.strip() for p in document.paragraphs if p.text.strip()]

    for table in document.tables:
        for row in table.rows:
            row_cells = [cell.text.strip() for cell in row.cells if cell.text.strip()]
            if row_cells:
                parts.append(" | ".join(row_cells))

    return "\n\n".join(parts)

def extract_image_text(file):
    if file is None:
        return ""
    file.seek(0)
    data = file.read()
    if not data:
        return ""

    image = Image.open(BytesIO(data))
    return pytesseract.image_to_string(image, lang="eng").strip()