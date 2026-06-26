"""
Модуль для тестирования API заметок.
"""

import pytest
from fastapi.testclient import TestClient

note_data = {
    "title": "Test Note",
    "content": "This is a test note.",
    "rate": 5,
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


def test_create_note_success(client: TestClient, auth_header: dict):
    """Проверяет, что создание заметки работает корректно."""
    response = client.post(
        "/api/v1/notes",
        json=note_data,
        headers=auth_header,
    )

    assert response.status_code == 200
    data = response.json()
    assert data["title"] == "Test Note"
    assert data["content"] == "This is a test note."
    assert data["rate"] == 5
    assert "id" in data


def test_create_note_sends_websocket_event(client: TestClient, auth_header: dict):
    """Проверяет, что отправляется WebSocket-событие при создании заметки."""
    with client.websocket_connect("/api/v1/notes/ws") as websocket:
        response = client.post(
            "/api/v1/notes",
            json=note_data,
            headers=auth_header,
        )

        assert response.status_code == 200
        message = websocket.receive_json()
        assert message["event"] == "note_created"
        assert message["note"]["id"] == response.json()["id"]
        assert message["note"]["title"] == "Test Note"


def test_create_note_missing_title(client: TestClient, auth_header: dict):
    """Проверяет, что создание заметки с отсутствующим названием выбрасывает ошибку."""
    invalid_note_data = note_data.copy()
    del invalid_note_data["title"]

    response = client.post(
        "/api/v1/notes",
        json=invalid_note_data,
        headers=auth_header,
    )

    assert response.status_code == 422
    data = response.json()
    assert data["detail"][0]["loc"] == ["body", "title"]
    assert data["detail"][0]["msg"] == "Field required"


def test_get_note_success(client: TestClient, auth_header: dict):
    """Проверяет, что получение заметки по ID работает корректно."""
    # Сначала создаем заметку
    create_response = client.post(
        "/api/v1/notes",
        json=note_data,
        headers=auth_header,
    )
    note_id = create_response.json()["id"]

    # Получаем заметку по ID
    get_response = client.get(
        f"/api/v1/notes/{note_id}",
        headers=auth_header,
    )

    assert get_response.status_code == 200
    data = get_response.json()
    assert data["id"] == note_id
    assert data["title"] == "Test Note"
    assert data["content"] == "This is a test note."
    assert data["rate"] == 5


def test_get_note_not_found(client: TestClient, auth_header: dict):
    """Проверяет, что получение заметки по несуществующему ID выбрасывает ошибку."""
    get_response = client.get(
        "/api/v1/notes/9999",
        headers=auth_header,
    )

    assert get_response.status_code == 404
    data = get_response.json()
    assert data["detail"] == "Заметка с ID 9999 не найдена"


def test_get_notes_success(client: TestClient, auth_header: dict):
    """Проверяет, что получение списка заметок работает корректно."""
    # Сначала создаем несколько заметок
    for i in range(3):
        client.post(
            "/api/v1/notes",
            json={
                "title": f"Test Note {i}",
                "content": f"This is test note {i}.",
                "rate": i + 1,
            },
            headers=auth_header,
        )

    # Получаем список заметок
    get_response = client.get(
        "/api/v1/notes",
        headers=auth_header,
    )

    assert get_response.status_code == 200
    data = get_response.json()
    assert len(data) >= 3  # Убедимся, что в списке есть хотя бы 3 заметки


def test_get_notes_empty(client: TestClient, auth_header: dict):
    """Проверяет, что получение списка заметок без заметок работает корректно."""
    # Получаем список заметок
    get_response = client.get(
        "/api/v1/notes",
        headers=auth_header,
    )

    assert get_response.status_code == 200
    data = get_response.json()
    assert isinstance(data, list)
    assert len(data) == 0  # Убедимся, что список пустой


def test_update_note_success(client: TestClient, auth_header: dict):
    """Проверяет, что обновление заметки работает корректно."""
    # Сначала создаем заметку
    create_response = client.post(
        "/api/v1/notes",
        json=note_data,
        headers=auth_header,
    )
    note_id = create_response.json()["id"]

    # Обновляем заметку
    updated_note_data = note_data.copy()
    updated_note_data["title"] = "Updated Note Title"
    update_response = client.put(
        f"/api/v1/notes/{note_id}",
        json=updated_note_data,
        headers=auth_header,
    )

    assert update_response.status_code == 200
    data = update_response.json()
    assert data["id"] == note_id
    assert data["title"] == "Updated Note Title"
    assert data["content"] == "This is a test note."
    assert data["rate"] == 5


def test_update_note_sends_websocket_event(client: TestClient, auth_header: dict):
    """Проверяет, что отправляется WebSocket-событие при обновлении заметки."""
    create_response = client.post(
        "/api/v1/notes",
        json=note_data,
        headers=auth_header,
    )
    note_id = create_response.json()["id"]

    updated_note_data = note_data.copy()
    updated_note_data["rate"] = 4

    with client.websocket_connect("/api/v1/notes/ws") as websocket:
        response = client.put(
            f"/api/v1/notes/{note_id}",
            json=updated_note_data,
            headers=auth_header,
        )

        assert response.status_code == 200
        message = websocket.receive_json()
        assert message["event"] == "note_updated"
        assert message["note"]["id"] == note_id
        assert message["note"]["rate"] == 4


def test_update_note_not_found(client: TestClient, auth_header: dict):
    """Проверяет, что обновление заметки по несуществующему ID выбрасывает ошибку."""
    updated_note_data = note_data.copy()
    updated_note_data["title"] = "Updated Note Title"

    update_response = client.put(
        "/api/v1/notes/9999",
        json=updated_note_data,
        headers=auth_header,
    )

    assert update_response.status_code == 404
    data = update_response.json()
    assert data["detail"] == "Заметка с ID 9999 не найдена"


def test_update_note_forbidden(client: TestClient, auth_header: dict):
    """Проверяет, что обновление заметки от имени другого пользователя выбрасывает ошибку."""
    # Сначала создаем заметку от имени другого пользователя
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
        "/api/v1/notes",
        json=note_data,
        headers={"Authorization": f"Bearer {other_user_token}"},
    )
    note_id = create_response.json()["id"]

    # Пытаемся обновить заметку от имени первого пользователя
    updated_note_data = note_data.copy()
    updated_note_data["title"] = "Updated Note Title"
    update_response = client.put(
        f"/api/v1/notes/{note_id}",
        json=updated_note_data,
        headers=auth_header,
    )

    assert update_response.status_code == 403
    data = update_response.json()
    assert data["detail"] == f"Доступ к заметке с ID {note_id} запрещен"


