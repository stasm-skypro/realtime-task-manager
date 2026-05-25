"""
Сервис для управления пользователями. Этот сервис взаимодействует с репозиторием пользователей для выполнения операций,
таких как получение информации о пользователе, создание нового пользователя и удаление существующего пользователя.
"""

from fastapi import HTTPException

from app.users.repository.users import UserRepository


class UserService:
    def __init__(self, user_repository: UserRepository):
        self.user_repository = user_repository

    def get_user(self, user_id):
        user = self.user_repository.get_user_by_id(user_id)
        if not user:
            raise HTTPException(status_code=404, detail=f"Пользователь с id {user_id} не найден")
        return user

    def create_user(self, user_data):
        username = user_data.get("username")
        if self.user_repository.get_user_by_username(username):
            raise HTTPException(status_code=400, detail=f"Пользователь с именем {username} уже существует")
        return self.user_repository.create_user(user_data)

    def delete_user(self, user_id):
        user = self.user_repository.get_user_by_id(user_id)
        if not user:
            raise HTTPException(status_code=404, detail=f"Пользователь с id {user_id} не найден")
        return self.user_repository.delete_user(user_id)
