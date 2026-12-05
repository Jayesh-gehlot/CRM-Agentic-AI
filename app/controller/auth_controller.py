
from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.database import get_db
from app.schemas.auth_schema import (
    LoginRequest,
    RefreshTokenRequest,
)
from app.services.auth_service import AuthService

from app.core.dependencies import get_current_admin_user
from app.models import AdminUser

async def login(
    data: LoginRequest,
    db: AsyncSession = Depends(get_db),
):
    service = AuthService(db)

    return await service.login(data)


async def refresh_token(
    data: RefreshTokenRequest,
    db: AsyncSession = Depends(get_db),
):
    service = AuthService(db)

    return await service.refresh(data)

async def get_current_user(
    current_user: AdminUser = Depends(get_current_admin_user),
    db: AsyncSession = Depends(get_db),
):

    service = AuthService(db)

    return await service.get_current_user(current_user)

async def logout():
    service = AuthService(db=None)

    return await service.logout()
