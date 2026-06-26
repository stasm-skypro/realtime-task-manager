"""Основной файл приложения FastAPI.

Инициализирует приложение FastAPI, подключает маршрутизаторы для задач, пользователей и заметок,
а также создает таблицы базы данных при запуске."""

from fastapi import FastAPI

from app.db.database import engine
from app.notes.api.v1.notes import router as notes_router
from app.tasks.api.v1.tasks import router as tasks_router
from app.users.api.v1.users import router as users_router
from app.users.models.users import Base

app = FastAPI()
app.include_router(tasks_router, prefix="/api/v1", tags=["tasks"])
app.include_router(users_router, prefix="/api/v1", tags=["users"])
app.include_router(notes_router, prefix="/api/v1", tags=["notes"])

Base.metadata.create_all(bind=engine)

if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="0.0.0.0", port=8000)
