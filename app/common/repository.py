"""
Абстрактный репозиторий для работы с сущностями (моделями данных). Содержит методы для получения, создания и удаления
сущностей из базы данных. Методы получения сущности по имени и наименованию остаются в локальных репозиториях.
"""

from typing import Any, TypeVar

from sqlalchemy import select
from sqlalchemy.orm import Session

ModelType = TypeVar("ModelType")


class BaseRepository[ModelType]:
    """
    Репозиторий для работы с сущностями (моделями данных). Содержит методы для получения, создания и удаления сущностей
    из базы данных.
    """

    def __init__(self, db: Session, model: ModelType) -> None:
        self.db = db
        self.model = model

    def create_one(self, data: dict[str, str]) -> ModelType:
        """
        Создает одну новую сущность в базе данных.
        """
        obj: ModelType = self.model(**data)
        self.db.add(obj)
        self.db.flush()  # commit будет выполнен в сервисе, чтобы можно было откатить транзакцию при ошибке
        return obj

    def get_one_by_id(self, obj_id: int) -> ModelType | None:
        """
        Получает одну сущность по ее идентификатору.
        """
        # Можно использовать встроенный в sqlalchemy метод get.
        # obj = self.db.get(self.model, obj_id)
        stmt = select(self.model).where(self.model.id == obj_id)
        obj: ModelType | None = self.db.scalar(stmt)
        return obj

    def get_ones_list(self) -> list[ModelType]:
        """
        Получает список всех сущностей.
        """
        stmt = select(self.model)
        obj: list[ModelType] = list(self.db.scalars(stmt).all())
        return obj

    def update_one(self, obj: ModelType, data: dict[str, Any]) -> ModelType:
        """
        Обновляет одну существующую сущность.
        """
        for key, value in data.items():
            setattr(obj, key, value)
        self.db.flush()  # commit будет выполнен в сервисе, чтобы можно было откатить транзакцию при ошибке
        return obj

    def delete_one(self, obj: ModelType) -> None:
        """
        Удаляет одну сущность из базы данных.
        """
        self.db.delete(obj)
        self.db.flush()  # commit будет выполнен в сервисе, чтобы можно было откатить транзакцию при ошибке
