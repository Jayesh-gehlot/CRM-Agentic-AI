import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.api.v1.router import api_router
from app.core.config import settings
from app.core.logging import configure_logging
from app.exceptions.handlers import register_exception_handlers
from app.db.seed import seed_super_admin
from sqlalchemy import text

from app.db.database import engine


configure_logging()

logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("Starting application: %s", settings.app_name)

    # Verify database connection
    async with engine.connect() as connection:
        await connection.execute(text("SELECT 1"))

    logger.info("PostgreSQL connected successfully")
    
    await seed_super_admin()

    yield

    # Close database connections on shutdown
    await engine.dispose()

    logger.info("Shutting down application")


app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    debug=settings.debug,
    lifespan=lifespan,
)

# Register global exception handlers
register_exception_handlers(app)

# Register API routes
app.include_router(api_router, prefix=settings.api_v1_prefix)


@app.get("/")
async def root():
    return {
        "success": True,
        "message": f"Welcome to {settings.app_name}",
    }