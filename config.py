"""Настройки подключения к PostgreSQL (п. 6 методических указаний)."""

from collections.abc import Generator

from pydantic_settings import BaseSettings, SettingsConfigDict
from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker


class Settings(BaseSettings):
    """Читает DATABASE_URL из переменной окружения или файла .env."""

    database_url: str = (
        "postgresql+psycopg2://orm_user:orm123@localhost:5432/fastapi_orm"
    )

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")


settings = Settings()
engine = create_engine(settings.database_url)
SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)


class DBSettings:
    """Класс подключения со статическим методом get_session()."""

    @staticmethod
    def get_session() -> Session:
        return SessionLocal()


def get_db() -> Generator[Session, None, None]:
    """Зависимость FastAPI: открывает сессию и гарантированно её закрывает."""
    session = DBSettings.get_session()
    try:
        yield session
    finally:
        session.close()
