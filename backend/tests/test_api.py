import pymupdf
import pytest

from app.core.security import SSRFError, validate_safe_url
from app.services.article_extraction.extractor import extract_from_html
from app.services.claim_extraction.extractor import extract_claims_from_text


def _register_and_headers(client, email: str, username: str, password: str = "SecurePass123!"):
    resp = client.post(
        "/api/v1/auth/register",
        json={
            "email": email,
            "username": username,
            "password": password,
            "full_name": f"Tester {username}",
            "organization": "QA Lab",
        },
    )
    assert resp.status_code == 201, resp.text
    token = resp.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}, resp.json()["user"]


def test_health_and_platform_stats(client):
    res = client.get("/health")
    assert res.status_code == 200
    assert res.json()["status"] == "ok"

    stats = client.get("/api/v1/stats/platform")
    assert stats.status_code == 200
    body = stats.json()
    assert body["total_articles_analyzed"] >= 4
    assert body["total_claims_checked"] >= 6
    assert body["demo_mode"] is True


def test_auth_register_login_validation_and_settings(client):
    # Weak password rejected
    weak = client.post(
        "/api/v1/auth/register",
        json={"email": "weak@example.com", "username": "weakuser", "password": "123"},
    )
    assert weak.status_code == 422

    headers, user = _register_and_headers(client, "alice@example.org", "alice_qa")
    assert user["email"] == "alice@example.org"

    # Duplicate rejected
    dup = client.post(
        "/api/v1/auth/register",
        json={"email": "alice@example.org", "username": "alice_qa", "password": "SecurePass123!"},
    )
    assert dup.status_code == 409

    # Wrong password rejected
    bad_login = client.post(
        "/api/v1/auth/login",
        json={"email_or_username": "alice_qa", "password": "WrongPassword1!"},
    )
    assert bad_login.status_code == 401

    # Valid login
    good_login = client.post(
        "/api/v1/auth/login",
        json={"email_or_username": "alice_qa", "password": "SecurePass123!"},
    )
    assert good_login.status_code == 200

    # Protected route requires token
    assert client.get("/api/v1/dashboard").status_code == 401

    # Profile & settings update persist
    prof_res = client.put(
        "/api/v1/auth/profile",
        headers=headers,
        json={"full_name": "Alice Updated", "bio": "Investigative journalist"},
    )
    assert prof_res.status_code == 200
    assert prof_res.json()["profile"]["full_name"] == "Alice Updated"

    sett_res = client.put(
        "/api/v1/auth/settings",
        headers=headers,
        json={"theme": "dark", "weekly_digest": True},
    )
    assert sett_res.status_code == 200
    assert sett_res.json()["settings"]["theme"] == "dark"
    assert sett_res.json()["settings"]["weekly_digest"] is True


@pytest.mark.parametrize(
    "bad_url",
    [
        "http://localhost:8000/admin",
        "http://127.0.0.1/secret",
        "http://169.254.169.254/latest/meta-data/",
        "http://10.0.0.5/internal",
        "http://192.168.1.1/",
        "file:///etc/passwd",
        "ftp://example.com/file",
    ],
)
def test_ssrf_url_blocking(client, bad_url):
    with pytest.raises(SSRFError):
        validate_safe_url(bad_url, resolve_dns=False)

    res = client.post("/api/v1/articles/analyze-url", json={"url": bad_url})
    assert res.status_code == 422
    assert "Blocked unsafe URL" in res.json()["detail"]


def test_html_extraction_strips_nav_and_ads():
    html = """
    <html>
      <head><title>Global Heat Record</title><meta name="author" content="Jane Reporter"/></head>
      <body>
        <nav>Home | Politics | Subscribe Now</nav>
        <div class="advertisement">Buy cheap products!</div>
        <article>
          <h1>2024 Sets Warmest Global Record</h1>
          <p>The World Meteorological Organization confirmed 2024 as the warmest year on record at 1.55 degrees Celsius above pre-industrial levels.</p>
          <p>Scientists tracked ocean heat content and surface stations across 190 countries throughout the year.</p>
        </article>
        <footer>Copyright 2025 News Corp</footer>
      </body>
    </html>
    """
    extracted = extract_from_html(html, "https://reuters.com/climate-2024")
    assert extracted.author == "Jane Reporter"
    assert extracted.domain == "reuters.com"
    assert "Subscribe Now" not in extracted.cleaned_text
    assert "Buy cheap products" not in extracted.cleaned_text
    assert "World Meteorological Organization" in extracted.cleaned_text


