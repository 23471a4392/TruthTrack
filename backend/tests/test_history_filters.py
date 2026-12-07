from datetime import datetime, timezone


def test_history_filtering_by_category_verdict_and_dates(client):
    reg = client.post(
        "/api/v1/auth/register",
        json={"email": "hfilt@example.org", "username": "hist_filt", "password": "SecurePass123!"},
    )
    assert reg.status_code == 201
    headers = {"Authorization": f"Bearer {reg.json()['access_token']}"}

    client.post(
        "/api/v1/claims/verify-single",
        headers=headers,
        json={"claim_text": "Childhood vaccines including MMR cause autism in children."},
    )

    today = datetime.now(timezone.utc).date().isoformat()
    res = client.get(f"/api/v1/history?verdict=FALSE&date_from={today}&date_to={today}", headers=headers)
    assert res.status_code == 200
    assert res.json()["total"] == 1

    none_res = client.get("/api/v1/history?category=Sports&date_from=invalid-date", headers=headers)
    assert none_res.status_code == 200
    assert none_res.json()["total"] == 0
