def test_history_csv_export_enforces_auth_and_isolation(client):
    assert client.get("/api/v1/history/export/csv").status_code == 401

    reg = client.post(
        "/api/v1/auth/register",
        json={"email": "histcsv@example.org", "username": "hist_csv", "password": "SecurePass123!"},
    )
    assert reg.status_code == 201
    headers = {"Authorization": f"Bearer {reg.json()['access_token']}"}

    client.post(
        "/api/v1/claims/verify-single",
        headers=headers,
        json={"claim_text": "India has the world's largest population."},
    )

    res = client.get("/api/v1/history/export/csv", headers=headers)
    assert res.status_code == 200
    assert res.headers["content-type"].startswith("text/csv")
    assert "History ID,Article ID,Title,Category,Overall Verdict" in res.text
    assert "India" in res.text
