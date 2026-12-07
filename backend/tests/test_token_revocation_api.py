def test_logout_revokes_jwt_immediately(client):
    reg = client.post(
        "/api/v1/auth/register",
        json={"email": "revoke@example.org", "username": "revoke_user", "password": "SecurePass123!"},
    )
    assert reg.status_code == 201
    headers = {"Authorization": f"Bearer {reg.json()['access_token']}"}

    assert client.get("/api/v1/auth/me", headers=headers).status_code == 200
    assert client.post("/api/v1/auth/logout", headers=headers).status_code == 200
    assert client.get("/api/v1/auth/me", headers=headers).status_code == 401
