
"""Extracts readable text from invoice PDF documents."""

from pathlib import Path

import pymupdf


class PDFExtractionError(Exception):
    """Raised when PDF text extraction fails."""


def extract_text_from_pdf(file_path: Path) -> dict:
    """
    Extract text and page information from a PDF.

    Returns:
        A dictionary containing page count,
        complete document text, and individual pages.
    """

    try:
        with pymupdf.open(file_path) as document:

            # Check whether the PDF is encrypted.
            if document.is_encrypted:
                raise PDFExtractionError(
                    "Encrypted PDFs are not supported."
                )

            page_count = len(document)

            if page_count == 0:
                raise PDFExtractionError(
                    "The PDF contains no pages."
                )

            extracted_pages = []

            # Extract text from each PDF page.
            for page_number, page in enumerate(
                document,
                start=1,
            ):
                page_text = page.get_text("text").strip()

                extracted_pages.append({
                    "page_number": page_number,
                    "text": page_text,
                })

            # Combine all page text.
            full_text = "\n\n".join(
                page["text"]
                for page in extracted_pages
                if page["text"]
            )

            # Detect scanned PDFs without selectable text.
            if not full_text.strip():
                raise PDFExtractionError(
                    "No selectable text found. "
                    "This PDF may require OCR processing."
                )

            return {
                "page_count": page_count,
                "text": full_text,
                "pages": extracted_pages,
            }

    except PDFExtractionError:
        raise

    except Exception as exc:
        raise PDFExtractionError(
            "Unable to read or process the PDF document."
        ) from exc
