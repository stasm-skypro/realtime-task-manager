"""
Модуль с эндпоинтами для работы с задачами.
"""

from fastapi import APIRouter

router = APIRouter(prefix="/tasks", tags=["tasks"])


@router.post("/", summary="Создать новую задачу")
def create_task():
    """
    Создает новую задачу.
    """
    return {"message": "Задача создана"}


@router.get("/{task_id}", summary="Получить задачу по ID")
def get_task(task_id: int):
    """
    Получает задачу по ее ID.
    """
    return {"task_id": task_id, "message": "Задача получена"}


@router.get("/", summary="Получить список всех задач")
def list_tasks():
    """
    Получает список всех задач.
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
