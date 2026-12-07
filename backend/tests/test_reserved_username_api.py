def test_register_blocks_reserved_system_usernames(client):
    res = client.post(
        "/api/v1/auth/register",
        json={"email": "admin_try@example.org", "username": "admin", "password": "SecurePass123!"},
    )
    assert res.status_code == 422
    assert "reserved" in res.json()["detail"].lower()
