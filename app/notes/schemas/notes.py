"""
Модуль, содержащий pydantic-схемы данных для работы с заметками в API.
"""

from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field

CHARACTER_PATTERN = (
    r"^[a-zA-Zа-яА-ЯёЁ0-9\s]+$"  # Разрешаем только буквы (латиница и кириллица) и пробелы в названии задачи.
)


class NoteBase(BaseModel):
    """
    Базовая модель заметки, содержащая общие поля.
    """

    title: str = Field(..., description="Название задачи", min_length=1, max_length=30, pattern=CHARACTER_PATTERN)
    content: str | None = Field(None, description="Описание задачи")


class NoteCreate(NoteBase):
    """
    Модель для создания новой заметки.
    """

    rate: int | None = Field(None, description="Оценка заметки от 1 до 5", ge=0, le=5)


class NoteUpdate(NoteBase):
    """
    Модель для обновления существующей заметки.
    """

    rate: int | None = Field(None, description="Оценка заметки от 1 до 5", ge=0, le=5)


class NoteReturn(NoteBase):
    """
    Модель для возвращения информации о заметке.
    """

    model_config = ConfigDict(from_attributes=True)

    id: int = Field(..., description="ID задачи")
    owner_id: int = Field(..., description="ID пользователя, который создал задачу")
    created_at: datetime = Field(..., description="Дата и время создания задачи в формате ISO 8601")
    updated_at: datetime = Field(..., description="Дата и время последнего обновления задачи в формате ISO 8601")
    rate: int | None = Field(None, description="Оценка заметки от 1 до 5", ge=0, le=5)
