
from sqlalchemy.ext.asyncio import (
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)
from sqlalchemy.orm import DeclarativeBase

from app.core.config import settings


# Create the database engine
engine = create_async_engine(
    settings.database_url,
    echo=False,
    pool_pre_ping=True,
)


# Create a session factory
AsyncSessionLocal = async_sessionmaker(
    bind=engine,
    class_=AsyncSession,
    expire_on_commit=False,
)


# Base class for database models
class Base(DeclarativeBase):
    pass


# Dependency for API endpoints
async def get_db():
    async with AsyncSessionLocal() as session:
        yield session
