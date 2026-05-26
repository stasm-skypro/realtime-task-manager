"""
Репозиторий для работы с пользователями. Содержит методы для получения, создания и удаления пользователей из базы
данных.
"""

from sqlalchemy.orm import Session

from app.users.exceptions.user import UserNotFoundException
from app.users.models.users import User


class UserRepository:
    def __init__(self, db: Session):
        self.db = db

    def get_user_by_id(self, user_id) -> User:
        stmt = self.db.query(User).filter(User.id == user_id)
        user: User | None = self.db.scalar(stmt)
        if user is None:
            raise UserNotFoundException(f"Пользователь с id {user_id} не найден")
        return user

    def get_user_by_username(self, username) -> User:
        stmt = self.db.query(User).filter(User.username == username)
        user: User | None = self.db.scalar(stmt)
        if user is None:
            raise UserNotFoundException(f"Пользователь с username {username} не найден")
        return user

    def create_user(self, user_data) -> User:
        new_user = User(**user_data)
        self.db.add(new_user)
        self.db.flush()  # commit будет выполнен в сервисе, чтобы можно было откатить транзакцию при ошибке
        return new_user

    def delete_user(self, user_id) -> bool:
        user = self.get_user_by_id(user_id)
        if user:
            self.db.delete(user)
            self.db.flush()  # commit будет выполнен в сервисе, чтобы можно было откатить транзакцию при ошибке
            return True
        return False


def get_user_repository(db: Session) -> UserRepository:
    """
    Возвращает репозиторий пользователей для работы с базой данных.
    """
    return UserRepository(db)
