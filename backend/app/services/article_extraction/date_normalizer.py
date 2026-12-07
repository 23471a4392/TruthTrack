from __future__ import annotations

from datetime import datetime
from email.utils import parsedate_to_datetime
from typing import Optional

DATE_FORMATS = (
    "%Y-%m-%d",
    "%Y/%m/%d",
    "%B %d, %Y",
    "%b %d, %Y",
    "%d %B %Y",
    "%d %b %Y",
    "%m/%d/%Y",
)


def normalize_pub_date(raw_date: Optional[str]) -> Optional[str]:
    """Normalize common ISO, RFC-2822, and editorial date strings to YYYY-MM-DD."""
    if not raw_date or not raw_date.strip():
        return None
    text = raw_date.strip()

    # Try ISO prefix first
    try:
        dt = datetime.fromisoformat(text.replace("Z", "+00:00"))
        return dt.date().isoformat()
    except ValueError:
        pass

    # Try RFC-2822 (e.g. 'Mon, 15 Jan 2024 10:00:00 GMT')
    try:
        dt = parsedate_to_datetime(text)
        if dt is not None:
            return dt.date().isoformat()
    except (TypeError, ValueError):
        pass

    for fmt in DATE_FORMATS:
        try:
            return datetime.strptime(text, fmt).date().isoformat()
        except ValueError:
            continue
    return None
