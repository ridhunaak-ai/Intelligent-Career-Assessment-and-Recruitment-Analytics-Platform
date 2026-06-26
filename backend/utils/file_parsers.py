from pathlib import Path

import pdfplumber
from docx import Document


def extract_text(path: Path) -> str:
    suffix = path.suffix.lower()
    if suffix == ".pdf":
        with pdfplumber.open(path) as pdf:
            return "\n".join(page.extract_text() or "" for page in pdf.pages)
    if suffix == ".docx":
        document = Document(path)
        return "\n".join(paragraph.text for paragraph in document.paragraphs)
    if suffix in {".txt", ".md"}:
        return path.read_text(encoding="utf-8", errors="ignore")
    if suffix in {".png", ".jpg", ".jpeg", ".webp"}:
        try:
            import easyocr

            reader = easyocr.Reader(["en"], gpu=False)
            return "\n".join(reader.readtext(str(path), detail=0))
        except Exception:
            return "OCR is unavailable. Install EasyOCR dependencies and retry."
    return ""
