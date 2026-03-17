import pytest
import json
import app as flask_app


@pytest.fixture(autouse=True)
def reset_users():
    """Reset the users list and next_id before each test."""
    flask_app.users.clear()
    flask_app.users.extend([
        {"id": 1, "name": "Alice", "email": "alice@example.com"},
        {"id": 2, "name": "Bob", "email": "bob@example.com"},
    ])
    flask_app.next_id = 3


@pytest.fixture
def client():
    flask_app.app.config["TESTING"] = True
    with flask_app.app.test_client() as client:
        yield client


def test_index(client):
    response = client.get("/")
    assert response.status_code == 200
    data = response.get_json()
    assert "message" in data


def test_about(client):
    response = client.get("/about")
    assert response.status_code == 200
    data = response.get_json()
    assert data["app"] == "Flask Basic Routes"
    assert "version" in data


def test_get_users(client):
    response = client.get("/users")
    assert response.status_code == 200
    data = response.get_json()
    assert isinstance(data, list)
    assert len(data) == 2


def test_get_user_found(client):
    response = client.get("/users/1")
    assert response.status_code == 200
    data = response.get_json()
    assert data["id"] == 1
    assert data["name"] == "Alice"


def test_get_user_not_found(client):
    response = client.get("/users/999")
    assert response.status_code == 404


def test_create_user(client):
    payload = {"name": "Carol", "email": "carol@example.com"}
    response = client.post(
        "/users",
        data=json.dumps(payload),
        content_type="application/json",
    )
    assert response.status_code == 201
    data = response.get_json()
    assert data["name"] == "Carol"
    assert data["email"] == "carol@example.com"
    assert "id" in data


def test_create_user_missing_fields(client):
    response = client.post(
        "/users",
        data=json.dumps({"name": "NoEmail"}),
        content_type="application/json",
    )
    assert response.status_code == 400


def test_create_user_empty_name(client):
    response = client.post(
        "/users",
        data=json.dumps({"name": "  ", "email": "test@example.com"}),
        content_type="application/json",
    )
    assert response.status_code == 400


def test_create_user_invalid_email(client):
    response = client.post(
        "/users",
        data=json.dumps({"name": "Dave", "email": "not-an-email"}),
        content_type="application/json",
    )
    assert response.status_code == 400
