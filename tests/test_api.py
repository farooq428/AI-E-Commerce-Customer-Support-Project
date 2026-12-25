from fastapi.testclient import TestClient
from app.api.main import app


def test_health_chat_order_and_admin_routes():
    with TestClient(app) as client:
        assert client.get("/health").status_code == 200
        chat = client.post("/chat", json={"message": "What is the return policy?", "language": "English"})
        assert chat.status_code == 200
        assert chat.json()["response"]
        assert chat.json()["sources"]
        assert client.get("/orders/ORD-1001", params={"verification_code": "2471"}).status_code == 200
        assert client.get("/orders/ORD-1001", params={"verification_code": "0000"}).status_code == 404
        assert client.get("/orders/ORD-1001").status_code == 422
        assert client.get("/tickets").status_code == 200
        assert client.get("/admin/metrics").json()["total_queries"] >= 1


def test_invalid_chat_payload_rejected():
    with TestClient(app) as client:
        response = client.post("/chat", json={"message": "x", "language": "English"})
        assert response.status_code == 422
