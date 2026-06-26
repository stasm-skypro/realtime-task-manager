"""
Модуль с эндпоинтами для работы с задачами.
"""

from typing import Annotated

from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException, WebSocket, WebSocketDisconnect

from app.common.websocket import ModelConnectionManager
from app.tasks.exceptions.tasks import AccessDeniedException, TaskIntegrityException, TaskNotFoundException
from app.tasks.models.tasks import Task
from app.tasks.schemas.tasks import TaskCreate, TaskReturn
from app.tasks.service.tasks import TaskService, get_task_service

router = APIRouter(prefix="/tasks", tags=["tasks"])
task_ws_manager = ModelConnectionManager()


def create_task_event(event: str, task: Task) -> dict:
    """
    Превращает SQLAlchemy-модель задачи в JSON-событие для WebSocket-клиентов.
    """
    return {
        "event": event,
        "task": TaskReturn.model_validate(task).model_dump(mode="json"),
    }


@router.websocket("/ws")
async def task_updates_ws(websocket: WebSocket) -> None:
    """
    WebSocket-канал обновлений задач.

    Клиент подключается к /api/v1/tasks/ws и получает события task_created,
    task_updated и task_deleted.
    """
    await task_ws_manager.connect(websocket)
    try:
        while True:
            await websocket.receive_text()
    except WebSocketDisconnect:
        task_ws_manager.disconnect(websocket)


@router.post("/", summary="Создать новую задачу", response_model=TaskReturn)
def create_task(
    task_data: TaskCreate,
    task_service: Annotated[TaskService, Depends(get_task_service)],
    background_tasks: BackgroundTasks,
) -> Task:
    """
    Создает новую задачу с предоставленными данными.\n
    -- Если пользователь с таким именем уже существует, будет выброшено исключение HTTP 409.
    """
    try:
        task: Task = task_service.create_task(task_data)
    except TaskIntegrityException as e:
        raise HTTPException(status_code=409, detail="Задача с таким названием уже существует") from e
    background_tasks.add_task(task_ws_manager.broadcast, create_task_event("task_created", task))
    return task


@router.get("/{task_id}", summary="Получить задачу по ID", response_model=TaskReturn)
def get_task(
    task_id: int,
    task_service: Annotated[TaskService, Depends(get_task_service)],
) -> Task:
    """
    Получает задачу по ее ID.
    -- Если задача не найдена, будет выброшено исключение HTTP 404.
    """
    try:
        task: Task = task_service.get_task(task_id)
    except TaskNotFoundException as e:
        raise HTTPException(status_code=404, detail=f"Задача с ID {task_id} не найдена") from e
    return task


@router.get("/", summary="Получить список всех задач", response_model=list[TaskReturn])
def get_tasks(
    task_service: Annotated[TaskService, Depends(get_task_service)],
) -> list[Task]:
    """
    Получает список всех задач.\n
    -- Если задач нет, то будет возращен пустой список.
    """
    tasks: list[Task] = task_service.get_tasks()
    return tasks


@router.put("/{task_id}", summary="Обновить задачу по ID", response_model=TaskReturn)
def update_task(
    task_id: int,
    task_data: TaskCreate,
    task_service: Annotated[TaskService, Depends(get_task_service)],
    background_tasks: BackgroundTasks,
) -> Task:
    """
    Обновляет задачу по ее ID.\n
    -- Если задача не найдена, будет выброшено исключение HTTP 404.
    -- Если пользователь не является владельцем задачи, будет выброшено исключение HTTP 403.
    """
    try:
        task: Task = task_service.update_task(task_id, task_data)
    except TaskNotFoundException as e:
        raise HTTPException(status_code=404, detail=f"Задача с ID {task_id} не найдена") from e
    except AccessDeniedException as e:
        raise HTTPException(status_code=403, detail=f"Доступ к задаче с ID {task_id} запрещен") from e
    background_tasks.add_task(task_ws_manager.broadcast, create_task_event("task_updated", task))
    return task


@router.delete("/{task_id}", summary="Удалить задачу по ID")
def delete_task(
    task_id: int,
    task_service: Annotated[TaskService, Depends(get_task_service)],
    background_tasks: BackgroundTasks,
) -> None:
    """
    Удаляет задачу по ее ID.\n
    -- Если задача не найдена, будет выброшено исключение HTTP 404.
    -- Если пользователь не является владельцем задачи, будет выброшено исключение HTTP 403.
    """
    try:
        resp = task_service.delete_task(task_id)
    except TaskNotFoundException as e:
        raise HTTPException(status_code=404, detail=f"Задача с ID {task_id} не найдена") from e
    except AccessDeniedException as e:
        raise HTTPException(status_code=403, detail=f"Доступ к задаче с ID {task_id} запрещен") from e
    background_tasks.add_task(task_ws_manager.broadcast, {"event": "task_deleted", "task_id": task_id})
    return resp
