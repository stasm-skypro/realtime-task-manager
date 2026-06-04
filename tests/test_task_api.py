import pytest
from fastapi.testclient import TestClient

task_data = {
    "title": "Test Task",
    "description": "This is a test task.",
    "completed": False,
    "assigned_to_id": 0,
    "deadline": "2026-12-31",
    "priority": 1,
}


@pytest.fixture
def auth_header(client: TestClient):
    """Фикстура для получения заголовка авторизации."""
    # Сначала регистрируем пользователя
    client.post(
        "/api/v1/users/register",
        json={
            "username": "testuser",
            "password": "testpassword",
            "password_confirm": "testpassword",
        },
        headers={"Authorization": "Bearer testtoken"},
    )
    # Аутентифицируемся
    login_response = client.post(
        "/api/v1/users/login",
        json={
            "username": "testuser",
            "password": "testpassword",
        },
    )
    token = login_response.json()["access token"]
    # Возвращаем заголовок авторизации
    return {"Authorization": f"Bearer {token}"}


def test_create_task_success(client: TestClient, auth_header: dict):
    """Тест на успешное создание задачи."""
    response = client.post(
        "/api/v1/tasks",
        json=task_data,
        headers=auth_header,
    )

    assert response.status_code == 200
    data = response.json()
    assert data["title"] == "Test Task"
    assert data["description"] == "This is a test task."
    assert data["completed"] is False
    assert data["priority"] == 1
    assert "id" in data
