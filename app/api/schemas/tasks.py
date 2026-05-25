"""
Pydantic модели для представления задач.
"""

from pydantic import BaseModel, Field

CHARACTER_PATTERN = r"^[a-zA-Zа-яА-ЯёЁ\s]+$"


class TaskBase(BaseModel):
    """
    Базовая модель задачи, содержащая общие поля.
    """

    title: str = Field(..., description="Название задачи", max_length=30, pattern=CHARACTER_PATTERN)
    description: str | None = Field(None, description="Описание задачи")
    completed: bool = Field(False, description="Статус выполнения задачи")


class TaskCreate(TaskBase):
    """
    Модель для создания новой задачи.
    """

    assigned_to_id: int | None = Field(None, description="ID пользователя, которому назначена задача")
    deadline: str | None = Field(None, description="Срок выполнения задачи в формате ISO 8601")
    priority: int = Field(..., description="Приоритет задачи (целое число)")


class TaskUpdate(TaskBase):
    """
    Модель для обновления существующей задачи.
    """

    assigned_to_id: int | None = Field(None, description="ID пользователя, которому назначена задача")
    deadline: str | None = Field(None, description="Срок выполнения задачи в формате ISO 8601")
    priority: int = Field(..., description="Приоритет задачи (целое число)")


class TaskReturn(TaskBase):
    """
    Модель для возвращения информации о задаче.
    """

    id: int = Field(..., description="ID задачи")
    owner_id: int = Field(..., description="ID пользователя, который создал задачу")
    assigned_to_id: int | None = Field(None, description="ID пользователя, которому назначена задача")
    created_at: str = Field(..., description="Дата и время создания задачи в формате ISO 8601")
    updated_at: str = Field(..., description="Дата и время последнего обновления задачи в формате ISO 8601")
    deadline: str | None = Field(None, description="Срок выполнения задачи в формате ISO 8601")
    priority: int = Field(..., description="Приоритет задачи (целое число)")

    class Config:
        orm_mode = True


class UserBase(BaseModel):
    """
    Базовая модель пользователя, содержащая общие поля.
    """

    username: str = Field(..., description="Имя пользователя", max_length=30, pattern=CHARACTER_PATTERN)


class UserCreate(UserBase):
    """
    Модель для создания нового пользователя.
    """

    password: str = Field(..., description="Пароль пользователя", min_length=6, max_length=128)
    password_confirm: str = Field(..., description="Подтверждение пароля", min_length=6, max_length=128)


class UserReturn(UserBase):
    """
    Модель для возвращения информации о пользователе.
    """

    id: int = Field(..., description="ID пользователя")

    class Config:
        orm_mode = True