def test_claim_extraction_deduplication_and_opinion_filtering():
    text = (
        "I think this policy is probably the best idea ever proposed by anyone. "
        "India has the world's largest population with over 1.425 billion residents according to UN estimates. "
        "India has the world's largest population with over 1.425 billion residents according to United Nations estimates. "
        "Global annual renewable capacity additions increased by almost 50% to 510 gigawatts in 2023."
    )
    claims = extract_claims_from_text(text)
    assert len(claims) == 2
    assert all("best idea ever" not in c.original_text for c in claims)
    assert any(c.has_statistics for c in claims)


def test_text_analysis_claim_crud_verification_and_reports(client):
    headers, _ = _register_and_headers(client, "bob@example.org", "bob_qa")

    res = client.post(
        "/api/v1/articles/analyze-text",
        headers=headers,
        json={
            "title": "Population & Vaccine Myth Check",
            "author": "Bob Journalist",
            "source_name": "independentpress.org",
            "published_at": "2025-02-01",
            "text": (
                "India has the world's largest population with over 1.4 billion residents according to UN estimates. "
                "Childhood vaccines including MMR cause autism in young children according to viral posts. "
                "Local town council budget reached 48.2 million euros in obscure municipal district Zorgon."
            ),
            "auto_verify": True,
        },
    )
    assert res.status_code == 201, res.text
    article = res.json()
    article_id = article["id"]
    assert len(article["claims"]) == 3
    assert article["credibility"]["overall_score"] > 0

    verdicts = {c["verification_result"]["verdict"] for c in article["claims"]}
    assert "TRUE" in verdicts or "MOSTLY TRUE" in verdicts
    assert "FALSE" in verdicts
    assert "INSUFFICIENT EVIDENCE" in verdicts

    # Manual claim add & edit
    add_res = client.post(
        f"/api/v1/articles/{article_id}/claims",
        headers=headers,
        json={
            "original_text": "Global adult literacy stands near 87% according to UNESCO.",
            "category": "Education",
            "importance": "high",
        },
    )
    assert add_res.status_code == 201
    new_claim_id = add_res.json()["id"]

    verify_res = client.post(f"/api/v1/articles/{article_id}/verify", headers=headers)
    assert verify_res.status_code == 200
    assert any(c["id"] == new_claim_id and c["verification_status"] == "verified" for c in verify_res.json()["claims"])

    # Follow-up Q&A
    fu_res = client.post(
        f"/api/v1/claims/{new_claim_id}/followup",
        headers=headers,
        json={"question": "Why did this receive that verdict and what sources support it?"},
    )
    assert fu_res.status_code == 200
    assert len(fu_res.json()["referenced_sources"]) >= 1

    # JSON & PDF report download
    json_rep = client.get(f"/api/v1/articles/{article_id}/report/json", headers=headers)
    assert json_rep.status_code == 200
    assert json_rep.json()["article"]["id"] == article_id

    pdf_rep = client.get(f"/api/v1/articles/{article_id}/report/pdf", headers=headers)
    assert pdf_rep.status_code == 200
    assert pdf_rep.headers["content-type"] == "application/pdf"
    assert pdf_rep.content.startswith(b"%PDF")


def test_pdf_and_txt_upload_validation(client):
    headers, _ = _register_and_headers(client, "carol@example.org", "carol_qa")

    # Reject disallowed file extension
    bad_ext = client.post(
        "/api/v1/articles/upload",
        headers=headers,
        files={"file": ("malware.exe", b"MZ...", "application/octet-stream")},
    )
    assert bad_ext.status_code == 400

    # Reject spoofed PDF header
    fake_pdf = client.post(
        "/api/v1/articles/upload",
        headers=headers,
        files={"file": ("fake.pdf", b"not actually a pdf", "application/pdf")},
    )
    assert fake_pdf.status_code == 400

    # Generate valid in-memory PDF via PyMuPDF
    doc = pymupdf.open()
    page = doc.new_page()
    page.insert_text(
        (72, 72),
        "NASA Analysis Confirms Warmest Record.\n"
        "Global average surface temperatures in 2023 made it the warmest year since 1880 according to NASA.",
    )
    pdf_bytes = doc.tobytes()
    doc.close()

    ok_pdf = client.post(
        "/api/v1/articles/upload",
        headers=headers,
        files={"file": ("climate_brief.pdf", pdf_bytes, "application/pdf")},
        data={"auto_verify": "true"},
    )
    assert ok_pdf.status_code == 201, ok_pdf.text
    assert ok_pdf.json()["input_type"] == "pdf"
    assert len(ok_pdf.json()["claims"]) >= 1


