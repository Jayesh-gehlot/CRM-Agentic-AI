
from datetime import datetime, timedelta, timezone

import jwt
from pwdlib import PasswordHash

from app.core.config import settings


password_hash = PasswordHash.recommended()


def hash_password(password: str) -> str:
    """Generate a secure password hash."""
    return password_hash.hash(password)


def verify_password(
    plain_password: str,
    hashed_password: str,
) -> bool:
    """Verify a password against a stored hash."""
    return password_hash.verify(
        plain_password,
        hashed_password,
    )


def create_access_token(data: dict) -> str:
    """Generate an access JWT."""

    now = datetime.now(timezone.utc)

    to_encode = data.copy()

    to_encode.update({
        "exp": now + timedelta(
            minutes=settings.jwt_access_token_expire_minutes
        ),
        "iat": now,
        "type": "access",
    })

    return jwt.encode(
        to_encode,
        settings.jwt_secret_key,
        algorithm=settings.jwt_algorithm,
    )


def create_refresh_token(data: dict) -> str:
    """Generate a refresh JWT."""

    now = datetime.now(timezone.utc)

    to_encode = data.copy()

    to_encode.update({
        "exp": now + timedelta(
            days=settings.jwt_refresh_token_expire_days
        ),
        "iat": now,
        "type": "refresh",
    })

    return jwt.encode(
        to_encode,
        settings.jwt_secret_key,
        algorithm=settings.jwt_algorithm,
    )


def decode_access_token(token: str) -> dict:
    """Decode and verify an access JWT."""

    payload = jwt.decode(
        token,
        settings.jwt_secret_key,
        algorithms=[settings.jwt_algorithm],
    )

    if payload.get("type") != "access":
        raise jwt.InvalidTokenError("Invalid access token")

    return payload


def decode_refresh_token(token: str) -> dict:
    """Decode and verify a refresh JWT."""

    payload = jwt.decode(
        token,
        settings.jwt_secret_key,
        algorithms=[settings.jwt_algorithm],
    )

    if payload.get("type") != "refresh":
        raise jwt.InvalidTokenError("Invalid refresh token")

    return payload
