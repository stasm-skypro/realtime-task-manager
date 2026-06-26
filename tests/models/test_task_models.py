"""
Модуль для тестирования pydantic-схем задач.
"""

from datetime import datetime

import pytest


@pytest.mark.parametrize(
    "title", ["Test Task", "test task", "Test   Task", "Task 1", "task1", "tEst taSk", "A", "Задача"]
)
def test_task_create_success(title: str) -> None:
    """Проверяет, что схема валидации работает корректно."""
    from app.tasks.schemas.tasks import TaskCreate

    task_data = {
        "title": title,
        "description": "This is a test task.",
        "completed": False,
        "assigned_to_id": 1,
        "deadline": datetime.strptime("2024-12-31T23:59:59", "%Y-%m-%dT%H:%M:%S"),
        "priority": 1,
    }
    task = TaskCreate(**task_data)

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
    """Проверяет, что схема валидации выбрасывает ошибку при несоответствии названия паттерну."""
    from pydantic import ValidationError

    from app.tasks.schemas.tasks import TaskCreate

    # Пытаемся создать задачу с недопустимым названием
    with pytest.raises(ValidationError) as exc_info:
        TaskCreate(
            title=title,
            description="This task has an invalid title.",
            completed=False,
            assigned_to_id=1,
            deadline=datetime.strptime("2024-12-31T23:59:59", "%Y-%m-%dT%H:%M:%S"),
            priority=1,
        )

    assert "String should match pattern" in str(exc_info.value)


def test_task_create_zero_title() -> None:
    """Проверяет, что схема валидации выбрасывает ошибку при пустом названии."""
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
    """Проверяет, что схема валидации выбрасывает ошибку при превышении длины названия."""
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
