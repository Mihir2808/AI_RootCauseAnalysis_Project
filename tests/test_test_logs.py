from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_list_test_logs():
    response = client.get("/api/v1/test-logs")
    assert response.status_code == 200
    body = response.json()
    assert len(body) == 10
    assert body[0]["id"] == "log1"


def test_get_specific_test_log():
    response = client.get("/api/v1/test-logs/log3")
    assert response.status_code == 200
    body = response.json()
    assert body["id"] == "log3"
    assert "timeout" in body["content"].lower()


def test_get_missing_test_log():
    response = client.get("/api/v1/test-logs/log99")
    assert response.status_code == 404
