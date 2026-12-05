from fastapi import Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.database import get_db
from app.models import (
    AdminUser,
    Module,
    Permission,
    UserPermission,
)

from app.core.dependencies import get_current_admin_user


def auth_middleware(module_slug: str,permission_slug: str,):
    
    async def authenticate_and_authorize(
        db: AsyncSession = Depends(get_db),
        current_user: AdminUser = Depends(get_current_admin_user),
    ):
        
        # 1. Check user status
        if not current_user.is_active:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="User account is inactive",
            )

        # 2. Superadmin access
        if current_user.is_superadmin:
            return current_user


        # 3. Check individual user permission
        result = await db.execute(
            select(UserPermission.id)
            .join(
                Permission,
                Permission.id == UserPermission.permission_id,
            )
            .join(
                Module,
                Module.id == Permission.module_id,
            )
            .where(
                UserPermission.user_id == current_user.id,
                Module.slug == module_slug,
                Module.is_active.is_(True),
                Permission.slug == permission_slug,
            )
            .limit(1)
        )
                    
        has_permission = result.scalar_one_or_none()

        
        if has_permission is None:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You don't have permission to access this resource",
            )

        return current_user

    return authenticate_and_authorize