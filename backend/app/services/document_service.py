from pathlib import Path
from uuid import uuid4

from fastapi import UploadFile
from sqlalchemy.orm import Session

from backend.app.models.document import Document


# Directory where uploaded study materials will be stored.
UPLOAD_DIR = Path("data/uploads")
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)

# Accept only bounded, recognizable PDF/PPTX uploads.
ALLOWED_EXTENSIONS = {".pdf", ".pptx"}
MAX_UPLOAD_SIZE_BYTES = 25 * 1024 * 1024


def save_uploaded_file(file: UploadFile) -> tuple[str, str]:
    """Validate and store an uploaded PDF/PPTX under a generated filename."""
    raw_filename = file.filename or ""
    # Treat both slash styles as path separators; never retain a client path.
    original_filename = raw_filename.replace("\\", "/").rsplit("/", 1)[-1].strip()
    extension = Path(original_filename).suffix.lower()

    if extension not in ALLOWED_EXTENSIONS:
        raise ValueError(
            "Unsupported file type. Only PDF and PPTX files are allowed."
        )

    # Extension and client-provided MIME type are not sufficient validation.
    file.file.seek(0)
    signature = file.file.read(8)
    file.file.seek(0)

    if extension == ".pdf" and not signature.startswith(b"%PDF-"):
        raise ValueError("Uploaded file content does not match its .pdf extension.")
    if extension == ".pptx" and not signature.startswith(b"PK\\x03\\x04"):
        raise ValueError("Uploaded file content does not match its .pptx extension.")

    stored_filename = f"{uuid4().hex}{extension}"
    file_path = UPLOAD_DIR / stored_filename
    total_bytes = 0

    UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
    try:
        with file_path.open("wb") as buffer:
            while chunk := file.file.read(1024 * 1024):
                total_bytes += len(chunk)
                if total_bytes > MAX_UPLOAD_SIZE_BYTES:
                    raise ValueError(
                        f"Uploaded file exceeds the {MAX_UPLOAD_SIZE_BYTES}-byte limit."
                    )
                buffer.write(chunk)

        if total_bytes == 0:
            raise ValueError("Uploaded file is empty.")
    except Exception:
        file_path.unlink(missing_ok=True)
        raise

    return stored_filename, original_filename


def get_user_documents(
    db: Session,
    user_id: int
) -> list[Document]:
    """Return all documents belonging to a specific user, newest first."""
    return (
        db.query(Document)
        .filter(Document.user_id == user_id)
        .order_by(Document.uploaded_at.desc())
        .all()
    )


def get_user_document(
    db: Session,
    document_id: int,
    user_id: int
) -> Document | None:
    """Return a document only when it belongs to the specified user."""
    return (
        db.query(Document)
        .filter(
            Document.id == document_id,
            Document.user_id == user_id
        )
        .first()
    )


def delete_document(
    db: Session,
    document: Document
) -> None:
    """Delete a document record from PostgreSQL."""
    db.delete(document)
    db.commit()
