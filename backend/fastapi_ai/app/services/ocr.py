"""Text extraction: native PDF text layer first, OCR fallback for scanned pages/images."""
import io
import logging

import fitz  # PyMuPDF
import pytesseract
from docx import Document as DocxDocument
from PIL import Image

logger = logging.getLogger(__name__)


def extract_text_from_pdf(file_bytes: bytes) -> tuple[str, str, int]:
    """Try the embedded text layer per page; OCR any page that comes back empty."""
    doc = fitz.open(stream=file_bytes, filetype="pdf")
    page_texts = []
    used_ocr = False

    for page in doc:
        text = page.get_text().strip()
        if len(text) < 20:  # likely a scanned page -> OCR it
            used_ocr = True
            pix = page.get_pixmap(dpi=300)
            img = Image.open(io.BytesIO(pix.tobytes("png")))
            text = pytesseract.image_to_string(img)
        page_texts.append(text)

    engine = "pymupdf+tesseract" if used_ocr else "pymupdf"
    return "\n\n".join(page_texts), engine, len(doc)


def extract_text_from_image(file_bytes: bytes) -> tuple[str, str, int]:
    img = Image.open(io.BytesIO(file_bytes))
    text = pytesseract.image_to_string(img)
    return text, "tesseract", 1


def extract_text_from_docx(file_bytes: bytes) -> tuple[str, str, int]:
    doc = DocxDocument(io.BytesIO(file_bytes))
    paragraphs = [p.text for p in doc.paragraphs]
    text = "\n".join(paragraphs)
    return text, "python-docx", 1


def extract_text_from_txt(file_bytes: bytes) -> tuple[str, str, int]:
    return file_bytes.decode("utf-8", errors="ignore"), "plaintext", 1


def extract_text(file_bytes: bytes, mime_type: str, filename: str) -> dict:
    filename_lower = (filename or "").lower()

    if "pdf" in mime_type or filename_lower.endswith(".pdf"):
        text, engine, page_count = extract_text_from_pdf(file_bytes)
    elif "wordprocessingml" in mime_type or filename_lower.endswith(".docx"):
        text, engine, page_count = extract_text_from_docx(file_bytes)
    elif mime_type.startswith("image/") or filename_lower.endswith((".png", ".jpg", ".jpeg", ".tiff")):
        text, engine, page_count = extract_text_from_image(file_bytes)
    elif "text/plain" in mime_type or filename_lower.endswith(".txt"):
        text, engine, page_count = extract_text_from_txt(file_bytes)
    else:
        # Best-effort fallback
        text, engine, page_count = extract_text_from_txt(file_bytes)

    return {
        "text": text.strip(),
        "engine": engine,
        "confidence": None,
        "page_count": page_count,
    }
