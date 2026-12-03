def test_patch_claim_priority_updates_importance_and_score(client):
    reg = client.post(
        "/api/v1/auth/register",
        json={"email": "triage@example.org", "username": "triage_user", "password": "SecurePass123!"},
    )
    assert reg.status_code == 201
    headers = {"Authorization": f"Bearer {reg.json()['access_token']}"}

    art = client.post(
        "/api/v1/articles/analyze-text",
        headers=headers,
        json={
            "title": "Priority Triage Test",
            "text": "India has the world's largest population with over 1.4 billion residents according to UN estimates.",
            "auto_verify": False,
        },
    ).json()

    claim_id = art["claims"][0]["id"]
    res = client.patch(
        f"/api/v1/articles/{art['id']}/claims/{claim_id}/priority",
        headers=headers,
        json={"importance": "low"},
    )
    assert res.status_code == 200
    assert res.json()["importance"] == "low"
    assert res.json()["importance_score"] == 0.4
    assert res.json()["is_user_edited"] is True
