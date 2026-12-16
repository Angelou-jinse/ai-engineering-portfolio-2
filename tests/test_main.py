import pytest
from fastapi.testclient import TestClient

from app.main import app, tasks

client = TestClient(app)


@pytest.fixture(autouse=True)
def clear_tasks():
    tasks.clear()
    yield
    tasks.clear()


def test_health_check():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_create_task_trims_title_and_returns_created():
    response = client.post("/tasks", json={"title": "  Fix API bug  "})
    assert response.status_code == 201
    assert response.json()["title"] == "Fix API bug"
    assert response.json()["task_status"] == "todo"


def test_rejects_whitespace_only_title():
    response = client.post("/tasks", json={"title": "   "})
    assert response.status_code == 422


def test_rejects_invalid_status():
    response = client.post("/tasks", json={"title": "Write tests"})
    task_id = response.json()["id"]

    response = client.patch(
        f"/tasks/{task_id}",
        json={"task_status": "finished"},
    )
    assert response.status_code == 422


def test_missing_task_returns_404():
    response = client.get("/tasks/00000000-0000-0000-0000-000000000001")
    assert response.status_code == 404


def test_pagination_validation_and_results():
    for title in ("One", "Two", "Three"):
        client.post("/tasks", json={"title": title})

    response = client.get("/tasks", params={"offset": 1, "limit": 1})
    assert response.status_code == 200
    assert len(response.json()) == 1
    assert response.json()[0]["title"] == "Two"

    invalid = client.get("/tasks", params={"offset": -1})
    assert invalid.status_code == 422


def test_update_and_delete_task():
    created = client.post("/tasks", json={"title": "Original"}).json()
    task_id = created["id"]

    updated = client.patch(
        f"/tasks/{task_id}",
        json={"title": "  Updated  ", "task_status": "done"},
    )
    assert updated.status_code == 200
    assert updated.json()["title"] == "Updated"
    assert updated.json()["task_status"] == "done"

    deleted = client.delete(f"/tasks/{task_id}")
    assert deleted.status_code == 204
    assert client.get(f"/tasks/{task_id}").status_code == 404
