from fastapi import HTTPException, status
from sqlalchemy import select

from app.models import (
    AdminUser,
    Module,
    Permission,
    UserPermission,
)


async def check_permission(
    db,
    user: AdminUser,
    module_slug: str,
    permission_slug: str,
):

    # Superadmin bypass
    if user.is_superadmin:
        return True

    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Your account is inactive",
        )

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
            UserPermission.user_id == user.id,
            Module.slug == module_slug,
            Module.is_active.is_(True),
            Permission.slug == permission_slug,
        )
        .limit(1)
    )

    allowed = result.scalar_one_or_none()

    if not allowed:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You do not have permission to perform this action",
        )

    return True