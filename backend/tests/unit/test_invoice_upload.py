
"""Tests for the invoice upload API."""

import pymupdf

from fastapi.testclient import TestClient

from app.main import app
from app.api.v1 import invoices
from app.core.config import Settings


client = TestClient(app)


def create_test_pdf(text="Invoice Number: INV-001"):
    """Create a small PDF for testing."""

    document = pymupdf.open()

    page = document.new_page()

    page.insert_text(
        (72, 72),
        text,
    )

    pdf_bytes = document.tobytes()

    document.close()

    return pdf_bytes


def configure_test_settings(monkeypatch, tmp_path, max_size=1024 * 1024):
    """Use temporary storage during tests."""

    test_settings = Settings(
        upload_dir=tmp_path / "test_invoices",
        max_upload_size_bytes=max_size,
    )

    monkeypatch.setattr(
        invoices,
        "get_settings",
        lambda: test_settings,
    )


def test_successful_invoice_upload(monkeypatch, tmp_path):
    """Test uploading and extracting a valid PDF."""

    configure_test_settings(monkeypatch, tmp_path)

    pdf_data = create_test_pdf(
        "Invoice Number: INV-001"
    )

    response = client.post(
        "/api/v1/invoices/upload",
        files={
            "file": (
                "invoice.pdf",
                pdf_data,
                "application/pdf",
            )
        },
    )

    assert response.status_code == 201

    result = response.json()

    assert result["status"] == "text_extracted"
    assert result["original_filename"] == "invoice.pdf"
    assert result["page_count"] == 1
    assert "INV-001" in result["extracted_text"]

    # Verify that the file was saved.
    saved_files = list(
        (tmp_path / "test_invoices").glob("*.pdf")
    )

    assert len(saved_files) == 1


def test_invalid_pdf_upload(monkeypatch, tmp_path):
    """Reject a file that is not a valid PDF."""

    configure_test_settings(monkeypatch, tmp_path)

    response = client.post(
        "/api/v1/invoices/upload",
        files={
            "file": (
                "fake.pdf",
                b"This is not a PDF",
                "application/pdf",
            )
        },
    )

    assert response.status_code == 400


def test_oversized_invoice_upload(monkeypatch, tmp_path):
    """Reject files exceeding the upload size limit."""

    configure_test_settings(
        monkeypatch,
        tmp_path,
        max_size=10,
    )

    pdf_data = create_test_pdf()

    response = client.post(
        "/api/v1/invoices/upload",
        files={
            "file": (
                "large_invoice.pdf",
                pdf_data,
                "application/pdf",
            )
        },
    )

    assert response.status_code == 413


def test_pdf_without_text(monkeypatch, tmp_path):
    """Reject PDFs requiring OCR."""

    configure_test_settings(monkeypatch, tmp_path)

    # Create a valid PDF containing no selectable text.
    pdf_data = create_test_pdf("")

    response = client.post(
        "/api/v1/invoices/upload",
        files={
            "file": (
                "scanned_invoice.pdf",
                pdf_data,
                "application/pdf",
            )
        },
    )

    assert response.status_code == 422

    # The failed document should be removed.
    saved_files = list(
        (tmp_path / "test_invoices").glob("*.pdf")
    )

    assert len(saved_files) == 0
