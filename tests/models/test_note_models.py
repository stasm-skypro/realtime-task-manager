"""
Модуль для тестирования pydantic-схем заметок.
"""

import pytest
from sqlalchemy.orm.session import Session


@pytest.mark.parametrize(
    "title", ["Test Note", "test note", "Test   Note", "Note 1", "note1", "tEst noTe", "A", "Заметка"]
)
def test_note_create_success(test_db: Session, title: str) -> None:
    """Тест для создания заметки."""
    from app.notes.models.notes import Note
    from app.notes.schemas.notes import NoteCreate

    # Создаем тестовую задачу
    note_data = NoteCreate(
        title=title,
        content="This is a test note.",
        rate=5,
    )
    note_dict = note_data.model_dump()
    note_dict["owner_id"] = 1  # Устанавливаем owner_id для теста
    note = Note(**note_dict)
    test_db.add(note)
    test_db.commit()
    test_db.refresh(note)

    # Проверяем, что задача была создана
    assert note.id is not None
    assert note.owner_id is not None
    assert note.title == title
    assert note.content == "This is a test note."
    assert note.rate == 5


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
    """Тест для создания заметки с недопустимым названием."""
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
    """Тест для создания заметки с пустым наименованием."""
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


def test_note_create_title_invalid_length():
    """Тест для создания заметки с наименованием большой длинны."""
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
    """Тест для создания заметки с допустимым рейтингом."""
    from app.notes.schemas.notes import NoteCreate

    note = NoteCreate(
        title="Test Title",
        content="This task has a valid rate.",
        rate=rate,
    )

    assert note.rate == rate


@pytest.mark.parametrize("rate", [-1, 6, 10, 100])
def test_note_create_invalid_rate(rate: int):
    """Тест для создания заметки с недопустимым рейтингом."""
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
