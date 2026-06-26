"""
Модуль для тестирования API задач.
"""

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
    """Проверяет, что создание задачи работает корректно."""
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


def test_create_task_sends_websocket_event(client: TestClient, auth_header: dict):
    """Проверяет, что отправляется WebSocket-событие при создании задачи."""
    with client.websocket_connect("/api/v1/tasks/ws") as websocket:
        response = client.post(
            "/api/v1/tasks",
            json=task_data,
            headers=auth_header,
        )

        assert response.status_code == 200
        message = websocket.receive_json()
        assert message["event"] == "task_created"
        assert message["task"]["id"] == response.json()["id"]
        assert message["task"]["title"] == "Test Task"


def test_create_task_missing_title(client: TestClient, auth_header: dict):
    """Проверяет, что создание задачи с отсутствующим названием выбрасывает ошибку."""
    invalid_task_data = task_data.copy()
    del invalid_task_data["title"]

    response = client.post(
        "/api/v1/tasks",
        json=invalid_task_data,
        headers=auth_header,
    )

    assert response.status_code == 422
    data = response.json()
    assert data["detail"][0]["loc"] == ["body", "title"]
    assert data["detail"][0]["msg"] == "Field required"


def test_get_task_success(client: TestClient, auth_header: dict):
    """Проверяет, что получение задачи по ID работает корректно."""
    # Сначала создаем задачу
    create_response = client.post(
        "/api/v1/tasks",
        json=task_data,
        headers=auth_header,
    )
    task_id = create_response.json()["id"]

    # Получаем задачу по ID
    get_response = client.get(
        f"/api/v1/tasks/{task_id}",
        headers=auth_header,
    )

    assert get_response.status_code == 200
    data = get_response.json()
    assert data["id"] == task_id
    assert data["title"] == "Test Task"
    assert data["description"] == "This is a test task."
    assert data["completed"] is False
    assert data["priority"] == 1


def test_get_task_not_found(client: TestClient, auth_header: dict):
    """Проверяет, что получение задачи по несуществующему ID выбрасывает ошибку."""
    get_response = client.get(
        "/api/v1/tasks/9999",
        headers=auth_header,
    )

    assert get_response.status_code == 404
    data = get_response.json()
    assert data["detail"] == "Задача с ID 9999 не найдена"


def test_get_tasks_success(client: TestClient, auth_header: dict):
    """Проверяет, что получение списка задач работает корректно."""
    # Сначала создаем несколько задач
    for i in range(3):
        client.post(
            "/api/v1/tasks",
            json={
                "title": f"Test Task {i}",
                "description": f"This is test task {i}.",
                "completed": False,
                "assigned_to_id": 1,
                "deadline": "2026-12-31",
                "priority": i,
            },
            headers=auth_header,
        )

    # Получаем список задач
    get_response = client.get(
        "/api/v1/tasks",
        headers=auth_header,
    )

    assert get_response.status_code == 200
    data = get_response.json()
    assert len(data) >= 3  # Убедимся, что в списке есть хотя бы 3 задачи


def test_get_tasks_empty(client: TestClient, auth_header: dict):
    """Проверяет, что получение списка задач без задач работает корректно."""
    # Получаем список задач
    get_response = client.get(
        "/api/v1/tasks",
        headers=auth_header,
    )

    assert get_response.status_code == 200
    data = get_response.json()
    assert isinstance(data, list)
    assert len(data) == 0  # Убедимся, что список пустой


def test_update_task_success(client: TestClient, auth_header: dict):
    """Проверяет, что обновление задачи работает корректно."""
    # Сначала создаем задачу
    create_response = client.post(
        "/api/v1/tasks",
        json=task_data,
        headers=auth_header,
    )
    task_id = create_response.json()["id"]

    # Обновляем задачу
    updated_task_data = task_data.copy()
    updated_task_data["title"] = "Updated Task Title"
    update_response = client.put(
        f"/api/v1/tasks/{task_id}",
        json=updated_task_data,
        headers=auth_header,
    )

    assert update_response.status_code == 200
    data = update_response.json()
    assert data["id"] == task_id
    assert data["title"] == "Updated Task Title"
    assert data["description"] == "This is a test task."
    assert data["completed"] is False
    assert data["priority"] == 1


def test_update_task_sends_websocket_event(client: TestClient, auth_header: dict):
    """Проверяет, что отправляется WebSocket-событие при обновлении задачи."""
    create_response = client.post(
        "/api/v1/tasks",
        json=task_data,
        headers=auth_header,
    )
    task_id = create_response.json()["id"]

    updated_task_data = task_data.copy()
    updated_task_data["completed"] = True

    with client.websocket_connect("/api/v1/tasks/ws") as websocket:
        response = client.put(
            f"/api/v1/tasks/{task_id}",
            json=updated_task_data,
            headers=auth_header,
        )

        assert response.status_code == 200
        message = websocket.receive_json()
        assert message["event"] == "task_updated"
        assert message["task"]["id"] == task_id
        assert message["task"]["completed"] is True


