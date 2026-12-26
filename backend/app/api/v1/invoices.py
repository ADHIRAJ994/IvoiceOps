
"""Invoice upload API endpoints."""

from pathlib import Path

from fastapi import APIRouter, File, HTTPException, UploadFile, status

from app.core.config import get_settings
from app.schemas.invoice import InvoiceUploadResponse

from app.services.file_storage import (
    save_pdf_upload,
    InvalidPDFError,
    FileTooLargeError,
    EmptyFileError,
)

from app.services.document_parser import (
    extract_text_from_pdf,
    PDFExtractionError,
)


# Create invoice router.
router = APIRouter(prefix="/invoices", tags=["Invoices"])


@router.post(
    "/upload",
    response_model=InvoiceUploadResponse,
    status_code=status.HTTP_201_CREATED,
)
async def upload_invoice(file: UploadFile = File(...)):
    """
    Upload an invoice PDF and extract its text.
    """

    settings = get_settings()

    stored_path: Path | None = None

    try:
        # Step 1: Validate and save the uploaded PDF.
        stored_path = await save_pdf_upload(
            upload=file,
            upload_dir=settings.upload_dir,
            max_size_bytes=settings.max_upload_size_bytes,
        )

        # Step 2: Extract text from the saved PDF.
        extracted_data = extract_text_from_pdf(stored_path)

        # Step 3: Return the extracted information.
        return InvoiceUploadResponse(
            invoice_id=stored_path.stem,
            original_filename=file.filename or "invoice.pdf",
            status="text_extracted",
            page_count=extracted_data["page_count"],
            extracted_text=extracted_data["text"],
            pages=extracted_data["pages"],
        )

    except FileTooLargeError as exc:
        raise HTTPException(
            status_code=413,
            detail=str(exc),
        ) from exc

    except (InvalidPDFError, EmptyFileError) as exc:
        raise HTTPException(
            status_code=400,
            detail=str(exc),
        ) from exc

    except PDFExtractionError as exc:

        # Remove an uploaded document if extraction fails.
        if stored_path is not None:
            stored_path.unlink(missing_ok=True)

        raise HTTPException(
            status_code=422,
            detail=str(exc),
        ) from exc

    finally:
        # Always close the uploaded file.
        await file.close()
