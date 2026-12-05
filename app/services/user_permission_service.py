
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import (
    AdminUser,
    UserPermission,
    Permission,
    Module,
)


class UserPermissionService:

    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_current_user_permissions(
        self,
        current_user: AdminUser,
    ):

        query = (
            select(
                Module.id,
                Module.name,
                Permission.id,
                Permission.name,
                Permission.slug,
            )
            .join(
                Permission,
                Permission.module_id == Module.id,
            )
            .where(
                Module.is_active.is_(True),
            )
        )

        # Regular employee: only assigned permissions
        if not current_user.is_superadmin:
            query = query.join(
                UserPermission,
                UserPermission.permission_id == Permission.id,
            ).where(
                UserPermission.user_id == current_user.id,
            )

        result = await self.db.execute(
            query.order_by(Module.id, Permission.id)
        )

        rows = result.all()

        grouped_permissions = {}

        for row in rows:

            module_id = row[0]

            if module_id not in grouped_permissions:
                grouped_permissions[module_id] = {
                    "module_id": row[0],
                    "module_name": row[1],
                    "permissions": [],
                }

            grouped_permissions[module_id]["permissions"].append({
                "id": row[2],
                "name": row[3],
                "slug": row[4],
            })

        return list(grouped_permissions.values())
