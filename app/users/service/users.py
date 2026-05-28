"""
Сервис для управления пользователями. Этот сервис взаимодействует с репозиторием пользователей для выполнения операций,
таких как получение информации о пользователе, создание нового пользователя и удаление существующего пользователя.
"""

from typing import Annotated

from fastapi import Depends, HTTPException
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.db.database import get_db
from app.users.exceptions.user import UserNotFoundException
from app.users.models.users import User
from app.users.repository.users import UserRepository, get_user_repository


class UserService:
    """
    Сервис для управления пользователями. Этот сервис взаимодействует с репозиторием пользователей для выполнения
    операций, таких как получение информации о пользователе, создание нового пользователя и удаление существующего
    пользователя.
    """

    def __init__(self, db: Session, user_repository: UserRepository):
        self.db = db
        self.user_repository = user_repository

    def create_user(self, user_data) -> User:
        """
        Создать нового пользователя с предоставленными данными.\n
        -- Если пользователь с таким ID уже существует, будет выброшено исключение HTTP 409.
        """
        try:
            user: User = self.user_repository.create_user(user_data.model_dump(exclude={"password_confirm"}))
            self.db.commit()
        except IntegrityError as e:
            self.db.rollback()
            raise HTTPException(
                # Выбрасывваем именно 409, потому что 409 - это конфликт состояния ресурса, а 400 - неверный запрос.
                status_code=409,
                detail=f"Пользователь с именем {user_data.username} уже существует",
            ) from e
        return user

    def get_user(self, user_id) -> User:
        """
        Получить информацию о пользователе по его ID.\n
        -- Если пользователь не найден, будет выброшено исключение HTTP 404.
        """
        try:
            user: User = self.user_repository.get_user_by_id(user_id)
        except UserNotFoundException as e:
            raise HTTPException(status_code=404, detail=f"Пользователь с ID {user_id} не найден") from e
        return user

    def get_user_by_name(self, username) -> User:
        """
        Получить информацию о пользователе по его имени.\n
        -- Если пользователь не найден, будет выброшено исключение HTTP 404.
        """
        try:
            user: User = self.user_repository.get_user_by_username(username)
        except UserNotFoundException as e:
            raise HTTPException(status_code=404, detail=f"Пользователь с ID {username} не найден") from e
        return user

    def get_users(self) -> list[User]:
        """
        Получить список пользователей.\n
        -- Если пользователи не найдены, будет выброшено исключение HTTP 404.
        """
        try:
            users: list[User] = self.user_repository.get_users_list()
        except UserNotFoundException as e:
            raise HTTPException(status_code=404, detail="Пользователи не найдены") from e
        return users

    def delete_user(self, user_id) -> bool:
        """
        Удалить пользователя по его ID.\n
        -- Если пользователь не найден, будет выброшено исключение HTTP 404.
        """
        try:
            res: bool = self.user_repository.delete_user(user_id)
            self.db.commit()
        except UserNotFoundException as e:
            self.db.rollback()
            raise HTTPException(status_code=404, detail=f"Пользователь с id {user_id} не найден") from e
        return res


# Функция для получения сервиса пользователей с зависимостями.
def get_user_service(
    db: Annotated[Session, Depends(get_db)],
    user_repository: Annotated[UserRepository, Depends(get_user_repository)],
) -> UserService:
    """
    Возвращает сервис пользователей для работы с репозиторием.
    """
    return UserService(db=db, user_repository=user_repository)
