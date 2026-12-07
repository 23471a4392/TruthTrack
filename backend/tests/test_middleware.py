def test_request_context_and_security_headers_attached(client):
    res = client.get("/health")
    assert res.status_code == 200
    assert res.headers.get("X-Request-ID")
    assert float(res.headers.get("X-Process-Time-Ms", "-1")) >= 0
    assert res.headers.get("X-Content-Type-Options") == "nosniff"
    assert res.headers.get("X-Frame-Options") == "DENY"
    assert res.headers.get("Referrer-Policy") == "strict-origin-when-cross-origin"
