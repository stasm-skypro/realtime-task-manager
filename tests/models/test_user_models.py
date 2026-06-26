"""
Модуль для тестирования  pydantic-схем пользователя.
"""

import pytest


def test_user_create_success() -> None:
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

    with pytest.raises(ValidationError):
        UserCreate(**user_data)
