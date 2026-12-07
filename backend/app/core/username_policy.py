from __future__ import annotations

import re

RESERVED_USERNAMES = {
    "admin", "administrator", "root", "system", "support",
    "security", "moderator", "staff", "truthtrack", "api", "null",
}


def validate_username_policy(username: str) -> str:
    norm = (username or "").strip().lower()
    if not re.match(r"^[a-z0-9_.-]{3,50}$", norm):
        raise ValueError("Username must be 3-50 characters using letters, numbers, '_', '.', or '-'.")
    if norm in RESERVED_USERNAMES:
        raise ValueError(f"Username '{norm}' is reserved and cannot be registered.")
    return norm
