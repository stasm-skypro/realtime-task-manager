from fastapi.testclient import TestClient


def test_create_user_success(client: TestClient):
    """Тест на успешное создание пользователя."""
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
    """Тест на создание пользователя с уже существующим именем."""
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
    """Тест на успешную аутентификацию пользователя."""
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
    token_data = login_response.json()

    assert register_response.status_code == 200
    assert "access token" in token_data
    assert token_data["token type"] == "bearer"


def test_login_user_invalid_credentials(client: TestClient):
    """Тест на аутентификацию пользователя с неверным паролем."""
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
    response = client.post(
        "/api/v1/users/login",
        json={
            "username": "testuser",
            "password": "wrongpassword",
        },
    )

    assert response.status_code == 401
    data = response.json()
    assert data["detail"] == "Invalid credentials"


def test_get_me_success(client: TestClient):
    """Тест на получение информации о текущем пользователе."""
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
    token_data = login_response.json()

    # Получаем информацию о текущем пользователе
    response = client.get(
        "/api/v1/users/me",
        headers={"Authorization": f"Bearer {token_data['access token']}"},
    )
    current_user_data = response.json()

    assert response.status_code == 200
    assert current_user_data["current_user"] == registered_user_data["id"]
