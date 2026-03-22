from pathlib import Path
from uuid import uuid4

from fastapi import HTTPException, UploadFile, status

from app.core.config import settings

ALLOWED_EXTENSIONS = {".txt", ".md", ".pdf"}


def _sanitize_text(value: str) -> str:
    return value.replace("\x00", "").strip()


def _extract_text(content: bytes, extension: str) -> str:
    if extension in {".txt", ".md"}:
        return _sanitize_text(content.decode("utf-8", errors="ignore"))

    # PDFs are binary. We avoid storing raw decoded bytes with NUL characters and
    # fall back to a lightweight, safe text extraction from printable sequences.
    decoded = content.decode("latin-1", errors="ignore")
    printable_chunks = []
    current = []

    for char in decoded:
        if char == "\x00":
            continue
        if char.isprintable() and char not in "\x0b\x0c":
            current.append(char)
        else:
            if len(current) >= 4:
                printable_chunks.append("".join(current))
            current = []

    if len(current) >= 4:
        printable_chunks.append("".join(current))

    extracted = "\n".join(printable_chunks[:200])
    extracted = _sanitize_text(extracted)
    return extracted or "PDF uploaded successfully. Text extraction was limited for this file format."


async def save_upload(file: UploadFile, user_id: int) -> tuple[str, str]:
    extension = Path(file.filename or "").suffix.lower()
    if extension not in ALLOWED_EXTENSIONS:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Unsupported file type")

    content = await file.read()
    max_bytes = settings.max_upload_mb * 1024 * 1024
    if len(content) > max_bytes:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="File too large")

    settings.upload_path.mkdir(parents=True, exist_ok=True)
    filename = f"{user_id}_{uuid4().hex}{extension}"
    file_path = settings.upload_path / filename
    file_path.write_bytes(content)

    try:
        text = _extract_text(content, extension)
    except Exception as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Could not read uploaded file") from exc

    return str(file_path), text
