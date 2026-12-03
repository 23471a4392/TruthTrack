def test_csv_report_export_contains_claims_and_verdicts(client):
    reg = client.post(
        "/api/v1/auth/register",
        json={
            "email": "csvtester@example.org",
            "username": "csv_tester",
            "password": "SecurePass123!",
            "full_name": "CSV Tester",
        },
    )
    assert reg.status_code == 201
    headers = {"Authorization": f"Bearer {reg.json()['access_token']}"}

    created = client.post(
        "/api/v1/articles/analyze-text",
        headers=headers,
        json={
            "title": "CSV Verification Brief",
            "text": (
                "India has the world's largest population with over 1.4 billion residents according to UN estimates. "
                "Childhood vaccines including MMR cause autism in children according to viral posts."
            ),
            "auto_verify": True,
        },
    )
    assert created.status_code == 201
    article_id = created.json()["id"]

    csv_res = client.get(f"/api/v1/articles/{article_id}/report/csv", headers=headers)
    assert csv_res.status_code == 200
    assert csv_res.headers["content-type"].startswith("text/csv")
    assert "attachment;" in csv_res.headers["content-disposition"]
    body = csv_res.text
    assert "Claim Code,Category,Importance,Simplified Claim,Verdict" in body
    assert "CLM-01" in body
