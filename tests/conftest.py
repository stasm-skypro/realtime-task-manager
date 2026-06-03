import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

# Создадим подклбчение к БД для тестов. Будеи использолвать SQLite в памяти, чтобы не создавать файл на диске.

TEST_DATABASE_URL = "sqlite:///:memory:"
test_engine = create_engine(TEST_DATABASE_URL, connect_args={"check_same_thread": False})
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=test_engine)


@pytest.fixture(scope="function")
def get_db_session_session():
    # Создаем все таблицы в тестовой БД
    from app.db.database import Base  # Импортируем базу данных и модели

    Base.metadata.create_all(bind=test_engine)

    # Создаем новую сессию для каждого теста
    session = TestingSessionLocal()
    try:
        yield session  # Передаем сессию в тесты
    finally:
        session.close()  # Закрываем сессию после теста
