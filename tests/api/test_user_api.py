"""
Модуль для тестирования API пользователей.
"""

from fastapi.testclient import TestClient


def test_create_user_success(client: TestClient):
    """Проверяет, что создание пользователя работает корректно."""
    response = client.post(
        "/api/v1/users/register",
        json={
            "username": "testuser",
            "password": "testpassword",
            "password_confirm": "testpassword",
        },
        headers={"Authorization": "Bearer testtoken"},
    )

    assert response.status_code == 200
    data = response.json()
    assert data["username"] == "testuser"
    assert "id" in data


def test_create_user_already_exists(client: TestClient):
    """Проверяет, что создание пользователя с уже существующим именем выбрасывает ошибку."""
    # Сначала создаем пользователя
    client.post(
        "/api/v1/users/register",
        json={
            "username": "testuser",
            "password": "testpassword",
            "password_confirm": "testpassword",
        },
        headers={"Authorization": "Bearer testtoken"},
    )

    # Пытаемся создать пользователя с тем же именем
    response = client.post(
        "/api/v1/users/register",
        json={
            "username": "testuser",
            "password": "testpassword",
            "password_confirm": "testpassword",
        },
        headers={"Authorization": "Bearer testtoken"},
    )

    assert response.status_code == 409
    data = response.json()
    assert data["detail"] == "Пользователь с таким именем уже существует"


def test_login_user_success(client: TestClient):
    """Проверяет, что аутентификация пользователя работает корректно."""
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
    token_data = login_response.json()

    assert login_response.status_code == 200
    assert "access token" in token_data
    assert token_data["token type"] == "bearer"


def test_login_user_invalid_credentials(client: TestClient):
    """Проверяет, что аутентификация пользователя с неверными данными выбрасывает ошибку."""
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

    # Пытаемся аутентифицироваться с неверным паролем
    login_response = client.post(
        "/api/v1/users/login",
        json={
            "username": "testuser",
            "password": "wrongpassword",
        },
    )

    assert login_response.status_code == 401
    data = login_response.json()
    assert data["detail"] == "Invalid credentials"


def test_get_me_success(client: TestClient):
    """Проверяет, что получение информации о текущем пользователе работает корректно."""
    # Сначала регистрируем пользователя
    register_response = client.post(
        "/api/v1/users/register",
        json={
            "username": "testuser",
            "password": "testpassword",
            "password_confirm": "testpassword",
        },
        headers={"Authorization": "Bearer testtoken"},
    )
    registered_user_data = register_response.json()

    # Аутентифицируемся
    login_response = client.post(
        "/api/v1/users/login",
        json={
            "username": "testuser",
            "password": "testpassword",
        },
    )
    token = login_response.json()["access token"]

    # Получаем информацию о текущем пользователе
    get_me_response = client.get(
        "/api/v1/users/me",
        headers={"Authorization": f"Bearer {token}"},
    )
    current_user_data = get_me_response.json()

    assert get_me_response.status_code == 200
    assert current_user_data["current_user"] == registered_user_data["id"]


def test_get_me_unauthorized(client: TestClient):
    """Проверяет, что получение информации о текущем пользователе без авторизации выбрасывает ошибку."""
    get_me_response = client.get("/api/v1/users/me")
    assert get_me_response.status_code == 401
    data = get_me_response.json()
    assert data["detail"] == "Not authenticated"


def test_get_user_success(client: TestClient):
    """Проверяет, что получение информации о пользователе работает корректно."""
    # Сначала регистрируем пользователя
    register_response = client.post(
        "/api/v1/users/register",
        json={
            "username": "testuser",
            "password": "testpassword",
            "password_confirm": "testpassword",
        },
        headers={"Authorization": "Bearer testtoken"},
    )
    registered_user_data = register_response.json()
    user_id = registered_user_data["id"]

    # Получаем информацию о пользователе по ID
    get_user_response = client.get(f"/api/v1/users/{user_id}")
    user_data = get_user_response.json()

    assert get_user_response.status_code == 200
    assert user_data["id"] == user_id
    assert user_data["username"] == "testuser"


def test_get_user_not_found(client: TestClient):
    """Проверяет, что получение информации о несуществующем пользователе выбрасывает ошибку."""
    get_user_response = client.get("/api/v1/users/9999")
    assert get_user_response.status_code == 404
    data = get_user_response.json()
    assert data["detail"] == "Пользователь с ID 9999 не найден"


def test_get_users_success(client: TestClient):
    """Проверяет, что получение списка пользователей работает корректно."""
    # Сначала регистрируем нескольких пользователей
    for i in range(3):
        client.post(
            "/api/v1/users/register",
            json={
                "username": f"testuser{i}",
                "password": "testpassword",
                "password_confirm": "testpassword",
            },
            headers={"Authorization": "Bearer testtoken"},
        )

    # Получаем список пользователей
    get_users_response = client.get("/api/v1/users/")
    users_data = get_users_response.json()

    assert get_users_response.status_code == 200
    assert len(users_data) >= 3  # Убедимся, что в списке есть хотя бы 3 пользователя


def test_get_users_not_found(client: TestClient):
    """Проверяет, что получение списка пользователей без пользователей выбрасывает ошибку."""
    # Удаляем всех пользователей (предполагается, что в тестовой базе данных есть функция для этого)
    client.delete("/api/v1/users/")

    # Пытаемся получить список пользователей
    get_users_response = client.get("/api/v1/users/")
    assert get_users_response.status_code == 200
    data = get_users_response.json()
    assert data == []  # Ожидаем пустой список пользователей


def test_delete_user_success(client: TestClient):
    """Проверяет, что удаление пользователя работает корректно."""
    # Сначала регистрируем пользователя
    register_response = client.post(
        "/api/v1/users/register",
        json={
            "username": "testuser",
            "password": "testpassword",
            "password_confirm": "testpassword",
        },
        headers={"Authorization": "Bearer testtoken"},
    )
    registered_user_data = register_response.json()
    user_id = registered_user_data["id"]

    # Удаляем пользователя
    delete_response = client.delete(f"/api/v1/users/{user_id}")
    assert delete_response.status_code == 200

    # Пытаемся получить удаленного пользователя
    get_user_response = client.get(f"/api/v1/users/{user_id}")
    assert get_user_response.status_code == 404
    data = get_user_response.json()
    assert data["detail"] == f"Пользователь с ID {user_id} не найден"
