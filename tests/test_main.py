from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_root_returns_message_and_version():
    response = client.get("/")
    assert response.status_code == 200
    body = response.json()
    assert body["message"] == "Hello from cicd-learn!"
    assert "version" in body


def test_health():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_add():
    response = client.get("/add", params={"a": 2, "b": 3})
    assert response.status_code == 200
    assert response.json() == {"result": 5}


def test_add_rejects_non_integers():
    # FastAPI validates query params; bad input -> 422, not a 500 crash.
    response = client.get("/add", params={"a": "two", "b": 3})
    assert response.status_code == 422


def test_error_endpoint_returns_500():
    # By default TestClient re-raises server errors; turn that off so we can see
    # the real HTTP response a user would get.
    error_client = TestClient(app, raise_server_exceptions=False)
    response = error_client.get("/error")
    assert response.status_code == 500
