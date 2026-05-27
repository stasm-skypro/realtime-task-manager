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
def get_tasks():
    """
    Получает список всех задач.\n
    """
    return {"message": "Список задач получен"}


@router.put("/{task_id}", summary="Обновить задачу по ID")
def update_task(task_id: int):
    """
    Обновляет задачу по ее ID.
    """
    return {"task_id": task_id, "message": "Задача обновлена"}


@router.delete("/{task_id}", summary="Удалить задачу по ID")
def delete_task(task_id: int):
    """
    Удаляет задачу по ее ID.
    """
    return {"task_id": task_id, "message": "Задача удалена"}
