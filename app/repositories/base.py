
from typing import Any, Generic, TypeVar

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import DeclarativeBase


ModelType = TypeVar("ModelType", bound=DeclarativeBase)


class BaseRepository(Generic[ModelType]):

    def __init__(self, db: AsyncSession, model: type[ModelType]):
        self.db = db
        self.model = model

    # Find one record
    async def find_one(self, **filters: Any) -> ModelType | None:

        query = select(self.model).filter_by(**filters)

        result = await self.db.execute(query)

        return result.scalars().first()

    # Find all records
    async def find_all(self, **filters: Any) -> list[ModelType]:

        query = select(self.model).filter_by(**filters)

        result = await self.db.execute(query)

        return list(result.scalars().all())

    # Create a record
    async def create(self, **data: Any) -> ModelType:

        obj = self.model(**data)

        self.db.add(obj)

        await self.db.flush()

        return obj

    # Update a record
    async def update(self,obj: ModelType, **data: Any,) -> ModelType:

        for key, value in data.items():
            setattr(obj, key, value)

        await self.db.flush()

        return obj

    # Delete a record
    async def delete(self, obj: ModelType) -> None:

        await self.db.delete(obj)

        await self.db.flush()
