"""
Репозиторий для работы с пользователями. Содержит методы для получения, создания и удаления пользователей из базы
данных.
"""

from sqlalchemy.orm import Session

from app.users.models.users import User


class UserRepository:
    def __init__(self, db: Session):
        self.db = db

    def get_user_by_id(self, user_id) -> User:
        return self.db.query(User).filter(User.id == user_id).first()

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
