"""
Модуль с эндпоинтами для работы с задачами.
"""

from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException

from app.tasks.exceptions.tasks import AccessDeniedException, TaskNotFoundException
from app.tasks.models.tasks import Task
from app.tasks.schemas.tasks import TaskCreate, TaskReturn
from app.tasks.service.tasks import TaskService, get_task_service

router = APIRouter(prefix="/tasks", tags=["tasks"])


@router.post("/", summary="Создать новую задачу", response_model=TaskReturn)
def create_task(
    task_data: TaskCreate,
    task_service: Annotated[TaskService, Depends(get_task_service)],
):
    """
    Создает новую задачу с предоставленными данными.\n
    -- Если пользователь с таким именем уже существует, будет выброшено исключение HTTP 409.
    """
    # task: Task = task_service.create_task(task_data)
    # return task


@router.get("/{task_id}", summary="Получить задачу по ID", response_model=TaskReturn)
def get_task(
    task_id: int,
    task_service: Annotated[TaskService, Depends(get_task_service)],
):
    """
    Получает задачу по ее ID.
    -- Если задача не найдена, будет выброшено исключение HTTP 404.
    """
    # task: Task = task_service.get_task(task_id)
    # return task
    try:
        task: Task = task_service.get_task(task_id)
    except TaskNotFoundException as e:
        raise HTTPException(status_code=404, detail=f"Задача с ID {task_id} не найдена") from e
    return task


@router.get("/", summary="Получить список всех задач", response_model=list[TaskReturn])
def get_tasks(
    task_service: Annotated[TaskService, Depends(get_task_service)],
):
    """
    Получает список всех задач.\n
    -- Если задач нет, то будет выброшено исключение HTTP 404.
    """
    # tasks: list[Task] = task_service.get_tasks()
    # return tasks
    try:
        tasks: list[Task] = task_service.get_tasks()
    except TaskNotFoundException as e:
        raise HTTPException(status_code=404, detail="Задачи не найдены") from e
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
    -- Если пользователь не является владельцем задачи, будет выброшено исключение HTTP 403.
    """
    # task: Task = task_service.update_task(task_id, task_data)
    # return task
    try:
        task: Task = task_service.update_task(task_id, task_data)
    except TaskNotFoundException as e:
        raise HTTPException(status_code=404, detail=f"Задача с ID {task_id} не найдена") from e
    except AccessDeniedException as e:
        raise HTTPException(status_code=403, detail=f"Доступ к задаче с ID {task_id} запрещен") from e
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
    # response = task_service.delete_task(task_id)
    # return {"deleted": response}
    try:
        response = task_service.delete_task(task_id)
    except TaskNotFoundException as e:
        raise HTTPException(status_code=404, detail=f"Задача с ID {task_id} не найдена") from e
    except AccessDeniedException as e:
        raise HTTPException(status_code=403, detail=f"Доступ к задаче с ID {task_id} запрещен") from e
    return {"deleted": response}
