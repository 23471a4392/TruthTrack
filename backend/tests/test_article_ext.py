def test_article_status_credibility_evidence_and_priority_patch(client):
    reg = client.post(
        "/api/v1/auth/register",
        json={"email": "artext@example.org", "username": "art_ext", "password": "SecurePass123!"},
    )
    assert reg.status_code == 201
    headers = {"Authorization": f"Bearer {reg.json()['access_token']}"}

    art = client.post(
        "/api/v1/articles/analyze-text",
        headers=headers,
        json={
            "title": "Article Ext Brief",
            "text": "India has the world's largest population with over 1.4 billion residents according to UN estimates.",
            "auto_verify": True,
        },
    ).json()
    aid = art["id"]
    cid = art["claims"][0]["id"]

    st = client.get(f"/api/v1/articles/{aid}/status", headers=headers)
    assert st.status_code == 200
    assert st.json()["claims_verified"] >= 1

    cred = client.get(f"/api/v1/articles/{aid}/credibility", headers=headers)
    assert cred.status_code == 200
    assert cred.json()["overall_score"] > 0

    ev = client.get(f"/api/v1/articles/{aid}/evidence?stance=supporting", headers=headers)
    assert ev.status_code == 200
    assert ev.json()["total"] >= 1

    patch = client.patch(f"/api/v1/articles/{aid}/claims/{cid}/priority", headers=headers, json={"importance": "low"})
    assert patch.status_code == 200
    assert patch.json()["importance"] == "low"
