from fastapi.testclient import TestClient
from app.api.main import app
from types import SimpleNamespace


def test_health_chat_order_and_admin_routes(monkeypatch):
    monkeypatch.setattr("app.api.main.get_settings", lambda: SimpleNamespace(admin_token="test-admin-token", allow_unauthenticated_admin=False))
    admin_headers = {"X-Admin-Token": "test-admin-token"}
    with TestClient(app) as client:
        assert client.get("/health").status_code == 200
        chat = client.post("/chat", json={"message": "What is the return policy?", "language": "English"})
        assert chat.status_code == 200
        assert chat.json()["response"]
        assert chat.json()["sources"]
        assert client.get("/orders/ORD-1001", headers={"X-Order-Verification": "2471"}).status_code == 200
        assert client.get("/orders/ORD-1001", headers={"X-Order-Verification": "0000"}).status_code == 404
        assert client.get("/orders/ORD-1001").status_code == 422
        escalation = client.post("/chat", json={"message": "I was charged twice for this order", "language": "English"})
        assert escalation.json()["escalated"] is True
        ticket_id = escalation.json()["ticket_id"]
        assert client.patch(f"/tickets/{ticket_id}", json={"status": "in_progress"}, headers=admin_headers).json()["status"] == "in_progress"
        assert client.get("/tickets", headers=admin_headers).status_code == 200
        assert client.get("/admin/metrics", headers=admin_headers).json()["total_queries"] >= 1


def test_admin_routes_fail_closed_when_not_configured(monkeypatch):
    monkeypatch.setattr("app.api.main.get_settings", lambda: SimpleNamespace(admin_token="", allow_unauthenticated_admin=False))
    with TestClient(app) as client:
        assert client.get("/tickets").status_code == 503
        assert client.get("/tickets", headers={"X-Admin-Token": "anything"}).status_code == 503


def test_admin_routes_reject_invalid_token(monkeypatch):
    monkeypatch.setattr("app.api.main.get_settings", lambda: SimpleNamespace(admin_token="expected", allow_unauthenticated_admin=False))
    with TestClient(app) as client:
        assert client.get("/tickets").status_code == 401
        assert client.get("/tickets", headers={"X-Admin-Token": "wrong"}).status_code == 401


def test_invalid_chat_payload_rejected():
    with TestClient(app) as client:
        response = client.post("/chat", json={"message": "x", "language": "English"})
        assert response.status_code == 422
