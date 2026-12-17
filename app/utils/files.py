"""Validate uploads before storage."""

from pathlib import Path

from app.config import MAX_FILE
from app.services.errors import field, require

MAGIC = {
    ".pdf": b"%PDF-",
    ".jpg": b"\xff\xd8\xff",
    ".jpeg": b"\xff\xd8\xff",
    ".png": b"\x89PNG\r\n\x1a\n",
}


def evidence(name: str, data: bytes) -> str:
    """Return the display name only after extension, size and signature checks."""
    name = field(name, "Evidence file").replace("\\", "/").split("/")[-1]
    require(len(data) <= MAX_FILE, "Evidence must be 5 MB or smaller.")
    signature = MAGIC.get(Path(name).suffix.lower())
    require(
        signature and data.startswith(signature),
        "Upload a genuine PDF, JPG or PNG file.",
    )
    return name
