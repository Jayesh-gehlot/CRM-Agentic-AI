from pydantic import BaseModel, ConfigDict, EmailStr, Field


class EmployeeCreate(BaseModel):
    full_name: str = Field(min_length=2, max_length=150)

    email: EmailStr

    password: str = Field(min_length=8, max_length=128)

    role_id: int

    permission_ids: list[int] = Field(default_factory=list)


class EmployeeUpdate(BaseModel):
    full_name: str | None = Field(
        default=None,
        min_length=2,
        max_length=150,
    )

    email: EmailStr | None = None

    role_id: int | None = None

    is_active: bool | None = None

    permission_ids: list[int] | None = None


class EmployeeResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    full_name: str
    email: str
    role_id: int | None
    is_active: bool
    is_superadmin: bool
    permission_ids: list[int] = []