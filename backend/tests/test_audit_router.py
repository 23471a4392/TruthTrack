def test_audit_logs_export_and_session_info(client):
    assert client.get("/api/v1/audit-logs").status_code == 401
    assert client.get("/api/v1/auth/session-info").status_code == 401

    reg = client.post(
        "/api/v1/auth/register",
        json={"email": "audrouter@example.org", "username": "aud_router", "password": "SecurePass123!"},
    )
    assert reg.status_code == 201
    headers = {"Authorization": f"Bearer {reg.json()['access_token']}"}

    logs = client.get("/api/v1/audit-logs", headers=headers)
    assert logs.status_code == 200
    assert logs.json()["total"] >= 1

    csv_logs = client.get("/api/v1/audit-logs/export", headers=headers)
    assert csv_logs.status_code == 200
    assert "user_registered" in csv_logs.text

    sess = client.get("/api/v1/auth/session-info", headers=headers)
    assert sess.status_code == 200
    assert sess.json()["username"] == "aud_router"
