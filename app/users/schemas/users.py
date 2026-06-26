"""
Модуль, содержащий схемы данных для работы с пользователями в API.
"""

from pydantic import BaseModel, ConfigDict, Field, model_validator

CHARACTER_PATTERN = r"^[a-zA-Z0-9_]+$"  # Разрешаем только буквы, цифры и подчеркивания в имени пользователя


class UserBase(BaseModel):
    """
    Базовая модель пользователя, содержащая общие поля для создания и возврата данных о пользователе.
    """

    username: str = Field(..., description="Имя пользователя", min_length=1, max_length=30, pattern=CHARACTER_PATTERN)


class UserCreate(UserBase):
    """
    Модель для создания нового пользователя, включающая поля для пароля и его подтверждения.
    """

    password: str = Field(..., description="Пароль пользователя", min_length=4, max_length=128)
    password_confirm: str = Field(..., description="Подтверждение пароля", min_length=4, max_length=128)

    @model_validator(mode="after")
    def passwords_match(self):
        if self.password != self.password_confirm:
            raise ValueError("Passwords do not match")
        return self


class UserLogin(UserBase):
    """
    Модуль для ввода параметров аутентификации пользователя.
    """

    password: str = Field(..., description="Пароль пользователя", max_length=128)


class UserReturn(UserBase):
    """
    Модель для возврата данных о пользователе, включающая уникальный идентификатор пользователя.
    """

    model_config = ConfigDict(from_attributes=True)

    id: int = Field(..., description="Уникальный идентификатор пользователя")
