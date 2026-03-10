from pydantic import BaseModel, Field


class SavingsGoalCreate(BaseModel):
    name: str
    target_amount: float = Field(gt=0)
    current_amount: float = Field(default=0, ge=0)
    monthly_saving: float | None = None
    deadline: str | None = None  # ISO format YYYY-MM-DD


class SavingsGoalUpdate(BaseModel):
    name: str | None = None
    target_amount: float | None = Field(default=None, gt=0)
    monthly_saving: float | None = None
    deadline: str | None = None


class SavingsGoalProgress(BaseModel):
    amount: float  # Positivo para agregar, negativo para retirar


class SavingsGoalResponse(BaseModel):
    id: str
    name: str
    target_amount: float
    current_amount: float
    monthly_saving: float | None = None
    deadline: str | None = None
    user_id: str | None = None
    created_at: str | None = None
    completed_at: str | None = None
