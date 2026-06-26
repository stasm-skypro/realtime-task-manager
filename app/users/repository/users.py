"""
Репозиторий для работы с пользователями. Содержит методы для получения, создания и удаления пользователей из базы
данных.
"""

from typing import Annotated

from fastapi import Depends
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.common.repository import BaseRepository
from app.db.database import get_db_session
from app.users.models.users import User


class UserRepository(BaseRepository):
    """
    Репозиторий для работы с пользователями. Содержит методы для получения, создания и удаления пользователей из базы
    данных.
    """

    def __init__(self, db: Session) -> None:
        super().__init__(db, User)

    def get_user_by_username(self, username: str) -> User | None:
        """
        Получает пользователя по его имени пользователя.
        """
        stmt = select(User).where(User.username == username)
        user: User | None = self.db.scalar(stmt)
        return user


# Функция для получения репозитория пользователей с зависимостями.
def get_user_repository(db: Annotated[Session, Depends(get_db_session)]) -> UserRepository:
    """
    Возвращает репозиторий пользователей для работы с базой данных.
    """
    return UserRepository(db)
