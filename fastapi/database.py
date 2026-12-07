
from pathlib import Path

from sqlalchemy.ext.asyncio import (
    create_async_engine,
    async_sessionmaker,
    AsyncSession,
)
from sqlalchemy.orm import DeclarativeBase


# Database location
PROJECT_DIR = Path(__file__).resolve().parent

DATA_DIR = PROJECT_DIR / "database"
DATA_DIR.mkdir(exist_ok=True)

DATABASE_PATH = DATA_DIR / "readings.db"

SQLALCHEMY_DATABASE_URL = f"sqlite+aiosqlite:///{DATABASE_PATH}"


# Async database engine
engine = create_async_engine(
    SQLALCHEMY_DATABASE_URL,
)


# Async session factory
SessionLocal = async_sessionmaker(
    bind=engine,
    class_=AsyncSession,
    expire_on_commit=False,
    autoflush=False,
)


class Base(DeclarativeBase):
    pass


# Database dependency
async def get_db():
    async with SessionLocal() as db:
        yield db
