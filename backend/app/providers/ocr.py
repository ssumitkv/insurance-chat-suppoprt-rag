from typing import Protocol


class OCRProvider(Protocol):
    """Extension interface for future OCR engines (e.g. AWS Textract, Tesseract)."""

    def extract_text_from_pdf(self, pdf_bytes: bytes) -> list[str]: ...
