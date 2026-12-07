from __future__ import annotations

import html
import re


def escape_html_meta(value: str) -> str:
    """Escape HTML special characters in untrusted article metadata before rendering."""
    return html.escape((value or "").strip(), quote=True)


def strip_javascript_uris(url: str) -> str:
    """Neutralize javascript: or data: URIs when rendering external article links."""
    candidate = (url or "").strip()
    if re.match(r"^(?:javascript|vbscript|data):", candidate, re.IGNORECASE):
        return ""
    return candidate
