from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import Role, Module, Permission


INITIAL_ROLES = [
    {
        "name": "HR Manager",
        "slug": "hr-manager",
        "description": "Manages HR operations",
    },
    {
        "name": "Sales Manager",
        "slug": "sales-manager",
        "description": "Manages sales operations",
    },
    {
        "name": "Finance Manager",
        "slug": "finance-manager",
        "description": "Manages finance operations",
    },
    {
        "name": "Sales Employee",
        "slug": "sales-employee",
        "description": "Handles sales activities",
    },
    {
        "name": "HR Executive",
        "slug": "hr-executive",
        "description": "Handles HR activities",
    },
    {
        "name": "Project Handler",
        "slug": "project-handler",
        "description": "Manages project activities",
    },
]


INITIAL_MODULES = [
    {
        "name": "HR",
        "slug": "hr",
        "description": "Human resource management",
    },
    {
        "name": "Sales",
        "slug": "sales",
        "description": "Sales and lead management",
    },
    {
        "name": "Finance",
        "slug": "finance",
        "description": "Financial management",
    },
    {
        "name": "Projects",
        "slug": "projects",
        "description": "Project management",
    },
]


INITIAL_PERMISSIONS = [
    {
        "name": "Create",
        "slug": "create",
    },
    {
        "name": "Read",
        "slug": "read",
    },
    {
        "name": "Update",
        "slug": "update",
    },
    {
        "name": "Delete",
        "slug": "delete",
    },
]


async def seed_initial_data(db: AsyncSession):

    try:

        # --------------------------------
        # 1. Seed Roles
        # --------------------------------

        for role_data in INITIAL_ROLES:

            result = await db.execute(
                select(Role).where(
                    Role.slug == role_data["slug"]
                )
            )

            existing_role = result.scalar_one_or_none()

            if not existing_role:
                db.add(Role(**role_data))

        await db.flush()

        # --------------------------------
        # 2. Seed Modules
        # --------------------------------

        for module_data in INITIAL_MODULES:

            result = await db.execute(
                select(Module).where(
                    Module.slug == module_data["slug"]
                )
            )

            existing_module = result.scalar_one_or_none()

            if not existing_module:
                db.add(Module(**module_data))

        await db.flush()

        # --------------------------------
        # 3. Seed Permissions
        # --------------------------------

        for module_data in INITIAL_MODULES:

            result = await db.execute(
                select(Module).where(
                    Module.slug == module_data["slug"]
                )
            )

            module = result.scalar_one()

            for permission_data in INITIAL_PERMISSIONS:

                result = await db.execute(
                    select(Permission).where(
                        Permission.module_id == module.id,
                        Permission.slug == permission_data["slug"],
                    )
                )

                existing_permission = result.scalar_one_or_none()

                if not existing_permission:

                    db.add(
                        Permission(
                            module_id=module.id,
                            **permission_data,
                        )
                    )

        await db.commit()

    except Exception:

        await db.rollback()
        raise