def test_update_note_invalid_data(client: TestClient, auth_header: dict):
    """Проверяет, что обновление заметки с невалидными данными выбрасывает ошибку."""
    # Сначала создаем заметку
    create_response = client.post(
        "/api/v1/notes",
        json=note_data,
        headers=auth_header,
    )
    note_id = create_response.json()["id"]

    # Пытаемся обновить заметку с невалидными данными (например, без title)
    invalid_note_data = note_data.copy()
    del invalid_note_data["title"]
    update_response = client.put(
        f"/api/v1/notes/{note_id}",
        json=invalid_note_data,
        headers=auth_header,
    )

    assert update_response.status_code == 422
    data = update_response.json()
    assert data["detail"][0]["loc"] == ["body", "title"]
    assert data["detail"][0]["msg"] == "Field required"


def test_delete_note_success(client: TestClient, auth_header: dict):
    """Проверяет, что удаление заметки работает корректно."""
    # Сначала создаем заметку
    create_response = client.post(
        "/api/v1/notes",
        json=note_data,
        headers=auth_header,
    )
    note_id = create_response.json()["id"]

    # Удаляем заметку
    delete_response = client.delete(
        f"/api/v1/notes/{note_id}",
        headers=auth_header,
    )

    assert delete_response.status_code == 200
    assert delete_response.content == b"null"

    # Пытаемся получить удаленную заметку
    get_response = client.get(
        f"/api/v1/notes/{note_id}",
        headers=auth_header,
    )

    assert get_response.status_code == 404
    data = get_response.json()
    assert data["detail"] == f"Заметка с ID {note_id} не найдена"


def test_delete_note_sends_websocket_event(client: TestClient, auth_header: dict):
    """Проверяет, что отправляется WebSocket-событие при удалении заметки."""
    create_response = client.post(
        "/api/v1/notes",
        json=note_data,
        headers=auth_header,
    )
    note_id = create_response.json()["id"]

    with client.websocket_connect("/api/v1/notes/ws") as websocket:
        response = client.delete(
            f"/api/v1/notes/{note_id}",
            headers=auth_header,
        )

        assert response.status_code == 200
        message = websocket.receive_json()
        assert message == {"event": "note_deleted", "note_id": note_id}


def test_delete_note_not_found(client: TestClient, auth_header: dict):
    """Проверяет, что удаление заметки по несуществующему ID выбрасывает ошибку."""
    delete_response = client.delete(
        "/api/v1/notes/9999",
        headers=auth_header,
    )

    assert delete_response.status_code == 404
    data = delete_response.json()
    assert data["detail"] == "Заметка с ID 9999 не найдена"


def test_delete_note_forbidden(client: TestClient, auth_header: dict):
    """Проверяет, что удаление заметки от имени другого пользователя выбрасывает ошибку."""
    # Сначала создаем заметку от имени другого пользователя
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
        "/api/v1/notes",
        json=note_data,
        headers={"Authorization": f"Bearer {other_user_token}"},
    )
    note_id = create_response.json()["id"]

    # Пытаемся удалить заметку от имени первого пользователя
    delete_response = client.delete(
        f"/api/v1/notes/{note_id}",
        headers=auth_header,
    )

    assert delete_response.status_code == 403
    data = delete_response.json()
    assert data["detail"] == f"Доступ к заметке с ID {note_id} запрещен"
