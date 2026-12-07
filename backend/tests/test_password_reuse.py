def test_password_change_rejects_reusing_current_password(client):
    reg = client.post(
        "/api/v1/auth/register",
        json={"email": "pwreuse@example.org", "username": "pw_reuse", "password": "SecurePass123!"},
    )
    assert reg.status_code == 201
    headers = {"Authorization": f"Bearer {reg.json()['access_token']}"}

    same = client.put(
        "/api/v1/auth/password",
        headers=headers,
        json={"current_password": "SecurePass123!", "new_password": "SecurePass123!"},
    )
    assert same.status_code == 400
    assert "different" in same.json()["detail"].lower()
