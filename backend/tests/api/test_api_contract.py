from datetime import UTC, datetime
from types import SimpleNamespace
from uuid import uuid4

from fastapi.testclient import TestClient

from app.api.dependencies import get_current_user
from app.main import app


def _fake_user(role: str = "CUSTOMER") -> SimpleNamespace:
    return SimpleNamespace(
        id=uuid4(),
        tenant_id=uuid4(),
        email=f"{role.lower()}@insureai.local",
        full_name=f"Test {role}",
        role=role,
        status="ACTIVE",
        created_at=datetime.now(UTC),
    )


def test_health_live():
    client = TestClient(app)
    res = client.get("/api/v1/health/live")
    assert res.status_code == 200
    assert res.json() == {"status": "ok"}
    assert "x-request-id" in res.headers


def test_admin_documents_requires_auth():
    client = TestClient(app)
    res = client.get("/api/v1/admin/documents")
    assert res.status_code == 401


def test_admin_routes_deny_customer_role():
    app.dependency_overrides[get_current_user] = lambda: _fake_user("CUSTOMER")
    try:
        client = TestClient(app)
        assert client.get("/api/v1/admin/documents").status_code == 403
        assert client.get("/api/v1/admin/dashboard/stats").status_code == 403
        assert (
            client.post(
                "/api/v1/admin/playground/retrieve",
                json={"question": "maternity waiting period"},
            ).status_code
            == 403
        )
    finally:
        app.dependency_overrides.clear()


def test_auth_me_returns_authenticated_user():
    fake = _fake_user("CUSTOMER")
    app.dependency_overrides[get_current_user] = lambda: fake
    try:
        client = TestClient(app)
        res = client.get("/api/v1/auth/me")
        assert res.status_code == 200
        body = res.json()
        assert body["email"] == fake.email
        assert body["role"] == "CUSTOMER"
    finally:
        app.dependency_overrides.clear()
