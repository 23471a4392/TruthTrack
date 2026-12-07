import pytest
from app.core.cors_policy import sanitize_cors_origins


def test_sanitize_cors_origins_normalizes_and_blocks_wildcard_with_credentials():
    assert sanitize_cors_origins("http://localhost:5173/, http://127.0.0.1:5173") == [
        "http://localhost:5173",
        "http://127.0.0.1:5173",
    ]
    with pytest.raises(ValueError):
        sanitize_cors_origins("*", allow_credentials=True)
