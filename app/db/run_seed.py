import asyncio

from app.db.database import AsyncSessionLocal
from app.db.initial_seed import seed_initial_data


async def main():

    async with AsyncSessionLocal() as db:

        await seed_initial_data(db)

    print("Initial seed completed successfully.")


if __name__ == "__main__":
    asyncio.run(main())