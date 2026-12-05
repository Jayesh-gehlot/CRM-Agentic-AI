
import jwt

from fastapi import HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.repositories import BaseRepository
from app.models import AdminUser

from app.core.security import (
    verify_password,
    create_access_token,
    create_refresh_token,
    decode_refresh_token,
)


class AuthService:

    def __init__(self, db: AsyncSession):

        self.db = db

        self.user_repo = BaseRepository(
            db,
            AdminUser,
        )

    def _generate_tokens(self, user: AdminUser):

        token_data = {
            "sub": str(user.id),
        }

        return {
            "access_token": create_access_token(token_data),
            "refresh_token": create_refresh_token(token_data),
            "token_type": "bearer",
        }

    async def login(self, data):

        # 1. Find user by email
        user = await self.user_repo.find_one(
            email=data.email,
        )

        # 2. Verify email and password
        if not user or not verify_password(
            data.password,
            user.password_hash,
        ):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid email or password",
            )

        # 3. Check whether account is active
        if not user.is_active:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="User account is inactive",
            )

        # 4. Generate access and refresh tokens
        tokens = self._generate_tokens(user)

        # 5. Return login response
        return {
            **tokens,
            "user": {
                "id": user.id,
                "full_name": user.full_name,
                "email": user.email,
                "is_superadmin": user.is_superadmin,
            },
        }

    async def refresh(self, data):

        # 1. Decode and verify refresh token
        try:
            payload = decode_refresh_token(
                data.refresh_token
            )

            user_id = payload.get("sub")

            if not user_id:
                raise jwt.InvalidTokenError(
                    "User ID missing from token"
                )

        except jwt.InvalidTokenError:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid or expired refresh token",
            )

        # 2. Find user
        user = await self.user_repo.find_one(
            id=int(user_id),
        )

        # 3. Check user availability
        if not user or not user.is_active:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="User not found or inactive",
            )

        # 4. Generate new token pair
        return self._generate_tokens(user)

    async def logout(self):

        # No database token management for now.
        # Frontend must remove both tokens.

        return {
            "message": "Logged out successfully"
        }

    async def get_current_user(self, current_user: AdminUser):

        return {
            "id": current_user.id,
            "full_name": current_user.full_name,
            "email": current_user.email,
            "is_active": current_user.is_active,
            "is_superadmin": current_user.is_superadmin,
            "role_id": current_user.role_id,
        }