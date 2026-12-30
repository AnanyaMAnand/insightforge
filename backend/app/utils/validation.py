from pathlib import Path

from fastapi import HTTPException, UploadFile

from app.config import settings


ALLOWED_EXTENSIONS = {".xlsx", ".xlsm", ".xltx", ".xltm"}


def validate_excel_filename(filename: str) -> None:
    """Validate the uploaded workbook extension."""

    extension = Path(filename).suffix.lower()

    if extension not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=400,
            detail={
                "code": "INVALID_FILE_TYPE",
                "message": (
                    "Unsupported file type. "
                    "Please upload an Excel workbook."
                ),
            },
        )


def validate_upload_size(content_length: int | None) -> None:
    """Validate the declared request size when available."""

    if content_length is not None and content_length > settings.max_upload_size:
        raise HTTPException(
            status_code=413,
            detail={
                "code": "FILE_TOO_LARGE",
                "message": "The uploaded workbook exceeds the configured size limit.",
            },
        )


async def validate_upload(file: UploadFile) -> None:
    """Validate uploaded Excel file metadata."""

    if not file.filename:
        raise HTTPException(
            status_code=400,
            detail={
                "code": "MISSING_FILENAME",
                "message": "The uploaded file has no filename.",
            },
        )

    validate_excel_filename(file.filename)

    if file.size is not None:
        validate_upload_size(file.size)