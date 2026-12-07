from fastapi.testclient import TestClient

from resultarapp.main import app

client = TestClient(app)


def test_health_ok_and_has_disclaimer():
    response = client.get("/health")
    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "ok"
    assert "no oficial" in body["disclaimer"]
