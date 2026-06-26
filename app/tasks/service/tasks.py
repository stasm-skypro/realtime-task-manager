"""
Сервис для управления задачами. Этот сервис взаимодействует с репозиторием задач для выполнения операций,
таких как получение информации о задаче, создание новой задачи и удаление существующей задачи.
"""

from typing import Annotated, Any

from fastapi import Depends
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.security import get_current_user
from app.db.database import get_db_session
from app.tasks.exceptions.tasks import AccessDeniedException, TaskIntegrityException, TaskNotFoundException
from app.tasks.models.tasks import Task
from app.tasks.repository.tasks import TaskRepository, get_task_repository
from app.tasks.schemas.tasks import TaskCreate
from app.users.models.users import User


class TaskService:
    """
    Сервис для управления задачами. Этот сервис взаимодействует с репозиторием задач для выполнения операций,
    таких как получение информации о задаче, создание новой задачи и удаление существующей задачи.
    """

    def __init__(self, db: Session, task_repository: TaskRepository, current_user_id: int) -> None:
        self.db = db
        self.task_repository = task_repository
        self.current_user_id = current_user_id

    def create_task(self, task_data: TaskCreate) -> Task:
        """
        Создать новую задачу с предоставленными данными.\n
        -- Если задача с таким ID уже существует, будет выброшено исключение HTTP 409.
        """
        try:
            task_dict: dict[str, Any] = task_data.model_dump()
            task_dict["owner_id"] = self.current_user_id
            task: Task = self.task_repository.create_one(task_dict)
            self.db.commit()
        except IntegrityError as e:
            self.db.rollback()
            raise TaskIntegrityException() from e
        return task

    def get_task(self, task_id: int) -> Task:
        """
        Получить информацию о задаче по ее ID.\n.
        -- Если задача не найдена, будет выброшено исключение TaskNotFoundException.
        """
        task: Task | None = self.task_repository.get_one_by_id(task_id)
        if task is None:
            raise TaskNotFoundException()
        return task

    def get_tasks(self) -> list[Task]:
        """
        Получает список задач.\n
        -- Если задачи не найдены, будет возвращен пустой список.
        """
        tasks: list[Task] = self.task_repository.get_ones_list()
        return tasks

    def update_task(self, task_id: int, task_data: TaskCreate) -> Task:
        """
        Обновляет задачу по ее ID.\n
        -- Если задача не найдена, будет выброшено исключение TaskNotFoundException.
        -- Если пользователь не является владельцем задачи, будет выброшено исключение AccessDeniedException.
        """
        task: Task | None = self.task_repository.get_one_by_id(task_id)
        if task is None:
            raise TaskNotFoundException()
        if task.owner_id != self.current_user_id:
            raise AccessDeniedException()
        updated_task: Task = self.task_repository.update_one(task, task_data.model_dump(exclude_unset=True))
        self.db.commit()
        return updated_task

    def delete_task(self, task_id: int) -> None:
        """
        Удаляет существующую задачу по ее идентификатору.\n
        -- Если задача не найдена, будет выброшено исключение TaskNotFoundException.
        -- Если пользователь не является владельцем задачи, будет выброшено исключение AccessDeniedException.
        """
        task: Task | None = self.task_repository.get_one_by_id(task_id)
        if task is None:
            raise TaskNotFoundException()
        if task.owner_id != self.current_user_id:
            raise AccessDeniedException()
        self.task_repository.delete_one(task)
        self.db.commit()


# Функция для получения сервиса задач с зависимостями.
def get_task_service(
    db: Annotated[Session, Depends(get_db_session)],
    task_repository: Annotated[TaskRepository, Depends(get_task_repository)],
    current_user: Annotated[User, Depends(get_current_user)],
) -> TaskService:
    """
    Возвращает сервис для управления задачами с зависимостями.
    """
    return TaskService(db=db, task_repository=task_repository, current_user_id=current_user)
