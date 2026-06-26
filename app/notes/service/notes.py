"""
Сервис для управления заметками. Этот сервис взаимодействует с репозиторием заметок для выполнения операций,
таких как получение информации о заметке, создание новой заметки и удаление существующей заметки.
"""

from typing import Annotated, Any

from fastapi import Depends
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.security import get_current_user
from app.db.database import get_db_session
from app.notes.exceptions.notes import AccessDeniedException, NoteIntegrityException, NoteNotFoundException
from app.notes.models.notes import Note
from app.notes.repository.notes import NoteRepository, get_note_repository
from app.notes.schemas.notes import NoteCreate
from app.users.models.users import User


class NoteService:
    """
    Сервис для управления заметками. Этот сервис взаимодействует с репозиторием заметок для выполнения операций,
    таких как получение информации о заметке, создание новой заметки и удаление существующей заметки.
    """

    def __init__(self, db: Session, note_repository: NoteRepository, current_user_id: int) -> None:
        self.db = db
        self.note_repository = note_repository
        self.current_user_id = current_user_id

    def create_note(self, note_data: NoteCreate) -> Note:
        """
        Создать новую заметку с предоставленными данными.\n
        -- Если заметка с таким ID уже существует, будет выброшено исключение HTTP 409.
        """
        try:
            note_dict: dict[str, Any] = note_data.model_dump()
            note_dict["owner_id"] = self.current_user_id
            note: Note = self.note_repository.create_one(note_dict)
            self.db.commit()
        except IntegrityError as e:
            self.db.rollback()
            raise NoteIntegrityException() from e
        return note

    def get_note(self, note_id: int) -> Note:
        """
        Получить информацию о заметке по ее ID.\n.
        -- Если заметка не найдена, будет выброшено исключение NoteNotFoundException.
        """
        note: Note | None = self.note_repository.get_one_by_id(note_id)
        if note is None:
            raise NoteNotFoundException()
        return note

    def get_notes(self) -> list[Note]:
        """
        Получает список заметок.\n
        -- Если заметки не найдены, будет возвращен пустой список.
        """
        notes: list[Note] = self.note_repository.get_ones_list()
        return notes

    def update_note(self, note_id: int, note_data: NoteCreate) -> Note:
        """
        Обновляет заметку по ее ID.\n
        -- Если заметка не найдена, будет выброшено исключение TaskNotFoundException.
        -- Если пользователь не является владельцем заметки, будет выброшено исключение AccessDeniedException.
        """
        note: Note | None = self.note_repository.get_one_by_id(note_id)
        if note is None:
            raise NoteNotFoundException()
        if note.owner_id != self.current_user_id:
            raise AccessDeniedException()
        updated_note: Note = self.note_repository.update_one(note, note_data.model_dump(exclude_unset=True))
        self.db.commit()
        return updated_note

    def delete_note(self, note_id: int) -> None:
        """
        Удаляет существующую заметку по ее идентификатору.\n
        -- Если заметка не найдена, будет выброшено исключение NoteNotFoundException.
        -- Если пользователь не является владельцем заметки, будет выброшено исключение AccessDeniedException.
        """
        note: Note | None = self.note_repository.get_one_by_id(note_id)
        if note is None:
            raise NoteNotFoundException()
        if note.owner_id != self.current_user_id:
            raise AccessDeniedException()
        self.note_repository.delete_one(note)
        self.db.commit()


# Функция для получения сервиса заметок с зависимостями.
def get_note_service(
    db: Annotated[Session, Depends(get_db_session)],
    note_repository: Annotated[NoteRepository, Depends(get_note_repository)],
    current_user: Annotated[User, Depends(get_current_user)],
) -> NoteService:
    """
    Возвращает сервис для управления заметками с зависимостями.
    """
    return NoteService(db=db, note_repository=note_repository, current_user_id=current_user)
