"""
Сервис для управления пользователями. Этот сервис взаимодействует с репозиторием пользователей для выполнения операций,
таких как получение информации о пользователе, создание нового пользователя и удаление существующего пользователя.
"""

from fastapi import Depends, HTTPException

from app.users.repository.users import UserRepository, get_user_repository


class UserService:
    def __init__(self, user_repository: UserRepository = Depends(get_user_repository)):
        self.user_repository = user_repository

    def get_user(self, user_id):
        """
        Получить информацию о пользователе по его ID.\n
        -- Если пользователь не найден, будет выброшено исключение HTTP 404.
        """
        user = self.user_repository.get_user_by_id(user_id)
        if not user:
            raise HTTPException(status_code=404, detail=f"Пользователь с id {user_id} не найден")
        return user

    def create_user(self, user_data):
        """
        Создать нового пользователя с предоставленными данными.\n
        -- Если пользователь с таким именем уже существует, будет выброшено исключение HTTP 400.
        """
        username = user_data.get("username")
        if self.user_repository.get_user_by_username(username):
            raise HTTPException(status_code=400, detail=f"Пользователь с именем {username} уже существует")
        return self.user_repository.create_user(user_data)

    def delete_user(self, user_id):
        """
        Удалить пользователя по его ID.\n
        -- Если пользователь не найден, будет выброшено исключение HTTP 404.
        """
        user = self.user_repository.get_user_by_id(user_id)
        if not user:
            raise HTTPException(status_code=404, detail=f"Пользователь с id {user_id} не найден")
        return self.user_repository.delete_user(user_id)


def get_user_service(user_repository: UserRepository) -> UserService:
    """
    Возвращает сервис пользователей для работы с репозиторием.
    """
    return UserService(user_repository)
