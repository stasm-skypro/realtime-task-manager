"""
Модуль для тестирования  pydantic схем пользователя.
"""

import pytest
from app.users.schemas.users import UserCreate


def test_user_create_success():
    """
    Проверяет, что схема валидации модели User работает корректно.
    """
    user_data = {
        "username": "valid_username",
        "password": "valid_pass",
        "password_confirm": "valid_pass",
    }

    user = UserCreate(**user_data)

    assert user.username == "valid_username"
    assert user.password == "valid_pass"
    assert user.password_confirm = "valid_pass"
