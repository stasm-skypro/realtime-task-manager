"""
Модуль для работы с базой данных. Создаёт объект SessionLocal для получения сессии базы данных.
"""

from collections.abc import Generator

from sqlalchemy import create_engine
from sqlalchemy.orm import Session, declarative_base, sessionmaker

DATABASE_URL = "sqlite:///./tasks.db"
engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()


def get_db_session() -> Generator[Session]:
    """
    Получает сессию базы данных. Используется в качестве зависимости в маршрутах.
    """
    session = SessionLocal()
    try:
        yield session
    finally:
        session.close()
