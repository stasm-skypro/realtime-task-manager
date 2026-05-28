"""
Репозиторий для работы с задачами. Содержит методы для получения, создания,
обновления и удаления задач из базы данных.
"""

from typing import Annotated

from fastapi import Depends
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db.database import get_db
from app.tasks.exceptions.tasks import TaskNotFoundException
from app.tasks.models.tasks import Task


class TaskRepository:
    """
    Репозиторий для работы с задачами. Содержит методы для получения, создания,
    обновления и удаления задач из базы данных.
    """

    def __init__(self, db: Session):
        self.db = db

    def create_task(self, task_data) -> Task:
        new_task = Task(**task_data)
        print("new_task", new_task.title, "created")
        self.db.add(new_task)
        print("new_task", new_task.title, "added")
        self.db.flush()  # commit будет выполнен в сервисе, чтобы можно было откатить транзакцию при ошибке
        print("new_task", new_task.title, "flushed")
        return new_task

    def get_task(self, task_id) -> Task:
        stmt = select(Task).where(Task.id == task_id)
        task: Task | None = self.db.scalar(stmt)
        if task is None:
            raise TaskNotFoundException(f"Задача с id {task_id} не найдена")
        return task

    def get_tasks_list(self) -> list[Task]:
        stmt = select(Task)
        tasks: list[Task] = list(self.db.scalars(stmt).all())
        if not tasks:
            raise TaskNotFoundException("Задачи не найдены.")
        return tasks

    def update_task(self, task_id, task_data) -> Task:
        task = self.get_task(task_id)
        for key, value in task_data.items():
            setattr(task, key, value)
        self.db.flush()  # commit будет выполнен в сервисе, чтобы можно было откатить транзакцию при ошибке
        return task

    def delete_task(self, task_id) -> bool:
        task = self.get_task(task_id)
        if task is None:
            raise TaskNotFoundException(f"Задача с id {task_id} не найдена")
        self.db.delete(task)
        self.db.flush()  # commit будет выполнен в сервисе, чтобы можно было откатить транзакцию при ошибке
        return True


# Функция для получения репозитория задач с зависимостями.
def get_task_repository(db: Annotated[Session, Depends(get_db)]) -> TaskRepository:
    """
    Возвращает репозиторий для работы с задачами для работы с базой данных.
    """
    return TaskRepository(db)
