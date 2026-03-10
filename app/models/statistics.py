from pydantic import BaseModel


class CategoryTotal(BaseModel):
    category_id: str
    category_name: str
    total: float


class DailyTotal(BaseModel):
    date: str
    total: float


class MonthlyStats(BaseModel):
    month: int
    year: int
    total_income: float
    total_expense: float
    balance: float
    by_category: list[CategoryTotal]
    daily_evolution: list[DailyTotal]


class ComparisonMonth(BaseModel):
    month: int
    year: int
    total_income: float
    total_expense: float
    by_category: list[CategoryTotal]


class MonthComparison(BaseModel):
    month_a: ComparisonMonth
    month_b: ComparisonMonth
