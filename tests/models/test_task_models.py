"""
Модуль для тестирования pydantic-схем задач.
"""

from datetime import datetime

import pytest
from sqlalchemy.orm import Session


@pytest.mark.parametrize(
    "title", ["Test Task", "test task", "Test   Task", "Task 1", "task1", "tEst taSk", "A", "Задача"]
)
def test_task_create_success(test_db: Session, title: str) -> None:
    """Тест для создания задачи."""
    from app.tasks.models.tasks import Task
    from app.tasks.schemas.tasks import TaskCreate

    # Создаем тестовую задачу
    task_data = TaskCreate(
        title=title,
        description="This is a test task.",
        completed=False,
        assigned_to_id=1,
        deadline=datetime.strptime("2024-12-31T23:59:59", "%Y-%m-%dT%H:%M:%S"),
        priority=1,
    )
    task_dict = task_data.model_dump()
    task_dict["owner_id"] = 1  # Устанавливаем owner_id для теста
    task = Task(**task_dict)
    test_db.add(task)
    test_db.commit()
    test_db.refresh(task)

    # Проверяем, что задача была создана
    assert task.id is not None
    assert task.owner_id is not None
    assert task.title == title
    assert task.description == "This is a test task."
    assert task.completed is False
    assert task.assigned_to_id == 1
    assert task.deadline == datetime.strptime("2024-12-31T23:59:59", "%Y-%m-%dT%H:%M:%S")
    assert task.priority == 1


@pytest.mark.parametrize(
    "title",
    ["!ask", "#ask", "tas!", "tas#", "ta!k", "ta#k", "@ask", "t$sk", "t%sk", "^ask", "tas&", "t*sk", "ta(k", "no-ask"],
)
def test_task_create_invalid_title(title: str) -> None:
    """Тест для создания задачи с недопустимым названием."""
    from pydantic import ValidationError

    from app.tasks.schemas.tasks import TaskCreate

    # Пытаемся создать задачу с недопустимым названием
    with pytest.raises(ValidationError) as exc_info:
        TaskCreate(
            title="Invalid Title#!",
            description="This task has an invalid title.",
            completed=False,
            assigned_to_id=1,
            deadline=datetime.strptime("2024-12-31T23:59:59", "%Y-%m-%dT%H:%M:%S"),
            priority=1,
        )

    assert "String should match pattern" in str(exc_info.value)


def test_task_create_zero_title() -> None:
    """Тест для создания задачи с пустым наименованием."""
    from pydantic import ValidationError

    from app.tasks.schemas.tasks import TaskCreate

    # Пытаемся создать задачу с недопустимым названием
    with pytest.raises(ValidationError) as exc_info:
        TaskCreate(
            title="",
            description="String should have at least 1 character.",
            completed=False,
            assigned_to_id=1,
            deadline=datetime.strptime("2024-12-31T23:59:59", "%Y-%m-%dT%H:%M:%S"),
            priority=1,
        )

        assert "String should have at least 1 character" in str(exc_info.value)


def test_note_create_title_invalid_length() -> None:
    """Тест для создания задачи с наименованием большой длины."""
    from pydantic import ValidationError

    from app.tasks.schemas.tasks import TaskCreate

    with pytest.raises(ValidationError) as exc_info:
        TaskCreate(
            title="Test Title with length greater than 30",
            description="String should have at least 1 character.",
            completed=False,
            assigned_to_id=1,
            deadline=datetime.strptime("2024-12-31T23:59:59", "%Y-%m-%dT%H:%M:%S"),
            priority=1,
        )

    assert "String should have at most 30 characters" in str(exc_info.value)
