from typing import Any

from app.schemas.response import APIResponse


def success_response(
    data: Any = None,
    message: str = "Request successful",
) -> APIResponse:
    return APIResponse(
        success=True,
        message=message,
        data=data,
    )