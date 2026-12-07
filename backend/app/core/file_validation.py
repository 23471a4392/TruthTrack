from __future__ import annotations

import os
import re

ALLOWED_EXTENSIONS = {".pdf", ".txt"}


def sanitize_filename(raw_name: str) -> str:
    """Strip directory traversal components, null bytes, and unsafe characters from uploaded filenames."""
    cleaned = (raw_name or "document.txt").replace("\x00", "")
    base = os.path.basename(cleaned.replace("\\", "/"))
    safe = re.sub(r"[^a-zA-Z0-9._-]", "_", base).lstrip(".")
    return safe[:180] or "document.txt"


def is_allowed_upload_extension(filename: str) -> bool:
    safe = sanitize_filename(filename).lower()
    return any(safe.endswith(ext) for ext in ALLOWED_EXTENSIONS)
