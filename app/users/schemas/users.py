"""
Модуль, содержащий схемы данных для работы с пользователями в API.
"""

from pydantic import BaseModel, Field, model_validator

CHARACTER_PATTERN = r"^[a-zA-Z0-9_]+$"  # Разрешаем только буквы, цифры и подчеркивания в имени пользователя


class UserBase(BaseModel):
    """
    Базовая модель пользователя, содержащая общие поля для создания и возврата данных о пользователе.
    """

    username: str = Field(..., description="Имя пользователя", max_length=30, pattern=CHARACTER_PATTERN)


class UserCreate(UserBase):
    """
    Модель для создания нового пользователя, включающая поля для пароля и его подтверждения.
    """

    password: str = Field(..., description="Пароль пользователя", max_length=128)
    password_confirm: str = Field(..., description="Подтверждение пароля", max_length=128)

    @model_validator(mode="before")
    def passwords_match(self):
        if self.password != self.password_confirm:
            raise ValueError("Passwords do not match")
        return self

    # @classmethod
    # def passwords_match(cls, values: dict) -> dict:
    #     if values.get("password") != values.get("password_confirm"):
    #         raise ValueError("Passwords do not match")
    #     return values


class UserReturn(UserBase):
    """
    Модель для возврата данных о пользователе, включающая уникальный идентификатор пользователя.
    """

    id: int = Field(..., description="Уникальный идентификатор пользователя")
