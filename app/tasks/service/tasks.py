"""
Сервис для управления задачами. Этот сервис взаимодействует с репозиторием задач для выполнения операций,
таких как получение информации о задаче, создание новой задачи и удаление существующей задачи.
"""

from typing import Annotated

from fastapi import Depends
from fastapi.exceptions import HTTPException
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.security import get_current_user
from app.db.database import get_db
from app.tasks.exceptions.tasks import AccessDeniedException, TaskNotFoundException
from app.tasks.models.tasks import Task
from app.tasks.repository.tasks import TaskRepository, get_task_repository
from app.users.models.users import User


class TaskService:
    """
    Сервис для управления задачами. Этот сервис взаимодействует с репозиторием задач для выполнения операций,
    таких как получение информации о задаче, создание новой задачи и удаление существующей задачи.
    """

    def __init__(self, db: Session, task_repository: TaskRepository, current_user_id: int):
        self.db = db
        self.task_repository = task_repository
        self.current_user_id = current_user_id

    def create_task(self, task_data):
        """
        Создать новую задачу с предоставленными данными.\n
        -- Если задача с таким ID уже существует, будет выброшено исключение HTTP 409.
        """
        try:
            task_dict = task_data.model_dump()
            task_dict["owner_id"] = self.current_user_id
            task: Task = self.task_repository.create_task(task_dict)
            self.db.commit()
        except IntegrityError as e:
            self.db.rollback()
            raise HTTPException(
                # Выбрасывваем именно 409, потому что 409 - это конфликт состояния ресурса, а 400 - неверный запрос.
                status_code=409,
                # detail=f"Задача с названием {task_data.title} уже существует", # ТЕКСТ ОШИБКИ ЗАМЕНИТЬ! Я не делаю
                # поле title уникальным. В api response нужно вывести что-то другое.
                detail=str(e.orig),  # На время разработки!
            ) from e
        return task

    def get_task(self, task_id):
        """
        Получить информацию о задаче по ее ID.\n.
        -- Если задача не найдена, будет выброшено исключение HTTP 404.
        """
        # try:
        #     task: Task = self.task_repository.get_task(task_id)
        # except TaskNotFoundException as e:
        #     raise HTTPException(status_code=404, detail=f"Задача с ID {task_id} не найдена") from e
        # return task
        task: Task | None = self.task_repository.get_task(task_id)
        if task is None:
            raise TaskNotFoundException()
        return task

    def get_tasks(self) -> list[Task]:
        """
        Получает список задач.\n
        -- Если задлачи не найдены, будет выброшено исключение HTTP 404.
        """
        # try:
        #     tasks: list[Task] = self.task_repository.get_tasks_list()
        # except TaskNotFoundException as e:
        #     raise HTTPException(status_code=404, detail="Задачи не найдены") from e
        # return tasks
        tasks: list[Task] = self.task_repository.get_tasks_list()
        if not tasks:
            raise TaskNotFoundException()
        return tasks

    def update_task(self, task_id, task_data) -> Task:
        """
        Обновляет задачу по ее ID.\n
        -- Если задача не найдена, будет выброшено исключение TaskNotFoundException.
        -- Если пользователь не является владельцем задачи, будет выброшено исключение AccessDeniedException.
        """

        # try:
        #     # Проверяем принадлежность задачи текущему пользователю, чтобы предотвратить несанкционированный доступ.
        #     task: Task = self.task_repository.get_task(task_id)
        #     if task.owner_id != self.current_user_id:
        #         raise HTTPException(status_code=403, detail="Access denied")
        #     # Обновляем задачу с помощью репозитория и сохраняем изменения в базе данных.
        #     task: Task = self.task_repository.update_task(task, task_data.model_dump(exclude_unset=True))
        #     self.db.commit()
        # except TaskNotFoundException as e:
        #     self.db.rollback()
        #     raise HTTPException(status_code=404, detail=f"Задача с ID {task_id} не найдена") from e
        # return task
        task: Task | None = self.task_repository.get_task(task_id)
        if task is None:
            raise TaskNotFoundException()
        if task.owner_id != self.current_user_id:
            raise AccessDeniedException()
        return self.task_repository.update_task(task, task_data.model_dump(exclude_unset=True))

    def delete_task(self, task_id):
        """
        Удаляет существующую задачу по ее идентификатору.\n
        -- Если задача не найдена, будет выброшено исключение .
        -- Если пользователь не является владельцем задачи, будет выброшено исключение AccessDeniedException.
        """

        # try:
        #     # Проверяем принадлежность задачи текущему пользователю, чтобы предотвратить несанкционированный доступ.
        #     task: Task = self.task_repository.get_task(task_id)
        #     if task.owner_id != self.current_user_id:
        #         raise HTTPException(status_code=403, detail="Access denied")
        #     # Удаляем задачу с помощью репозитория и сохраняем изменения в базе данных.
        #     res: bool = self.task_repository.delete_task(task)
        #     self.db.commit()
        # except TaskNotFoundException as e:
        #     self.db.rollback()
        #     raise HTTPException(status_code=404, detail=f"Задача с ID {task_id} не найдена") from e
        # return res
        task: Task | None = self.task_repository.get_task(task_id)
        if task is None:
            raise TaskNotFoundException()
        if task.owner_id != self.current_user_id:
            raise AccessDeniedException()
        return self.task_repository.delete_task(task)


# Функция для получения сервиса задач с зависимостями.
def get_task_service(
    db: Annotated[Session, Depends(get_db)],
    task_repository: Annotated[TaskRepository, Depends(get_task_repository)],
    current_user: Annotated[User, Depends(get_current_user)],
) -> TaskService:
    """
    Возвращает сервис для управления задачами с зависимостями.
    """
    return TaskService(db=db, task_repository=task_repository, current_user_id=current_user)
