from pathlib import Path
import pytest
from fastapi.testclient import TestClient

from app.main import app


@pytest.fixture()
def client(tmp_path: Path, monkeypatch: pytest.MonkeyPatch):
    """Create a TestClient backed by an isolated temporary SQLite database."""
    db_file = tmp_path / "test_students.db"
    monkeypatch.setenv("DATABASE_PATH", str(db_file))
    with TestClient(app) as test_client:
        yield test_client


def test_health_check(client: TestClient) -> None:
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_view_students_initially_empty(client: TestClient) -> None:
    response = client.get("/students")
    assert response.status_code == 200
    assert response.json() == []


def test_add_and_view_student(client: TestClient) -> None:
    payload = {"name": "Aarav Kumar", "email": "aarav@example.com", "age": 21}
    create_response = client.post("/students", json=payload)

    assert create_response.status_code == 201
    created = create_response.json()
    assert created["id"] == 1
    assert created["name"] == "Aarav Kumar"
    assert created["email"] == "aarav@example.com"
    assert created["age"] == 21

    list_response = client.get("/students")
    assert list_response.status_code == 200
    assert list_response.json() == [created]


@pytest.mark.parametrize(
    "bad_payload",
    [
        {"name": "   ", "email": "valid@example.com", "age": 20},
        {"name": "Diya", "email": "not-an-email", "age": 20},
        {"name": "Diya", "email": "diya@example.com", "age": 0},
        {"name": "Diya", "email": "diya@example.com", "age": 150},
    ],
)
def test_add_student_invalid_input(client: TestClient, bad_payload: dict) -> None:
    response = client.post("/students", json=bad_payload)
    assert response.status_code == 422


def test_add_duplicate_email_returns_conflict(client: TestClient) -> None:
    payload = {"name": "Meera", "email": "meera@example.com", "age": 22}
    first = client.post("/students", json=payload)
    assert first.status_code == 201

    second = client.post("/students", json=payload)
    assert second.status_code == 409
    assert second.json()["detail"] == "A student with this email already exists."


def test_add_duplicate_email_case_insensitive_returns_conflict(client: TestClient) -> None:
    first = client.post(
        "/students",
        json={"name": "Meera", "email": "Meera@Example.com", "age": 22},
    )
    assert first.status_code == 201
    assert first.json()["email"] == "meera@example.com"

    second = client.post(
        "/students",
        json={"name": "Meera Duplicate", "email": "meera@example.com", "age": 23},
    )
    assert second.status_code == 409
    assert second.json()["detail"] == "A student with this email already exists."


def test_delete_student(client: TestClient) -> None:
    created = client.post(
        "/students",
        json={"name": "Rohan", "email": "rohan@example.com", "age": 19},
    ).json()

    delete_response = client.delete(f"/students/{created['id']}")
    assert delete_response.status_code == 200
    assert delete_response.json() == {"message": "Student deleted successfully"}

    list_response = client.get("/students")
    assert list_response.status_code == 200
    assert list_response.json() == []


def test_delete_nonexistent_student_returns_404(client: TestClient) -> None:
    response = client.delete("/students/999")
    assert response.status_code == 404
    assert response.json()["detail"] == "Student not found."


def test_add_student_normalizes_name_whitespace(client: TestClient) -> None:
    response = client.post(
        "/students",
        json={"name": "  Aarav   Kumar  ", "email": "aarav.space@example.com", "age": 20},
    )
    assert response.status_code == 201
    assert response.json()["name"] == "Aarav Kumar"
