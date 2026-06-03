import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker

from app.db.database import get_db_session
from main import app

# Создадим подклбчение к БД для тестов. Будеи использолвать SQLite в памяти, чтобы не создавать файл на диске.

TEST_DATABASE_URL = "sqlite:///:memory:"
test_engine = create_engine(TEST_DATABASE_URL, connect_args={"check_same_thread": False})
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=test_engine)


@pytest.fixture(scope="function")
def get_test_db_session():
    """Фикстура для получения тестовой сессии SQLAlchemy, которая использует тестовую БД."""
    # Создаем все таблицы в тестовой БД
    from app.db.database import Base  # Импортируем базу данных и модели

    Base.metadata.create_all(bind=test_engine)

    # Создаем новую сессию для каждого теста
    session = TestingSessionLocal()
    try:
        yield session  # Передаем сессию в тесты
    finally:
        session.close()  # Закрываем сессию после теста


@pytest.fixture()
def client(db: Session):
    """Фикстура для получения тестового клиента FastAPI, который использует тестовую БД."""

    def override_get_db_session():
        yield db

    app.dependency_overrides[get_db_session] = override_get_db_session
    yield TestClient(app)
    app.dependency_overrides.clear()
