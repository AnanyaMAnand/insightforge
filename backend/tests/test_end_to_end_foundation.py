from io import BytesIO
from uuid import uuid4

from fastapi.testclient import TestClient

from app.main import app
from app.database import init_db
from app.services.rag_service import semantic_chunks
from app.database import SessionLocal
from app.models.report_artifact import ReportArtifact
from app.services.auth_service import verify_password
from app.services.report_service import ReportService
from app.config import settings
import hashlib


client = TestClient(app)


def test_auth_register_login_and_me():
    init_db()
    email = "build-check@example.com"
    register = client.post("/api/v1/auth/register", json={
        "name": "Build Check",
        "email": email,
        "password": "strong-password",
    })
    assert register.status_code in (200, 409)

    login = client.post("/api/v1/auth/login", json={
        "email": email,
        "password": "strong-password",
    })
    assert login.status_code == 200
    token = client.cookies.get("insightforge_session")

    assert token
    assert "HttpOnly" in login.headers.get("set-cookie", "")
    assert "access_token" not in login.json()
    me = client.get(
        "/api/v1/auth/me",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert me.status_code == 200
    assert me.json()["email"] == email
    logout = client.post("/api/v1/auth/logout")
    assert logout.status_code == 200
    assert client.get("/api/v1/auth/me").status_code == 401


def test_semantic_chunks_are_bounded():
    text = "InsightForge analyzes data. " * 100
    chunks = semantic_chunks(text, chunk_size=300, overlap=30)
    assert len(chunks) > 1
    assert all(0 < len(chunk) <= 300 for chunk in chunks)


def test_legacy_password_hashes_remain_valid():
    digest = hashlib.pbkdf2_hmac(
        "sha256", b"legacy-password", b"legacy-salt", 200_000
    ).hex()
    encoded = f"pbkdf2_sha256$legacy-salt${digest}"
    assert verify_password("legacy-password", encoded)
    assert not verify_password("wrong-password", encoded)


def test_csv_exports_neutralize_spreadsheet_formulas():
    assert ReportService._safe_csv_text("=1+1") == "'=1+1"
    assert ReportService._safe_csv_text("  @SUM(A1:A2)") == "'  @SUM(A1:A2)"
    assert ReportService._safe_csv_text("ordinary text") == "ordinary text"


def _register(test_client: TestClient) -> str:
    email = f"{uuid4().hex}@example.com"
    response = test_client.post("/api/v1/auth/register", json={
        "name": "Tenant Check",
        "email": email,
        "password": "a-strong-password",
    })
    assert response.status_code == 200
    return email


def test_data_routes_require_authentication():
    with TestClient(app) as anonymous:
        response = anonymous.get("/api/v1/datasets")
        legacy_response = anonymous.get("/api/datasets")
        assert response.status_code == 401
        assert legacy_response.status_code == 401


def test_unsafe_requests_reject_untrusted_browser_origins():
    with TestClient(app) as anonymous:
        response = anonymous.post(
            "/api/v1/auth/register",
            headers={"Origin": "https://attacker.example"},
            json={
                "name": "Origin Check",
                "email": f"{uuid4().hex}@example.com",
                "password": "a-strong-password",
            },
        )
        assert response.status_code == 403


def test_dataset_document_and_report_access_are_tenant_isolated(tmp_path):
    with TestClient(app) as owner, TestClient(app) as other_user:
        _register(owner)
        upload = owner.post(
            "/api/v1/upload",
            files={"file": ("tenant.csv", BytesIO(b"category,value\nalpha,10\n"), "text/csv")},
        )
        assert upload.status_code == 200
        dataset_id = upload.json()["dataset"]["id"]

        document = owner.post(
            f"/api/v1/datasets/{dataset_id}/documents",
            files={"file": ("private.txt", BytesIO(b"confidentialword for tenant one"), "text/plain")},
        )
        assert document.status_code == 200
        assert document.json()["chunk_count"] == 1
        owner_search = owner.get(
            f"/api/v1/datasets/{dataset_id}/documents/search",
            params={"q": "confidentialword"},
        )
        assert owner_search.status_code == 200
        assert owner_search.json()["results"][0]["text"] == "confidentialword for tenant one"

        _register(other_user)
        denied_dataset = other_user.get(f"/api/v1/datasets/{dataset_id}")
        denied_search = other_user.get(
            f"/api/v1/datasets/{dataset_id}/documents/search",
            params={"q": "confidentialword"},
        )
        assert denied_dataset.status_code == 404
        assert denied_search.status_code == 404

        owner_id = owner.get("/api/v1/auth/me").json()["id"]
        report_id = str(uuid4())
        report_path = tmp_path / "private.csv"
        report_path.write_text("private", encoding="utf-8")
        db = SessionLocal()
        try:
            db.add(ReportArtifact(
                id=report_id,
                dataset_id=dataset_id,
                owner_id=owner_id,
                format="csv",
                stored_path=str(report_path),
            ))
            db.commit()
        finally:
            db.close()
        denied_report = other_user.get(
            f"/api/v1/reports/{report_id}/download?format=csv"
        )
        assert denied_report.status_code == 404

        owner.delete(f"/api/v1/datasets/{dataset_id}")


def test_async_analysis_is_queued_and_status_is_pollable(monkeypatch):
    from app.worker import run_analysis

    monkeypatch.setattr(settings, "ASYNC_ANALYSIS", True)
    queued_analysis_ids = []
    monkeypatch.setattr(run_analysis, "delay", queued_analysis_ids.append)

    with TestClient(app) as authenticated:
        _register(authenticated)
        upload = authenticated.post(
            "/api/v1/upload",
            files={"file": ("queued.csv", BytesIO(b"category,value\nalpha,10\n"), "text/csv")},
        )
        assert upload.status_code == 200
        dataset_id = upload.json()["dataset"]["id"]

        queued = authenticated.post(f"/api/v1/datasets/{dataset_id}/analyze")
        assert queued.status_code == 200
        assert queued.json()["status"] == "pending"
        assert queued_analysis_ids == [queued.json()["analysis_id"]]

        status = authenticated.get(f"/api/v1/datasets/{dataset_id}/status")
        assert status.status_code == 200
        assert status.json()["analysis_id"] == queued.json()["analysis_id"]
        assert status.json()["status"] == "pending"

        authenticated.delete(f"/api/v1/datasets/{dataset_id}")
