"""
Сервис для управления пользователями. Этот сервис взаимодействует с репозиторием пользователей для выполнения операций,
таких как получение информации о пользователе, создание нового пользователя и удаление существующего пользователя.
"""

from typing import Annotated

from fastapi import Depends
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.db.database import get_db_session
from app.users.exceptions.user import UserIntegrityException, UserNotFoundException
from app.users.models.users import User
from app.users.repository.users import UserRepository, get_user_repository
from app.users.schemas.users import UserCreate


class UserService:
    """
    Сервис для управления пользователями. Этот сервис взаимодействует с репозиторием пользователей для выполнения
    операций, таких как получение информации о пользователе, создание нового пользователя и удаление существующего
    пользователя.
    """

    def __init__(self, db: Session, user_repository: UserRepository):
        self.db = db
        self.user_repository = user_repository

    def create_user(self, user_data: UserCreate) -> User:
        """
        Создать нового пользователя с предоставленными данными.\n
        -- Если пользователь с таким ID уже существует, будет выброшено исключение HTTP 409.
        """
        try:
            user: User = self.user_repository.create_one(user_data.model_dump(exclude={"password_confirm"}))
            self.db.commit()
        except IntegrityError as e:
            self.db.rollback()
            raise UserIntegrityException() from e
        return user

    def get_user(self, user_id: int) -> User:
        """
        Получить информацию о пользователе по его ID.\n
        -- Если пользователь не найден, будет выброшено исключение UserNotFoundException.
        """

        user: User | None = self.user_repository.get_one_by_id(user_id)
        if user is None:
            raise UserNotFoundException()
        return user

    def get_user_by_name(self, username: str) -> User:
        """
        Получить информацию о пользователе по его имени.\n
        -- Если пользователь не найден, будет выброшено исключение UserNotFoundException.
        """
        user: User | None = self.user_repository.get_user_by_username(username)
        if user is None:
            raise UserNotFoundException()
        return user

    def get_users(self) -> list[User]:
        """
        Получить список пользователей.\n
        -- Если пользователи не найдены, будет возращен пустой список.
        """
        users: list[User] = self.user_repository.get_ones_list()
        return users

    def delete_user(self, user_id: int) -> None:
        """
        Удалить пользователя по его ID.\n
        -- Если пользователь не найден, будет выброшено исключение UserNotFoundException.
        """
        user: User | None = self.user_repository.get_one_by_id(user_id)
        if user is None:
            raise UserNotFoundException()
        self.user_repository.delete_one(user)
        self.db.commit()


# Функция для получения сервиса пользователей с зависимостями.
def get_user_service(
    db: Annotated[Session, Depends(get_db_session)],
    user_repository: Annotated[UserRepository, Depends(get_user_repository)],
) -> UserService:
    """
    Возвращает сервис пользователей для работы с репозиторием.
    """
    return UserService(db=db, user_repository=user_repository)
