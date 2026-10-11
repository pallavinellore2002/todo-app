from uuid import uuid4

import pytest
from fastapi.testclient import TestClient

from backend.main import app

client = TestClient(app)
TEST_PASSWORD = "VerySecure123!"


def new_account():
    return {
        "name": "Todo Test User",
        "email": f"test-{uuid4().hex}@example.test",
        "password": TEST_PASSWORD,
    }


@pytest.fixture(autouse=True)
def signed_in_test_user():
    account = new_account()
    signup_response = client.post("/api/auth/signup", json=account)
    assert signup_response.status_code == 201

    signin_response = client.post(
        "/api/auth/signin",
        json={"email": account["email"], "password": account["password"]},
    )
    assert signin_response.status_code == 200
    yield account
    client.post("/api/auth/logout")


def test_signup_and_signin_flow():
    client.post("/api/auth/logout")
    account = new_account()

    signup_response = client.post("/api/auth/signup", json=account)
    assert signup_response.status_code == 201
    assert signup_response.json()["user"]["name"] == account["name"]
    assert signup_response.json()["user"]["email"] == account["email"]
    assert "password" not in signup_response.json()
    assert "password_hash" not in signup_response.json()["user"]
    assert client.get("/api/auth/me").status_code == 401

    signin_response = client.post(
        "/api/auth/signin",
        json={"email": account["email"].upper(), "password": account["password"]},
    )
    assert signin_response.status_code == 200
    assert signin_response.json()["user"]["email"] == account["email"]
    assert client.get("/api/auth/me").json()["user"]["email"] == account["email"]


def test_signup_rejects_duplicate_email():
    account = new_account()
    assert client.post("/api/auth/signup", json=account).status_code == 201
    duplicate = client.post("/api/auth/signup", json=account)
    assert duplicate.status_code == 409


def test_signup_rejects_short_password():
    account = new_account()
    account["password"] = "short"
    response = client.post("/api/auth/signup", json=account)
    assert response.status_code == 422


def test_signin_rejects_incorrect_password():
    client.post("/api/auth/logout")
    account = new_account()
    assert client.post("/api/auth/signup", json=account).status_code == 201

    response = client.post(
        "/api/auth/signin",
        json={"email": account["email"], "password": "IncorrectPassword!"},
    )
    assert response.status_code == 401
    assert client.get("/api/auth/me").status_code == 401


def test_todo_api_requires_signin():
    client.post("/api/auth/logout")

    assert client.get("/api/todos").status_code == 401
    assert client.post("/api/todos", json={"title": "Private task"}).status_code == 401
    assert client.put("/api/todos/1", json={"title": "Changed"}).status_code == 401
    assert client.delete("/api/todos/1").status_code == 401


def test_todos_are_private_to_their_owner():
    create_response = client.post("/api/todos", json={"title": "Owner-only task"})
    assert create_response.status_code == 200
    todo_id = create_response.json()["id"]

    other_account = new_account()
    assert client.post("/api/auth/signup", json=other_account).status_code == 201
    signin_response = client.post(
        "/api/auth/signin",
        json={"email": other_account["email"], "password": other_account["password"]},
    )
    assert signin_response.status_code == 200

    assert client.get("/api/todos").json() == []
    assert client.put(f"/api/todos/{todo_id}", json={"title": "Not yours"}).status_code == 404
    assert client.delete(f"/api/todos/{todo_id}").status_code == 404


def test_get_todos():
    response = client.get("/api/todos")
    assert response.status_code == 200
    assert isinstance(response.json(), list)


def test_create_todo():
    response = client.post("/api/todos", json={"title": "Test Todo"})
    assert response.status_code == 200
    data = response.json()
    assert data["title"] == "Test Todo"
    assert data["completed"] is False
    assert "id" in data


def test_update_todo():
    create_response = client.post("/api/todos", json={"title": "Todo Before Update"})
    assert create_response.status_code == 200
    todo_id = create_response.json()["id"]

    update_response = client.put(
        f"/api/todos/{todo_id}",
        json={"title": "Todo After Update", "completed": True},
    )
    assert update_response.status_code == 200
    updated_todo = update_response.json()
    assert updated_todo["id"] == todo_id
    assert updated_todo["title"] == "Todo After Update"
    assert updated_todo["completed"] is True


def test_delete_todo():
    create_response = client.post("/api/todos", json={"title": "Todo To Delete"})
    assert create_response.status_code == 200
    todo_id = create_response.json()["id"]

    delete_response = client.delete(f"/api/todos/{todo_id}")
    assert delete_response.status_code == 200
    delete_data = delete_response.json()
    assert delete_data["message"] == "Todo deleted successfully"
    assert delete_data["deleted_todo"]["id"] == todo_id

    todos = client.get("/api/todos").json()
    assert all(todo["id"] != todo_id for todo in todos)


def test_create_todo_with_whitespace_only_title():
    response = client.post("/api/todos", json={"title": "     "})
    assert response.status_code == 422