def test_single_claim_checker_history_and_user_data_isolation(client):
    headers_a, _ = _register_and_headers(client, "usera@example.org", "user_a")
    headers_b, _ = _register_and_headers(client, "userb@example.org", "user_b")

    claim_res = client.post(
        "/api/v1/claims/verify-single",
        headers=headers_a,
        json={"claim_text": "India has the world's largest population."},
    )
    assert claim_res.status_code == 201
    art_id = claim_res.json()["id"]
    verdict = claim_res.json()["claims"][0]["verification_result"]["verdict"]
    assert verdict in ("TRUE", "MOSTLY TRUE")

    # Dashboard reflects real DB stats for User A
    dash_a = client.get("/api/v1/dashboard", headers=headers_a).json()
    assert dash_a["total_articles"] == 1
    assert dash_a["total_claims"] >= 1

    # User B cannot access User A's private article
    assert client.get(f"/api/v1/articles/{art_id}", headers=headers_b).status_code == 403
    assert client.delete(f"/api/v1/articles/{art_id}/claims/nonexistent", headers=headers_b).status_code == 403

    # History search & delete for User A
    hist = client.get("/api/v1/history?q=India", headers=headers_a).json()
    assert hist["total"] == 1
    hist_id = hist["items"][0]["id"]

    # User B cannot delete User A's history
    assert client.delete(f"/api/v1/history/{hist_id}", headers=headers_b).status_code == 404

    del_res = client.delete(f"/api/v1/history/{hist_id}", headers=headers_a)
    assert del_res.status_code == 200
    assert client.get("/api/v1/history", headers=headers_a).json()["total"] == 0


def test_demo_login_txt_upload_bulk_delete_and_account_lifecycle(client):
    demo = client.post(
        "/api/v1/auth/login",
        json={"email_or_username": "demo@truthtrack.local", "password": "TruthTrack2026!"},
    )
    assert demo.status_code == 200
    assert demo.json()["user"]["username"] == "demo_analyst"

    headers, _ = _register_and_headers(client, "dave@example.org", "dave_qa")

    # TXT upload
    txt_bytes = (
        b"Global Economic Outlook.\n"
        b"The International Monetary Fund projects global economic growth to hold steady at 3.2 percent in 2024.\n"
        b"Earth is flat according to an unverified online post."
    )
    up_txt = client.post(
        "/api/v1/articles/upload",
        headers=headers,
        files={"file": ("outlook.txt", txt_bytes, "text/plain")},
        data={"auto_verify": "true"},
    )
    assert up_txt.status_code == 201
    art_id = up_txt.json()["id"]
    first_claim_id = up_txt.json()["claims"][0]["id"]

    # Edit and delete a claim
    upd = client.put(
        f"/api/v1/articles/{art_id}/claims/{first_claim_id}",
        headers=headers,
        json={"simplified_claim": "IMF projects 3.2 percent global economic growth in 2024.", "importance": "high"},
    )
    assert upd.status_code == 200
    assert upd.json()["is_user_edited"] is True

    # Create a second analysis for bulk-delete test
    second = client.post(
        "/api/v1/claims/verify-single",
        headers=headers,
        json={"claim_text": "Global adult literacy stands near 87% according to UNESCO."},
    )
    assert second.status_code == 201

    hist_list = client.get("/api/v1/history?sort=oldest", headers=headers).json()
    assert hist_list["total"] == 2
    ids = [item["id"] for item in hist_list["items"]]
    bulk = client.post("/api/v1/history/bulk-delete", headers=headers, json={"ids": ids})
    assert bulk.status_code == 200
    assert bulk.json()["deleted_count"] == 2

    # Change password & export & delete account
    pw = client.put(
        "/api/v1/auth/password",
        headers=headers,
        json={"current_password": "SecurePass123!", "new_password": "NewSecurePass456!"},
    )
    assert pw.status_code == 200

    export = client.get("/api/v1/auth/export", headers=headers)
    assert export.status_code == 200
    assert export.json()["account"]["username"] == "dave_qa"

    del_acc = client.delete("/api/v1/auth/account", headers=headers)
    assert del_acc.status_code == 200
    assert client.get("/api/v1/auth/me", headers=headers).status_code == 401

