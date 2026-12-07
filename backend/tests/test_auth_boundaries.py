from datetime import timedelta
from app.core.security import create_access_token


def test_auth_rejects_expired_tokens_and_invalid_avatar_uris(client):
    expired = create_access_token("nonexistent-id", expires_delta=timedelta(seconds=-10))
    assert client.get("/api/v1/auth/me", headers={"Authorization": f"Bearer {expired}"}).status_code == 401
    assert client.get("/api/v1/auth/me", headers={"Authorization": "Bearer not.a.jwt"}).status_code == 401

    reg = client.post(
        "/api/v1/auth/register",
        json={"email": "bound@example.org", "username": "bound_qa", "password": "SecurePass123!"},
    )
    headers = {"Authorization": f"Bearer {reg.json()['access_token']}"}
    bad_avatar = client.put("/api/v1/auth/profile", headers=headers, json={"avatar_url": "javascript:alert(1)"})
    assert bad_avatar.status_code == 400
