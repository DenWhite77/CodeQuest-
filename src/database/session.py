from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from src.config import settings

# Создаем движок (engine) для подключения к PostgreSQL.
# echo=False отключает вывод SQL-запросов в консоль (для чистоты логов).
engine = create_engine(
    settings.database_url,
    echo=False,
    pool_pre_ping=True,  # Проверяет соединение перед использованием (защита от обрывов)
)

# Создаем фабрику сессий.
# expire_on_commit=False нужна, чтобы после коммита можно было обращаться к объектам.
SessionLocal = sessionmaker(
    bind=engine, autoflush=False, autocommit=False, expire_on_commit=False
)


def get_db():
    """
    Генератор сессий для работы с БД.
    Используется в Telegram-боте и парсере.
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
