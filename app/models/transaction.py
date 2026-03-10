from pydantic import BaseModel, Field
from enum import Enum


class TransactionType(str, Enum):
    income = "income"
    expense = "expense"


class TransactionCreate(BaseModel):
    amount: float = Field(gt=0)
    type: TransactionType
    category_id: str
    subcategory_id: str | None = None
    description: str | None = None
    date: str  # ISO format YYYY-MM-DD


class TransactionUpdate(BaseModel):
    amount: float | None = Field(default=None, gt=0)
    type: TransactionType | None = None
    category_id: str | None = None
    subcategory_id: str | None = None
    description: str | None = None
    date: str | None = None


class TransactionResponse(BaseModel):
    id: str
    amount: float
    type: TransactionType
    category_id: str
    subcategory_id: str | None = None
    description: str | None = None
    date: str
    user_id: str | None = None
    created_at: str | None = None
