"""
Модуль для тестирования pydantic-схем заметок.
"""

import pytest
from sqlalchemy.orm.session import Session


@pytest.mark.parametrize(
    "title", ["Test Note", "test note", "Test   Note", "Note 1", "note1", "tEst noTe", "A", "Заметка"]
)
def test_note_create_success(test_db: Session, title: str) -> None:
    """Проверяет, что схема валидации работает корректно."""
    from app.notes.schemas.notes import NoteCreate

    # Создаем тестовую задачу
    note_data = {
        "title": title,
        "content": "This is a test note.",
        "rate": 1,
    }
    note = NoteCreate(**note_data)

    assert note.title == title
    assert note.content == "This is a test note."
    assert note.rate == 1


@pytest.mark.parametrize(
    "title",
    [
        "!ote",
        "#ote",
        "not!",
        "not#",
        "no!e",
        "no#e",
        "@ote",
        "n$te",
        "n%te",
        "^note",
        "not&",
        "n*te",
        "no(e)",
        "no-te",
    ],
)
def test_note_create_invalid_title(title: str) -> None:
    """Проверяет, что схема валидации выбрасывает ошибку при несоответствии названия паттерну."""
    from pydantic import ValidationError

    from app.notes.schemas.notes import NoteCreate

    # Пытаемся создать задачу с недопустимым названием
    with pytest.raises(ValidationError) as exc_info:
        NoteCreate(
            title=title,
            content="This task has an invalid title.",
            rate=1,
        )

    assert "String should match pattern" in str(exc_info.value)


def test_note_create_zero_title() -> None:
    """Проверяет, что схема валидации выбрасывает ошибку при пустом названии."""
    from pydantic import ValidationError

    from app.notes.schemas.notes import NoteCreate

    # Пытаемся создать задачу с недопустимым названием
    with pytest.raises(ValidationError) as exc_info:
        NoteCreate(
            title="",
            content="String should have at least 1 character",
            rate=1,
        )

    assert "String should have at least 1 character" in str(exc_info.value)


def test_note_create_title_invalid_length() -> None:
    """Проверяет, что схема валидации выбрасывает ошибку при превышении длины названия."""
    from pydantic import ValidationError

    from app.notes.schemas.notes import NoteCreate

    with pytest.raises(ValidationError) as exc_info:
        NoteCreate(
            title="Test Title with length greater than 30",
            content="This task has an invalid title.",
            rate=1,
        )

    assert "String should have at most 30 characters" in str(exc_info.value)


@pytest.mark.parametrize("rate", [0, 1, 2, 3, 4, 5])
def test_note_valid_rate(rate: int):
    """Проверяет, что схема валидации работает корректно."""
    from app.notes.schemas.notes import NoteCreate

    note = NoteCreate(
        title="Test Title",
        content="This task has a valid rate.",
        rate=rate,
    )

    assert note.rate == rate


@pytest.mark.parametrize("rate", [-1, 6, 10, 100])
def test_note_create_invalid_rate(rate: int) -> None:
    """Проверяет, что схема валидации выбрасывает ошибку при некорректном значении рейтинга."""
    from pydantic import ValidationError

    from app.notes.schemas.notes import NoteCreate

    with pytest.raises(ValidationError) as exc_info:
        NoteCreate(
            title="Test Title",
            content="This task has an invalid rate.",
            rate=rate,
        )

    errors = exc_info.value.errors()

    assert errors[0]["loc"] == ("rate",)
    assert errors[0]["type"] in ["less_than_equal", "greater_than_equal"]
