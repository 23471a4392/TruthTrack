from __future__ import annotations

from typing import List


def sanitize_cors_origins(raw_origins: str, allow_credentials: bool = True) -> List[str]:
    """Normalize CORS origin list and prevent unsafe wildcard '*' when credentials are enabled."""
    origins = [o.strip().rstrip("/") for o in (raw_origins or "").split(",") if o.strip()]
    if allow_credentials and "*" in origins:
        raise ValueError("Wildcard '*' CORS origin cannot be used when allow_credentials is True.")
    return list(dict.fromkeys(origins))
