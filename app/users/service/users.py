"""
Сервис для управления пользователями. Этот сервис взаимодействует с репозиторием пользователей для выполнения операций,
таких как получение информации о пользователе, создание нового пользователя и удаление существующего пользователя.
"""

from app.users.repository.users import UserRepository


class UserService:
    def __init__(self, user_repository: UserRepository):
        self.user_repository = user_repository

    def get_user(self, user_id):
        return self.user_repository.get_user_by_id(user_id)

    def create_user(self, user_data):
        return self.user_repository.create_user(user_data)

    def delete_user(self, user_id):
        return self.user_repository.delete_user(user_id)
