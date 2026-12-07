from __future__ import annotations

import threading
import time
from typing import Dict


class TokenBlacklist:
    """Thread-safe in-memory JWT revocation registry keyed by token jti."""

    def __init__(self) -> None:
        self._revoked: Dict[str, float] = {}
        self._lock = threading.Lock()

    def revoke(self, jti: str, exp_timestamp: float) -> None:
        if not jti:
            return
        with self._lock:
            self._prune_locked()
            self._revoked[jti] = exp_timestamp

    def is_revoked(self, jti: str) -> bool:
        if not jti:
            return False
        with self._lock:
            self._prune_locked()
            return jti in self._revoked

    def _prune_locked(self) -> None:
        now = time.time()
        expired = [k for k, exp in self._revoked.items() if exp <= now]
        for k in expired:
            del self._revoked[k]


token_blacklist = TokenBlacklist()