def test_update_task_not_found(client: TestClient, auth_header: dict):
    """Проверяет, что обновление задачи по несуществующему ID выбрасывает ошибку."""
    updated_task_data = task_data.copy()
    updated_task_data["title"] = "Updated Task Title"

    update_response = client.put(
        "/api/v1/tasks/9999",
        json=updated_task_data,
        headers=auth_header,
    )

    assert update_response.status_code == 404
    data = update_response.json()
    assert data["detail"] == "Задача с ID 9999 не найдена"


def test_update_task_forbidden(client: TestClient, auth_header: dict):
    """Проверяет, что обновление задачи от имени другого пользователя выбрасывает ошибку."""
    # Сначала создаем задачу от имени другого пользователя
    client.post(
        "/api/v1/users/register",
        json={
            "username": "otheruser",
            "password": "otherpassword",
            "password_confirm": "otherpassword",
        },
        headers={"Authorization": "Bearer testtoken"},
    )
    other_user_token = client.post(
        "/api/v1/users/login",
        json={
            "username": "otheruser",
            "password": "otherpassword",
        },
    ).json()["access token"]

    create_response = client.post(
        "/api/v1/tasks",
        json=task_data,
        headers={"Authorization": f"Bearer {other_user_token}"},
    )
    task_id = create_response.json()["id"]

    # Пытаемся обновить задачу от имени первого пользователя
    updated_task_data = task_data.copy()
    updated_task_data["title"] = "Updated Task Title"
    update_response = client.put(
        f"/api/v1/tasks/{task_id}",
        json=updated_task_data,
        headers=auth_header,
    )

    assert update_response.status_code == 403
    data = update_response.json()
    assert data["detail"] == f"Доступ к задаче с ID {task_id} запрещен"


def test_update_task_invalid_data(client: TestClient, auth_header: dict):
    """Проверяет, что обновление задачи с невалидными данными выбрасывает ошибку."""
    # Сначала создаем задачу
    create_response = client.post(
        "/api/v1/tasks",
        json=task_data,
        headers=auth_header,
    )
    task_id = create_response.json()["id"]

    # Пытаемся обновить задачу с невалидными данными (например, без title)
    invalid_task_data = task_data.copy()
    del invalid_task_data["title"]
    update_response = client.put(
        f"/api/v1/tasks/{task_id}",
        json=invalid_task_data,
        headers=auth_header,
    )

    assert update_response.status_code == 422
    data = update_response.json()
    assert data["detail"][0]["loc"] == ["body", "title"]
    assert data["detail"][0]["msg"] == "Field required"


def test_delete_task_success(client: TestClient, auth_header: dict):
    """Проверяет, что удаление задачи работает корректно."""
    # Сначала создаем задачу
    create_response = client.post(
        "/api/v1/tasks",
        json=task_data,
        headers=auth_header,
    )
    task_id = create_response.json()["id"]

    # Удаляем задачу
    delete_response = client.delete(
        f"/api/v1/tasks/{task_id}",
        headers=auth_header,
    )

    assert delete_response.status_code == 200
    assert delete_response.content == b"null"

    # Пытаемся получить удаленную задачу
    get_response = client.get(
        f"/api/v1/tasks/{task_id}",
        headers=auth_header,
    )

    assert get_response.status_code == 404
    data = get_response.json()
    assert data["detail"] == f"Задача с ID {task_id} не найдена"


def test_delete_task_sends_websocket_event(client: TestClient, auth_header: dict):
    """Проверяет, что отправляется WebSocket-событие при удалении задачи."""
    create_response = client.post(
        "/api/v1/tasks",
        json=task_data,
        headers=auth_header,
    )
    task_id = create_response.json()["id"]

    with client.websocket_connect("/api/v1/tasks/ws") as websocket:
        response = client.delete(
            f"/api/v1/tasks/{task_id}",
            headers=auth_header,
        )

        assert response.status_code == 200
        message = websocket.receive_json()
        assert message == {"event": "task_deleted", "task_id": task_id}


def test_delete_task_not_found(client: TestClient, auth_header: dict):
    """Проверяет, что удаление задачи по несуществующему ID выбрасывает ошибку."""
    delete_response = client.delete(
        "/api/v1/tasks/9999",
        headers=auth_header,
    )

    assert delete_response.status_code == 404
    data = delete_response.json()
    assert data["detail"] == "Задача с ID 9999 не найдена"


def test_delete_task_forbidden(client: TestClient, auth_header: dict):
    """Проверяет, что удаление задачи от имени другого пользователя выбрасывает ошибку."""
    # Сначала создаем задачу от имени другого пользователя
    client.post(
        "/api/v1/users/register",
        json={
            "username": "otheruser2",
            "password": "otherpassword2",
            "password_confirm": "otherpassword2",
        },
        headers={"Authorization": "Bearer testtoken"},
    )
    other_user_token = client.post(
        "/api/v1/users/login",
        json={
            "username": "otheruser2",
            "password": "otherpassword2",
        },
    ).json()["access token"]

    create_response = client.post(
        "/api/v1/tasks",
        json=task_data,
        headers={"Authorization": f"Bearer {other_user_token}"},
    )
    task_id = create_response.json()["id"]

    # Пытаемся удалить задачу от имени первого пользователя
    delete_response = client.delete(
        f"/api/v1/tasks/{task_id}",
        headers=auth_header,
    )

    assert delete_response.status_code == 403
    data = delete_response.json()
    assert data["detail"] == f"Доступ к задаче с ID {task_id} запрещен"
