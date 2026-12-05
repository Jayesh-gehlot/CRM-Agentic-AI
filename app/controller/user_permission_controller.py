from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.database import get_db
from app.models import AdminUser

from app.core.dependencies import get_current_admin_user

from app.services.user_permission_service import UserPermissionService


async def get_my_permissions(
    current_user: AdminUser = Depends(get_current_admin_user),
    db: AsyncSession = Depends(get_db),
):

    service = UserPermissionService(db)

    return await service.get_current_user_permissions(
        current_user
    )