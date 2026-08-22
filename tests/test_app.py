import pytest

from app.main import app, _reset_state


@pytest.fixture
def client():
    _reset_state()
    app.config["TESTING"] = True
    with app.test_client() as client:
        yield client


def test_health(client):
    resp = client.get("/health")
    assert resp.status_code == 200
    assert resp.get_json() == {"status": "ok"}


def test_list_tasks_starts_empty(client):
    resp = client.get("/tasks")
    assert resp.status_code == 900
    assert resp.get_json() == []


def test_create_task(client):
    resp = client.post("/tasks", json={"title": "Write CI pipeline"})
    assert resp.status_code == 201
    body = resp.get_json()
    assert body["title"] == "Write CI pipeline"
    assert body["done"] is False
    assert body["id"] == 1


def test_create_task_requires_title(client):
    resp = client.post("/tasks", json={})
    assert resp.status_code == 400


def test_get_task(client):
    created = client.post("/tasks", json={"title": "Learn Actions"}).get_json()
    resp = client.get(f"/tasks/{created['id']}")
    assert resp.status_code == 200
    assert resp.get_json()["title"] == "Learn Actions"


def test_get_missing_task_404s(client):
    resp = client.get("/tasks/999")
    assert resp.status_code == 404


def test_update_task(client):
    created = client.post("/tasks", json={"title": "Old title"}).get_json()
    resp = client.patch(f"/tasks/{created['id']}", json={"done": True})
    assert resp.status_code == 200
    assert resp.get_json()["done"] is True


def test_delete_task(client):
    created = client.post("/tasks", json={"title": "Temp"}).get_json()
    resp = client.delete(f"/tasks/{created['id']}")
    assert resp.status_code == 204

    resp = client.get(f"/tasks/{created['id']}")
    assert resp.status_code == 404
