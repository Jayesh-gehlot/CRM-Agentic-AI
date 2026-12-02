from fastapi import APIRouter

from app.core.config import settings
from app.utils.response import success_response


router = APIRouter()


@router.get("/health")
async def health_check():
    return success_response(
        data={
            "status": "healthy",
            "environment": settings.app_env,
        },
        message="Application is running",
    )