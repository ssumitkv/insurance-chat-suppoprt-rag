import re
from dataclasses import dataclass

import fitz  # PyMuPDF

from app.core.exceptions import AppError

MIN_CHARS_PER_PAGE = 40
SECTION_HEADING_RE = re.compile(
    r"^(?:section\s+\d+(?:\.\d+)*[:.\-\s]+|\d+(?:\.\d+)*\s+[A-Z][A-Za-z0-9\s,&/\-()]{2,80}|[A-Z][A-Z\s,&/\-()]{4,60})$"
)


class ScannedPDFError(AppError):
    def __init__(self, message: str = "PDF appears to be scanned or contains insufficient text. OCR is required.") -> None:
        super().__init__(message=message, code="NEEDS_OCR", status_code=422)


@dataclass(frozen=True)
class ExtractedPage:
    page_number: int
    text: str
    section_title: str | None
    char_count: int


def detect_section_heading(text: str) -> str | None:
    for line in text.splitlines()[:12]:
        cleaned = line.strip()
        if not cleaned or len(cleaned) > 100:
            continue
        if SECTION_HEADING_RE.match(cleaned):
            return cleaned[:255]
    return None


def extract_pdf_pages(pdf_bytes: bytes, min_total_chars: int = 80) -> list[ExtractedPage]:
    """Extract text page-by-page using PyMuPDF and detect scanned/empty documents."""
    if not pdf_bytes.startswith(b"%PDF-"):
        raise AppError("Invalid PDF signature", code="INVALID_PDF", status_code=422)

    pages: list[ExtractedPage] = []
    last_section: str | None = None
    total_chars = 0

    with fitz.open(stream=pdf_bytes, filetype="pdf") as doc:
        if doc.page_count == 0:
            raise AppError("PDF has no pages", code="EMPTY_PDF", status_code=422)

        for idx, page in enumerate(doc):
            raw_text = page.get_text("text") or ""
            cleaned_text = re.sub(r"\n{3,}", "\n\n", raw_text).strip()
            heading = detect_section_heading(cleaned_text)
            if heading:
                last_section = heading
            char_count = len(cleaned_text)
            total_chars += char_count
            pages.append(
                ExtractedPage(
                    page_number=idx + 1,
                    text=cleaned_text,
                    section_title=heading or last_section,
                    char_count=char_count,
                )
            )

    if total_chars < min_total_chars:
        raise ScannedPDFError(
            "Insufficient extractable text found in PDF. The document appears to be scanned and requires OCR."
        )

    non_empty_pages = [p for p in pages if p.char_count >= MIN_CHARS_PER_PAGE]
    if len(non_empty_pages) == 0:
        raise ScannedPDFError()

    return pages
