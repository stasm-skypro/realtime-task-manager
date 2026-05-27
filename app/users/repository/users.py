"""
Репозиторий для работы с пользователями. Содержит методы для получения, создания и удаления пользователей из базы
данных.
"""

from typing import Annotated

from fastapi import Depends
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db.database import get_db
from app.users.exceptions.user import UserNotFoundException
from app.users.models.users import User


class UserRepository:
    """
    Репозиторий для работы с пользователями. Содержит методы для получения, создания и удаления пользователей из базы
    данных.
    """

    def __init__(self, db: Session):
        self.db = db

    def create_user(self, user_data: dict) -> User:
        new_user = User(**user_data)
        self.db.add(new_user)
        self.db.flush()  # commit будет выполнен в сервисе, чтобы можно было откатить транзакцию при ошибке
        return new_user

    def get_user_by_username(self, username) -> User:
        stmt = select(User).where(User.username == username)
        user: User | None = self.db.scalar(stmt)
        if user is None:
            raise UserNotFoundException(f"Пользователь с username {username} не найден")
        return user

    def get_user_by_id(self, user_id) -> User:
        stmt = select(User).where(User.id == user_id)
        user: User | None = self.db.scalar(stmt)
        if user is None:
            raise UserNotFoundException(f"Пользователь с id {user_id} не найден")
        return user

    def get_users_list(self) -> list[User]:
        stmt = select(User)
        users: list[User] = list(self.db.scalars(stmt).all())
        if not users:
            raise UserNotFoundException("Пользователи не найдены.")
        return users

    def delete_user(self, user_id) -> bool:
        user = self.get_user_by_id(user_id)
        if user is None:
            raise UserNotFoundException(f"Пользователь с id {user_id} не найден")
        self.db.delete(user)
        self.db.flush()  # commit будет выполнен в сервисе, чтобы можно было откатить транзакцию при ошибке
        return True


# Функция для получения репозитория пользователей с зависимостями.
def get_user_repository(db: Annotated[Session, Depends(get_db)]) -> UserRepository:
    """
    Возвращает репозиторий пользователей для работы с базой данных.
    """
    return UserRepository(db)
