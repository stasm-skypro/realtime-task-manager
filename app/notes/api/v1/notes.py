"""
Модуль с эндпоинтами для работы с заметками.
"""

from typing import Annotated

from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException, WebSocket, WebSocketDisconnect

from app.common.websocket import ModelConnectionManager
from app.notes.exceptions.notes import AccessDeniedException, NoteIntegrityException, NoteNotFoundException
from app.notes.models.notes import Note
from app.notes.schemas.notes import NoteCreate, NoteReturn
from app.notes.service.notes import NoteService, get_note_service

router = APIRouter(prefix="/notes", tags=["notes"])
note_ws_manager = ModelConnectionManager()


def create_note_event(event: str, note: Note) -> dict:
    """
    Превращает SQLAlchemy-модель заметки в JSON-событие для WebSocket-клиентов.
    """
    return {
        "event": event,
        "note": NoteReturn.model_validate(note).model_dump(mode="json"),
    }


@router.websocket("/ws")
async def note_updates_ws(websocket: WebSocket) -> None:
    """
    WebSocket-канал обновлений заметок.

    Клиент подключается к /api/v1/notes/ws и получает события note_created,
    note_updated и note_deleted.
    """
    await note_ws_manager.connect(websocket)
    try:
        while True:
            await websocket.receive_text()
    except WebSocketDisconnect:
        note_ws_manager.disconnect(websocket)


@router.post("/", summary="Создать новую заметку", response_model=NoteReturn)
def create_task(
    note_data: NoteCreate,
    note_service: Annotated[NoteService, Depends(get_note_service)],
    background_tasks: BackgroundTasks,
) -> Note:
    """
    Создает новую заметку с предоставленными данными.\n
    -- Если заметка с таким названием уже существует, будет выброшено исключение HTTP 409.
    """
    try:
        note: Note = note_service.create_note(note_data)
    except NoteIntegrityException as e:
        raise HTTPException(status_code=409, detail="Заметка с таким названием уже существует") from e
    background_tasks.add_task(note_ws_manager.broadcast, create_note_event("note_created", note))
    return note


@router.get("/{note_id}", summary="Получить заметку по ID", response_model=NoteReturn)
def get_note(
    note_id: int,
    note_service: Annotated[NoteService, Depends(get_note_service)],
) -> Note:
    """
    Получает заметку по ее ID.
    -- Если заметка не найдена, будет выброшено исключение HTTP 404.
    """
    try:
        note: Note = note_service.get_note(note_id)
    except NoteNotFoundException as e:
        raise HTTPException(status_code=404, detail=f"Заметка с ID {note_id} не найдена") from e
    return note


@router.get("/", summary="Получить список всех заметок", response_model=list[NoteReturn])
def get_notes(
    note_service: Annotated[NoteService, Depends(get_note_service)],
) -> list[Note]:
    """
    Получает список всех заметок.\n
    -- Если заметок нет, то будет возращен пустой список.
    """
    notes: list[Note] = note_service.get_notes()
    return notes


@router.put("/{note_id}", summary="Обновить заметку по ID", response_model=NoteReturn)
def update_task(
    note_id: int,
    note_data: NoteCreate,
    note_service: Annotated[NoteService, Depends(get_note_service)],
    background_tasks: BackgroundTasks,
) -> Note:
    """
    Обновляет заметку по ее ID.\n
    -- Если заметка не найдена, будет выброшено исключение HTTP 404.
    -- Если пользователь не является владельцем заметки, будет выброшено исключение HTTP 403.
    """
    try:
        note: Note = note_service.update_note(note_id, note_data)
    except NoteNotFoundException as e:
        raise HTTPException(status_code=404, detail=f"Заметка с ID {note_id} не найдена") from e
    except AccessDeniedException as e:
        raise HTTPException(status_code=403, detail=f"Доступ к заметке с ID {note_id} запрещен") from e
    background_tasks.add_task(note_ws_manager.broadcast, create_note_event("note_updated", note))
    return note


@router.delete("/{note_id}", summary="Удалить заметку по ID")
def delete_note(
    note_id: int,
    note_service: Annotated[NoteService, Depends(get_note_service)],
    background_tasks: BackgroundTasks,
) -> None:
    """
    Удаляет заметку по ее ID.\n
    -- Если заметка не найдена, будет выброшено исключение HTTP 404.
    -- Если пользователь не является владельцем заметки, будет выброшено исключение HTTP 403.
    """
    try:
        resp = note_service.delete_note(note_id)
    except NoteNotFoundException as e:
        raise HTTPException(status_code=404, detail=f"Заметка с ID {note_id} не найдена") from e
    except AccessDeniedException as e:
        raise HTTPException(status_code=403, detail=f"Доступ к заметке с ID {note_id} запрещен") from e
    background_tasks.add_task(note_ws_manager.broadcast, {"event": "note_deleted", "note_id": note_id})
    return resp
