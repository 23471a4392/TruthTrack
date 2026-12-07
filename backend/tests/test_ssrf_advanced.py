import pytest
from app.core.security import SSRFError, validate_safe_url


@pytest.mark.parametrize(
    "unsafe_url",
    [
        "http://[::1]/admin",
        "http://[fe80::1]/meta",
        "http://[fc00::1]/internal",
        "http://0.0.0.0:8000/",
        "http://user:pass@example.com/article",
        "http://metadata.google.internal/computeMetadata/v1/",
        "https://printer.local/status",
    ],
)
def test_ssrf_blocks_ipv6_credentials_and_internal_domains(unsafe_url):
    with pytest.raises(SSRFError):
        validate_safe_url(unsafe_url, resolve_dns=False)
