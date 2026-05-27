"""
Репозиторий для работы с задачами. Содержит методы для получения, создания,
обновления и удаления задач из базы данных.
"""

from typing import Annotated

from fastapi import Depends
from sqlalchemy.orm import Session

from app.db.database import get_db


class TaskRepository:
    """
    Репозиторий для работы с задачами. Содержит методы для получения, создания,
    обновления и удаления задач из базы данных.
    """

    def __init__(self, db: Session):
        self.db = db

    def create_task(self, task_data):
        # Logic to create a new task in the database
        pass

    def get_task(self, task_id):
        # Logic to retrieve a task by its ID from the database
        pass

    def update_task(self, task_id, task_data):
        # Logic to update an existing task in the database
        pass

    def delete_task(self, task_id):
        # Logic to delete a task from the database
        pass

    def list_tasks(self):
        # Logic to list all tasks in the database
        pass


# Функция для получения репозитория задач с зависимостями.
def get_task_repository(db: Annotated[Session, Depends(get_db)]) -> TaskRepository:
    """
    Возвращает репозиторий для работы с задачами для работы с базой данных.
    """
    return TaskRepository(db)
