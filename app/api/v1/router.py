from fastapi import APIRouter

from app.api.v1.endpoints.employee import router as employee_router
from app.api.v1.endpoints.auth import router as auth_router


api_router = APIRouter()

api_router.include_router(employee_router)
api_router.include_router(auth_router)
