"""
Репозиторий для работы с заметками. Содержит методы для получения, создания,
обновления и удаления заметок из базы данных.
"""

from typing import Annotated

from fastapi import Depends
from sqlalchemy.orm import Session

from app.common.repository import BaseRepository
from app.db.database import get_db_session
from app.tasks.models.tasks import Task


class TaskRepository(BaseRepository):
    """
    Репозиторий для работы с задачами. Содержит методы для получения, создания,
    обновления и удаления задач из базы данных.
    """

    def __init__(self, db: Session) -> None:
        super().__init__(db, Task)


# Функция для получения репозитория задач с зависимостями.
def get_task_repository(db: Annotated[Session, Depends(get_db_session)]) -> TaskRepository:
    """
    Возвращает репозиторий для работы с задачами для работы с базой данных.
    """
    return TaskRepository(db)
