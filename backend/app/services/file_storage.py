
"""Handles safe storage of uploaded invoice PDFs."""

from pathlib import Path
from uuid import uuid4

from fastapi import UploadFile


class InvalidPDFError(Exception):
    """Raised when an uploaded file is not a valid PDF."""


class FileTooLargeError(Exception):
    """Raised when an uploaded file exceeds the size limit."""


class EmptyFileError(Exception):
    """Raised when the uploaded file is empty."""


async def save_pdf_upload(
    upload: UploadFile,
    upload_dir: Path,
    max_size_bytes: int,
) -> Path:
    """
    Validate and save an uploaded PDF file.

    Returns the generated storage path.
    """

    # Check the original file extension.
    filename = Path(upload.filename or "").suffix.lower()

    if filename != ".pdf":
        raise InvalidPDFError("Only PDF files are allowed.")

    # Read file in chunks to enforce the size limit.
    contents = bytearray()

    while True:
        chunk = await upload.read(1024 * 1024)

        if not chunk:
            break

        contents.extend(chunk)

        if len(contents) > max_size_bytes:
            raise FileTooLargeError(
                "Invoice exceeds the maximum allowed size of 10 MB."
            )

    # Reject empty files.
    if not contents:
        raise EmptyFileError("Uploaded file is empty.")

    # Verify the PDF file signature.
    if not contents.startswith(b"%PDF-"):
        raise InvalidPDFError("Uploaded file is not a valid PDF.")

    # Generate a unique filename.
    # Never trust the user's original filename for storage.
    stored_filename = f"{uuid4().hex}.pdf"

    # Ensure the storage directory exists.
    upload_dir.mkdir(parents=True, exist_ok=True)

    # Construct the final storage path.
    file_path = upload_dir / stored_filename

    # Save the uploaded document.
    file_path.write_bytes(contents)

    return file_path
