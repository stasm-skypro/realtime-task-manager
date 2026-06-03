from fastapi.testclient import TestClient


def test_create_user_success(client: TestClient):
    """Тест на успешное создание пользователя."""
    response = client.post(
        "/api/v1/users/",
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
        "/api/v1/users/",
        json={
            "username": "testuser",
            "password": "testpassword",
            "password_confirm": "testpassword",
        },
        headers={"Authorization": "Bearer testtoken"},
    )

    # Пытаемся создать пользователя с тем же именем
    response = client.post(
        "/api/v1/users/",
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
