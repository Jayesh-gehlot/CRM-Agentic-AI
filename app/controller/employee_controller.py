from fastapi import Depends, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.database import get_db

from app.schemas.employee import (
    EmployeeCreate,
    EmployeeUpdate,
)

from app.services.employee_service import EmployeeService


async def create_employee(data: EmployeeCreate, db: AsyncSession = Depends(get_db)):

    service = EmployeeService(db)

    employee = await service.create_employee(data)

    return {
        "success": True,
        "message": "Employee created successfully",
        "data": employee,
    }

async def get_employees(db: AsyncSession = Depends(get_db)):

    service = EmployeeService(db)

    employees = await service.get_employees()

    return {
        "success": True,
        "data": employees,
    }

async def get_employee(
    employee_id: int,
    db: AsyncSession = Depends(get_db),
):

    service = EmployeeService(db)

    employee = await service.get_employee(employee_id)

    return {
        "success": True,
        "data": employee,
    }

async def update_employee(
    employee_id: int,
    data: EmployeeUpdate,
    db: AsyncSession = Depends(get_db),
):

    service = EmployeeService(db)

    employee = await service.update_employee(
        employee_id,
        data,
    )

    return {
        "success": True,
        "message": "Employee updated successfully",
        "data": employee,
    }

async def delete_employee(
    employee_id: int,
    db: AsyncSession = Depends(get_db),
):

    service = EmployeeService(db)

    result = await service.delete_employee(employee_id)

    return {
        "success": True,
        **result,
    }