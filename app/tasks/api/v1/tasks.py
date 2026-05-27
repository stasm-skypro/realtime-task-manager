"""
Модуль с эндпоинтами для работы с задачами.
"""

from typing import Annotated

from fastapi import APIRouter, Depends

from app.tasks.models.tasks import Task
from app.tasks.schemas.tasks import TaskCreate
from app.tasks.service.tasks import TaskService, get_task_service

router = APIRouter(prefix="/tasks", tags=["tasks"])


@router.post("/", summary="Создать новую задачу")
def create_task(
    task_data: TaskCreate,
    task_service: Annotated[TaskService, Depends(get_task_service)],
):
    """
    Создает новую задачу с предоставленными данными.\n
    -- Если пользователь с таким именем уже существует, будет выброшено исключение HTTP 409.
    """
    task: Task = task_service.create_task(task_data)
    return {"id": task.id, "title": task.title}


@router.get("/{task_id}", summary="Получить задачу по ID")
def get_task(
    task_id: int,
    task_service: Annotated[TaskService, Depends(get_task_service)],
):
    """
    Получает задачу по ее ID.
    -- Если задача не найдена, будет выброшено исключение HTTP 404.
    """
    task: Task = task_service.get_task(task_id)
    return {"id": task.id, "title": task.title}


@router.get("/", summary="Получить список всех задач")
def get_tasks(
    task_service: Annotated[TaskService, Depends(get_task_service)],
):
    """
    Получает список всех задач.\n
    -- Если задач нет, то будет выброшено исключение HTTP 404.
    """
    tasks: list[Task] = task_service.get_tasks()
    return {"tasks list": tasks}


@router.put("/{task_id}", summary="Обновить задачу по ID")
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
    return {"id": task.id, "title": task.title}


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
