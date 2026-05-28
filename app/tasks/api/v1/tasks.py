"""
Модуль с эндпоинтами для работы с задачами.
"""

from typing import Annotated

from fastapi import APIRouter, Depends

from app.core.security import get_current_user
from app.tasks.models.tasks import Task
from app.tasks.schemas.tasks import TaskCreate, TaskReturn
from app.tasks.service.tasks import TaskService, get_task_service
from app.users.models.users import User

router = APIRouter(prefix="/tasks", tags=["tasks"])


@router.post("/", summary="Создать новую задачу", response_model=TaskReturn)
def create_task(
    task_data: TaskCreate,
    task_service: Annotated[TaskService, Depends(get_task_service)],
    current_user: Annotated[User, Depends(get_current_user)],
):
    """
    Создает новую задачу с предоставленными данными.\n
    -- Если пользователь с таким именем уже существует, будет выброшено исключение HTTP 409.
    """
    if current_user is not None:
        task: Task = task_service.create_task(task_data, current_user)
    return task


@router.get("/{task_id}", summary="Получить задачу по ID", response_model=TaskReturn)
def get_task(
    task_id: int,
    task_service: Annotated[TaskService, Depends(get_task_service)],
):
    """
    Получает задачу по ее ID.
    -- Если задача не найдена, будет выброшено исключение HTTP 404.
    """
    task: Task = task_service.get_task(task_id)
    return task


@router.get("/", summary="Получить список всех задач", response_model=list[TaskReturn])
def get_tasks(
    task_service: Annotated[TaskService, Depends(get_task_service)],
):
    """
    Получает список всех задач.\n
    -- Если задач нет, то будет выброшено исключение HTTP 404.
    """
    tasks: list[Task] = task_service.get_tasks()
    return tasks


@router.put("/{task_id}", summary="Обновить задачу по ID", response_model=TaskReturn)
def update_task(
    task_id: int,
    task_data: TaskCreate,
    task_service: Annotated[TaskService, Depends(get_task_service)],
):
    """
    Обновляет задачу по ее ID.\n
    -- Если задача не найдена, будет выброшено исключение HTTP 404.
    """
    task: Task = task_service.update_task(task_id, task_data)
    return task


@router.delete("/{task_id}", summary="Удалить задачу по ID")
def delete_task(
    task_id: int,
    task_service: Annotated[TaskService, Depends(get_task_service)],
):
    """
    Удаляет задачу по ее ID.\n
    -- Если задача не найдена, будет выброшено исключение HTTP 404.
    """
    response = task_service.delete_task(task_id)
    return {"deleted": response}
