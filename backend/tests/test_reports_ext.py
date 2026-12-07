def test_csv_markdown_history_exports_and_saved_reports(client):
    reg = client.post(
        "/api/v1/auth/register",
        json={"email": "repext@example.org", "username": "rep_ext", "password": "SecurePass123!"},
    )
    assert reg.status_code == 201
    headers = {"Authorization": f"Bearer {reg.json()['access_token']}"}

    art = client.post(
        "/api/v1/articles/analyze-text",
        headers=headers,
        json={
            "title": "Export Test Brief",
            "text": "India has the world's largest population with over 1.4 billion residents according to UN estimates.",
            "auto_verify": True,
        },
    ).json()
    aid = art["id"]

    csv_res = client.get(f"/api/v1/articles/{aid}/report/csv", headers=headers)
    assert csv_res.status_code == 200
    assert "Claim Code,Category,Importance" in csv_res.text

    md_res = client.get(f"/api/v1/articles/{aid}/report/markdown", headers=headers)
    assert md_res.status_code == 200
    assert "# TruthTrack Fact-Check Dossier:" in md_res.text

    hist_csv = client.get("/api/v1/history/export/csv", headers=headers)
    assert hist_csv.status_code == 200
    assert "Export Test Brief" in hist_csv.text

    saved = client.get("/api/v1/reports/saved", headers=headers)
    assert saved.status_code == 200
    assert saved.json()["total"] == 2
