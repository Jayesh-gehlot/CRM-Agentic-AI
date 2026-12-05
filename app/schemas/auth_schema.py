
from pydantic import BaseModel, EmailStr


# Login Request
class LoginRequest(BaseModel):

    email: EmailStr
    password: str


# Login User Response
class LoginUserResponse(BaseModel):

    id: int
    full_name: str
    email: EmailStr
    is_superadmin: bool


# Login Response
class LoginResponse(BaseModel):

    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    user: LoginUserResponse


# Refresh Token Request
class RefreshTokenRequest(BaseModel):

    refresh_token: str


# Refresh Token Response
class RefreshTokenResponse(BaseModel):

    access_token: str
    refresh_token: str
    token_type: str = "bearer"


# Logout Response
class LogoutResponse(BaseModel):

    message: str
