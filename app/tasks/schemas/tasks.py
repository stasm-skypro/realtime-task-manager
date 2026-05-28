"""
Модуль, содержащий схемы данных для работы с задачами в API.
"""

from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field

CHARACTER_PATTERN = (
    r"^[a-zA-Zа-яА-ЯёЁ0-9\s]+$"  # Разрешаем только буквы (латиница и кириллица) и пробелы в названии задачи.
)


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

    owner_id: int  # На время разработки. Потом убрать и добавлять автоматом через авторизацию пользователя!
    assigned_to_id: int | None = Field(None, description="ID пользователя, которому назначена задача")
    deadline: datetime | None = Field(None, description="Срок выполнения задачи в формате ISO 8601")
    priority: int = Field(..., description="Приоритет задачи (целое число)")


class TaskUpdate(TaskBase):
    """
    Модель для обновления существующей задачи.
    """

    assigned_to_id: int | None = Field(None, description="ID пользователя, которому назначена задача")
    deadline: datetime | None = Field(None, description="Срок выполнения задачи в формате ISO 8601")
    priority: int = Field(..., description="Приоритет задачи (целое число)")


class TaskReturn(TaskBase):
    """
    Модель для возвращения информации о задаче.
    """

    model_config = ConfigDict(from_attributes=True)

    id: int = Field(..., description="ID задачи")
    # owner_id: int = Field(..., description="ID пользователя, который создал задачу")
    assigned_to_id: int | None = Field(None, description="ID пользователя, которому назначена задача")
    created_at: datetime = Field(..., description="Дата и время создания задачи в формате ISO 8601")
    updated_at: datetime = Field(..., description="Дата и время последнего обновления задачи в формате ISO 8601")
    deadline: datetime | None = Field(None, description="Срок выполнения задачи в формате ISO 8601")
    priority: int = Field(..., description="Приоритет задачи (целое число)")
