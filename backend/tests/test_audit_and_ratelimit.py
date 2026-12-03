import pytest
from fastapi import HTTPException

from app.core.security import SlidingWindowRateLimiter


def test_rate_limiter_returns_remaining_and_retry_after_header():
    limiter = SlidingWindowRateLimiter()
    assert limiter.check("test-client", limit=2, window_seconds=60) == 1
    assert limiter.check("test-client", limit=2, window_seconds=60) == 0
    with pytest.raises(HTTPException) as exc_info:
        limiter.check("test-client", limit=2, window_seconds=60)
    assert exc_info.value.status_code == 429
    assert "Retry-After" in (exc_info.value.headers or {})


def test_audit_logs_endpoint_enforces_auth_and_user_isolation(client):
    assert client.get("/api/v1/audit-logs").status_code == 401

    reg_a = client.post(
        "/api/v1/auth/register",
        json={
            "email": "audita@example.org",
            "username": "audit_a",
            "password": "SecurePass123!",
        },
    )
    assert reg_a.status_code == 201
    headers_a = {"Authorization": f"Bearer {reg_a.json()['access_token']}"}

    reg_b = client.post(
        "/api/v1/auth/register",
        json={
            "email": "auditb@example.org",
            "username": "audit_b",
            "password": "SecurePass123!",
        },
    )
    assert reg_b.status_code == 201
    headers_b = {"Authorization": f"Bearer {reg_b.json()['access_token']}"}

    client.post(
        "/api/v1/claims/verify-single",
        headers=headers_a,
        json={"claim_text": "India has the world's largest population."},
    )

    logs_a = client.get("/api/v1/audit-logs?action=article_analyzed", headers=headers_a)
    assert logs_a.status_code == 200
    assert logs_a.json()["total"] == 1

    logs_b = client.get("/api/v1/audit-logs?action=article_analyzed", headers=headers_b)
    assert logs_b.status_code == 200
    assert logs_b.json()["total"] == 0
