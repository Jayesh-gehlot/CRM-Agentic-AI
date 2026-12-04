from fastapi import APIRouter, Depends

from app.controller.employee_controller import (
    create_employee,
    get_employees,
    get_employee,
    update_employee,
    delete_employee,
)

from app.middleware.permission import auth_middleware


router = APIRouter(prefix="/employee",tags=["HR - Employee"],)


router.add_api_route("/add",create_employee,methods=["POST"],
    # dependencies=[
    #     Depends(auth_middleware("hr", "create")),
    # ],
)

router.add_api_route("/get",get_employees,methods=["GET"],
    # dependencies=[
    #     Depends(auth_middleware("hr", "read")),
    # ],
)

router.add_api_route("/get/{employee_id}",get_employee,methods=["GET"],
    # dependencies=[
    #     Depends(auth_middleware("hr", "read")),
    # ],
)

router.add_api_route("/update/{employee_id}",update_employee,methods=["PATCH"],
    # dependencies=[
    #     Depends(auth_middleware("hr", "update")),
    #     Depends(auth_middleware("hr", "manage_permissions")),
    # ],
)

router.add_api_route("/delete/{employee_id}",delete_employee,methods=["DELETE"],
    # dependencies=[
    #     Depends(auth_middleware("hr", "delete")),
    # ],
)