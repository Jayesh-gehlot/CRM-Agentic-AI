import logging

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException as StarletteHTTPException

from app.core.config import settings
from app.exceptions.custom_exceptions import AppException


logger = logging.getLogger(__name__)


def register_exception_handlers(app: FastAPI) -> None:

    # Custom application exceptions
    @app.exception_handler(AppException)
    async def app_exception_handler(
        request: Request,
        exc: AppException,
    ):
        logger.warning(
            "Application error: %s %s - %s",
            request.method,
            request.url.path,
            exc.message,
        )

        return JSONResponse(
            status_code=exc.status_code,
            content={
                "success": False,
                "message": exc.message,
                "error": {
                    "code": exc.error_code,
                    "details": exc.details,
                },
            },
        )

    # HTTP exceptions: 404, 401, 403, etc.
    @app.exception_handler(StarletteHTTPException)
    async def http_exception_handler(
        request: Request,
        exc: StarletteHTTPException,
    ):
        return JSONResponse(
            status_code=exc.status_code,
            content={
                "success": False,
                "message": str(exc.detail),
                "error": {
                    "code": "HTTP_ERROR",
                    "details": None,
                },
            },
            headers=exc.headers,
        )

    # Request validation errors
    @app.exception_handler(RequestValidationError)
    async def validation_exception_handler(
        request: Request,
        exc: RequestValidationError,
    ):
        errors = [
            {
                "field": ".".join(str(part) for part in error["loc"]),
                "message": error["msg"],
                "type": error["type"],
            }
            for error in exc.errors()
        ]

        return JSONResponse(
            status_code=422,
            content={
                "success": False,
                "message": "Request validation failed",
                "error": {
                    "code": "VALIDATION_ERROR",
                    "details": errors,
                },
            },
        )

    # Unexpected errors
    @app.exception_handler(Exception)
    async def unexpected_exception_handler(
        request: Request,
        exc: Exception,
    ):
        logger.exception(
            "Unhandled exception: %s %s",
            request.method,
            request.url.path,
        )

        message = (
            str(exc)
            if settings.debug
            else "An unexpected error occurred"
        )

        return JSONResponse(
            status_code=500,
            content={
                "success": False,
                "message": message,
                "error": {
                    "code": "INTERNAL_SERVER_ERROR",
                    "details": None,
                },
            },
        )