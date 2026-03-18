from pydantic import BaseModel, Field
from enum import Enum


class TransactionType(str, Enum):
    income = "income"
    expense = "expense"


class PaymentMethod(str, Enum):
    cash = "cash"
    debit_card = "debit_card"
    credit_card = "credit_card"


class TransactionCreate(BaseModel):
    amount: float = Field(gt=0)
    type: TransactionType
    category_id: str
    subcategory_id: str | None = None
    description: str | None = None
    date: str  # ISO format YYYY-MM-DD
    payment_method: PaymentMethod | None = None  # Solo para gastos


class TransactionUpdate(BaseModel):
    amount: float | None = Field(default=None, gt=0)
    type: TransactionType | None = None
    category_id: str | None = None
    subcategory_id: str | None = None
    description: str | None = None
    date: str | None = None
    payment_method: PaymentMethod | None = None


class TransactionResponse(BaseModel):
    id: str
    amount: float
    type: TransactionType
    category_id: str
    subcategory_id: str | None = None
    description: str | None = None
    date: str
    payment_method: str | None = None
    user_id: str | None = None
    created_at: str | None = None
