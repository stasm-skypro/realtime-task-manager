"""
Модуль с эндпоинтами для работы с задачами.
"""

from typing import Annotated

from fastapi import APIRouter, Depends

from app.tasks.models.tasks import Task
from app.tasks.schemas.tasks import TaskCreate, TaskReturn
from app.tasks.service.tasks import TaskService, get_task_service

router = APIRouter(prefix="/tasks", tags=["tasks"])


class TaskAPI:
    """
    API для работы с задачами. Этот слой взимодействует с сервисом задач для выполнения операций,
    таких как получение информации о задаче, создание новой задачи и удаление существующей задачи.
    """

    def __init__(self, router: APIRouter, task_service: TaskService):
        self.router = router
        self.task_service = task_service

    @router.post("/", summary="Создать новую задачу", response_model=TaskReturn)
    def create_task(
        self,
        task_data: TaskCreate,
    ):
        """
        Создает новую задачу с предоставленными данными.\n
        -- Если пользователь с таким именем уже существует, будет выброшено исключение HTTP 409.
        """
        task: Task = self.task_service.create_task(task_data)
        return task

    @router.get("/{task_id}", summary="Получить задачу по ID", response_model=TaskReturn)
    def get_task(
        self,
        task_id: int,
    ):
        """
        Получает задачу по ее ID.\n
        -- Если задача не найдена, будет выброшено исключение HTTP 404.
        """
        task: Task = self.task_service.get_task(task_id)
        return task

    @router.get("/", summary="Получить список всех задач", response_model=list[TaskReturn])
    def get_tasks(self):
        """
        Получает список всех задач.\n
        -- Если задач нет, то будет выброшено исключение HTTP 404.
        """
        tasks: list[Task] = self.task_service.get_tasks()
        return tasks

    @router.put("/{task_id}", summary="Обновить задачу по ID", response_model=TaskReturn)
    def update_task(
        self,
        task_id: int,
        task_data: TaskCreate,
    ):
        """
        Обновляет задачу по ее ID.\n
        -- Если задача не найдена, будет выброшено исключение HTTP 404.
        """
        task: Task = self.task_service.update_task(task_id, task_data)
        return task

    @router.delete("/{task_id}", summary="Удалить задачу по ID")
    def delete_task(
        self,
        task_id: int,
    ):
        """
        Удаляет задачу по ее ID.\n
        -- Если задача не найдена, будет выброшено исключение HTTP 404.
        """
        response = self.task_service.delete_task(task_id)
        return {"deleted": response}


def get_task_api(
    router: APIRouter,
    task_service: Annotated[TaskService, Depends(get_task_service)],
):
    """
    Возвращает API для работы с задачами с зависимостями.
    """
    return TaskAPI(router=router, task_service=task_service)
