from pydantic import BaseModel, Field


class UserProfileCreate(BaseModel):
    monthly_salary: float = Field(ge=0, description="Ingreso mensual (salario)")


class UserProfileUpdate(BaseModel):
    monthly_salary: float | None = Field(default=None, ge=0)


class UserProfileResponse(BaseModel):
    id: str
    monthly_salary: float
    user_id: str
    created_at: str
    updated_at: str | None = None
