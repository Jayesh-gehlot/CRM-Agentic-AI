
from fastapi import APIRouter

from app.controller.auth_controller import (
    login,
    refresh_token,
    logout,
    get_current_user,
)

from app.controller.user_permission_controller import (
    get_my_permissions,
)

router = APIRouter(prefix="/auth",tags=["User-Auth"],)

router.add_api_route("/login",login,methods=["POST"],)

router.add_api_route("/refresh",refresh_token,methods=["POST"],)

router.add_api_route("/logout",logout,methods=["POST"],)

router.add_api_route("/me", get_current_user, methods=["GET"])

router.add_api_route("/me/permissions",get_my_permissions,methods=["GET"],)


