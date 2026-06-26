"""
Модуль для тестирования  pydantic-схем пользователя.
"""

import pytest


def test_user_create_success_validation() -> None:
    """
    Проверяет, что схема валидации работает корректно.
    """
    from app.users.schemas.users import UserCreate

    user_data = {
        "username": "valid_username",
        "password": "pass",
        "password_confirm": "pass",
    }

    user = UserCreate(**user_data)

    assert user.username == "valid_username"
    assert user.password == "pass"
    assert user.password_confirm == "pass"


def test_user_create_password_mismatch() -> None:
    """
    Проверяет, что схема валидации выбрасывает ошибку при несовпадении паролей.
    """
    from app.users.schemas.users import UserCreate

    user_data = {
        "username": "valid_username",
        "password": "pass",
        "password_confirm": "different_pass",
    }

    with pytest.raises(ValueError) as exc_info:
        UserCreate(**user_data)

    assert "Passwords do not match" in str(exc_info)


def test_username_pattern_mismatch() -> None:
    """
    Проверяет, что схема UserCreate выбрасывает ошибку при несоответствии пароля паттерну.
    """
    from pydantic import ValidationError

    from app.users.schemas.users import UserCreate

    user_data = {
        "username": "weak_username#!",
        "password": "pass",
        "password_confirm": "pass",
    }

    with pytest.raises(ValidationError) as exc_info:
        UserCreate(**user_data)

    assert "String should match pattern" in str(exc_info)


def test_username_min_length_mismatch():
    """Проверяет, что длинна имени пользователя не меньше, чем 1 символ."""
    from pydantic import ValidationError

    from app.users.schemas.users import UserCreate

    invalid_username = ""  # Длина имени польователя менее 1 символа

    user_data = {
        "username": invalid_username,
        "password": "1234",
        "password_confirm": "1234",
    }

    with pytest.raises(ValidationError) as exc_info:
        UserCreate(**user_data)

    assert "String should have at least 1 characters" in str(exc_info)


def test_username_max_length_mismatch():
    """Проверяет, что длинна имени пользователя не больше, чем 30 символов."""
    from pydantic import ValidationError

    from app.users.schemas.users import UserCreate

    invalid_username = "nam" * 11  # Длина имени пользователя более 30 символов

    user_data = {
        "username": invalid_username,
        "password": "1234",
        "password_confirm": "1234",
    }

    with pytest.raises(ValidationError) as exc_info:
        UserCreate(**user_data)

    assert "String should have at most 30 characters" in str(exc_info)


def test_password_min_length_mismatch():
    """Проверяет, что длинна пароля не меньше, чем 4 символа."""
    from pydantic import ValidationError

    from app.users.schemas.users import UserCreate

    ivnalid_pass = "pas"  # Длина пароля менее 4 символов

    user_data = {
        "username": "valid_username",
        "password": ivnalid_pass,
        "password_confirm": ivnalid_pass,
    }

    with pytest.raises(ValidationError) as exc_info:
        UserCreate(**user_data)

    assert "String should have at least 4 characters" in str(exc_info)


def test_password_max_length_mismatch():
    """Проверяет, что длинна пароля не больше, чем 128 символов."""
    from pydantic import ValidationError

    from app.users.schemas.users import UserCreate

    ivnalid_pass = "pass" * 33  # Длина пароля более 128 символов

    user_data = {
        "username": "valid_username",
        "password": ivnalid_pass,
        "password_confirm": ivnalid_pass,
    }

    with pytest.raises(ValidationError) as exc_info:
        UserCreate(**user_data)

    assert "String should have at most 128 characters" in str(exc_info)
