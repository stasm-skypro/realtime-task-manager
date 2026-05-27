"""
Сервис для управления задачами. Этот сервис взаимодействует с репозиторием задач для выполнения операций,
таких как получение информации о задаче, создание новой задачи и удаление существующей задачи.
"""


class TaskService:
    """
    Сервис для управления задачами. Этот сервис взаимодействует с репозиторием задач для выполнения операций,
    таких как получение информации о задаче, создание новой задачи и удаление существующей задачи.
    """

    def __init__(self, task_repository):
        self.task_repository = task_repository

    def get_task(self, task_id):
        """Получить информацию о задаче по ее идентификатору."""
        return self.task_repository.get_task(task_id)

    def create_task(self, task_data):
        """Создать новую задачу с предоставленными данными."""
        return self.task_repository.create_task(task_data)

    def delete_task(self, task_id):
        """Удалить существующую задачу по ее идентификатору."""
        return self.task_repository.delete_task(task_id)
