from sqlalchemy import select, delete
from sqlalchemy.orm import selectinload
from sqlalchemy.ext.asyncio import AsyncSession
from fastapi import HTTPException, status

from app.models import (
    AdminUser,
    Role,
    Permission,
    UserPermission,
)

from app.repositories import BaseRepository
from app.core.security import hash_password


class EmployeeService:

    def __init__(self, db: AsyncSession):

        self.db = db

        self.user_repo = BaseRepository(db, AdminUser)

        self.role_repo = BaseRepository(db, Role)

        self.permission_repo = BaseRepository(db, Permission)

        self.user_permission_repo = BaseRepository(db, UserPermission)

    # Validate role
    async def validate_role(self, role_id: int):

        role = await self.role_repo.find_one(id=role_id)

        if not role:
            raise HTTPException(status_code=404, detail="Role not found")

        return role

    # Validate permissions
    async def validate_permissions(self, permission_ids: list[int]):

        if not permission_ids:
            return []

        unique_ids = set(permission_ids)

        permissions = await self.permission_repo.find_by_ids(list(unique_ids))

        if len(permissions) != len(unique_ids):

            raise HTTPException(
                status_code=400,
                detail="One or more permissions are invalid",
            )

        return permissions

    # Serialize employee
    def serialize_employee(self, user: AdminUser):

        modules = {}

        for user_permission in user.user_permissions:

            permission = user_permission.permission
            module = permission.module

            if module.id not in modules:
                modules[module.id] = {
                    "module_id": module.id,
                    "module_name": module.name,
                    "permissions": [],
                }

            modules[module.id]["permissions"].append({
                "id": permission.id,
                "name": permission.name,
            })

        return {
            "id": user.id,
            "full_name": user.full_name,
            "email": user.email,
            "is_active": user.is_active,
            "role": {
                "id": user.role.id,
                "name": user.role.name,
            } if user.role else None,
            "permissions": list(modules.values()),
        }

    # Create employee

    async def create_employee(self, data):

        try:
            existing_user = await self.user_repo.find_one(email=data.email)

            if existing_user:
                raise HTTPException(status_code=409,detail="Email already registered",)

            await self.validate_role(data.role_id)

            permissions = await self.validate_permissions(data.permission_ids)

            employee = await self.user_repo.create(
                full_name=data.full_name,
                email=data.email,
                password_hash=hash_password(data.password),
                role_id=data.role_id,
                is_active=True,
                is_superadmin=False,
            )

            for permission in permissions:
                self.db.add(
                    UserPermission(user_id=employee.id,permission_id=permission.id)
                )

            await self.db.commit()

            await self.db.refresh(employee)

            return {
                "message" : "Employee Created Successfully"
            }

        except Exception:

            await self.db.rollback()
            raise

    # Get all employees
    async def get_employees(self):

        employees = await self.user_repo.find_all_ordered(
            selectinload(AdminUser.role),
            order_by=AdminUser.id.desc(),
            is_superadmin=False,
        )

        response = []

        for employee in employees:
            response.append({
                "id": employee.id,
                "full_name": employee.full_name,
                "email": employee.email,
                "is_active": employee.is_active,
                "role": {
                "id": employee.role.id,
                "name": employee.role.name,
            } if employee.role else None,
        })

        return response

    # Get employee by ID
    async def get_employee(self, employee_id: int):

        employee = await self.user_repo.find_one_with_options(
            selectinload(AdminUser.role),
            selectinload(AdminUser.user_permissions)
                .selectinload(UserPermission.permission)
                .selectinload(Permission.module),
            id=employee_id,
            is_superadmin=False,
        )

        if not employee:
            raise HTTPException(
                status_code=404,
                detail="Employee not found",
            )

        return self.serialize_employee(employee)
    
    # Update employee
    async def update_employee(self,employee_id: int,data):

        try:
            employee = await self.user_repo.find_one(
                id=employee_id,
                is_superadmin=False,
            )

            if not employee:
                raise HTTPException(
                    status_code=404,
                    detail="Employee not found",
                )

            update_data = data.model_dump(
                exclude_unset=True,
                exclude={"permission_ids"},
            )

            # Validate email uniqueness
            if "email" in update_data:

                existing_user = await self.user_repo.find_one(
                    email=update_data["email"]
                )

                if existing_user and existing_user.id != employee.id:
                    raise HTTPException(
                        status_code=409,
                        detail="Email already registered",
                    )

            # Validate new role
            if "role_id" in update_data:
                await self.validate_role(update_data["role_id"])

            # Update employee details
            if update_data:

                await self.user_repo.update(
                    employee,
                    **update_data,
                )

            # Update permissions only when provided
            if data.permission_ids is not None:

                permissions = await self.validate_permissions(data.permission_ids)

                await self.db.execute(
                    delete(UserPermission).where(UserPermission.user_id == employee.id)
                )

                for permission in permissions:

                    self.db.add(
                        UserPermission(
                            user_id=employee.id,
                            permission_id=permission.id,
                        )
                    )

            await self.db.commit()

            await self.db.refresh(employee)

            return {
                "message": "Employee updated successfully"
            }

        except Exception:

            await self.db.rollback()
            raise

    # Delete employee
    async def delete_employee(self, employee_id: int):

        try:

            employee = await self.user_repo.find_one(
                id=employee_id,
                is_superadmin=False,
            )

            if not employee:
                raise HTTPException(
                    status_code=404,
                    detail="Employee not found",
                )

            await self.user_repo.delete(employee)

            await self.db.commit()

            return {"message": "Employee deleted successfully"}

        except Exception:

            await self.db.rollback()
            raise
