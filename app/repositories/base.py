from sqlalchemy import select, delete
from sqlalchemy.ext.asyncio import AsyncSession


class BaseRepository:

    def __init__(self, db: AsyncSession, model):

        self.db = db
        self.model = model

    # Find one record
    async def find_one(self, **filters):

        result = await self.db.execute(
            select(self.model).filter_by(**filters)
        )

        return result.scalar_one_or_none()

    # Find all records
    async def find_all(self, **filters):

        result = await self.db.execute(
            select(self.model).filter_by(**filters)
        )

        return result.scalars().all()

    # Find records using a list of IDs
    async def find_by_ids(self, ids: list[int]):

        if not ids:
            return []

        result = await self.db.execute(
            select(self.model).where(
                self.model.id.in_(ids)
            )
        )

        return result.scalars().all()

    # Find one record with relationships loaded
    async def find_one_with_options(self, *options, **filters):

        result = await self.db.execute(
            select(self.model)
            .options(*options)
            .filter_by(**filters)
        )

        return result.scalar_one_or_none()

    # Find all records with relationships loaded
    async def find_all_with_options(self, *options, **filters):

        result = await self.db.execute(
            select(self.model)
            .options(*options)
            .filter_by(**filters)
        )

        return result.scalars().all()
    
    async def find_all_ordered(self, *options, order_by=None, **filters):

        query = (
            select(self.model)
            .options(*options)
            .filter_by(**filters)
        )

        if order_by is not None:
            query = query.order_by(order_by)

        result = await self.db.execute(query)

        return result.scalars().all()
    
    # Delete multiple records
    async def delete_many(self, **filters):

        await self.db.execute(
            delete(self.model).filter_by(**filters)
        )

    # Create
    async def create(self, **data):

        obj = self.model(**data)

        self.db.add(obj)

        await self.db.flush()

        return obj

    # Update
    async def update(self, obj, **data):

        for key, value in data.items():
            setattr(obj, key, value)

        await self.db.flush()

        return obj

    # Delete one record
    async def delete(self, obj):

        await self.db.delete(obj)

        await self.db.flush()
