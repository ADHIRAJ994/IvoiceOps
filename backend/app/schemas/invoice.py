
"""Pydantic schemas for invoice processing."""

from typing import Literal

from pydantic import BaseModel


class ExtractedPage(BaseModel):
    """Represents extracted information from one PDF page."""

    page_number: int
    text: str


class InvoiceUploadResponse(BaseModel):
    """Response returned after uploading an invoice."""

    invoice_id: str
    original_filename: str
    status: Literal["text_extracted"]

    page_count: int
    extracted_text: str

    pages: list[ExtractedPage]
