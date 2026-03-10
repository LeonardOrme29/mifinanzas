from collections import defaultdict
from datetime import datetime
from fastapi import APIRouter, Depends, Query

from app.config import get_db
from app.dependencies import get_current_user
from app.models.statistics import MonthlyStats, CategoryTotal, DailyTotal
from app.services.firestore import doc_to_dict

router = APIRouter(prefix="/statistics", tags=["statistics"])


def _get_category_names(db) -> dict[str, str]:
    docs = db.collection("categories").stream()
    return {d.id: d.to_dict()["name"] for d in docs}


@router.get("/monthly", response_model=MonthlyStats)
def monthly_stats(
    month: int = Query(ge=1, le=12),
    year: int = Query(ge=2000),
    user: dict = Depends(get_current_user),
):
    db = get_db()
    docs = db.collection("transactions").where("user_id", "==", user["uid"]).stream()
    category_names = _get_category_names(db)

    total_income = 0.0
    total_expense = 0.0
    by_category: dict[str, float] = defaultdict(float)
    daily: dict[str, float] = defaultdict(float)

    for d in docs:
        tx = doc_to_dict(d)
        tx_date = datetime.fromisoformat(tx["date"])
        if tx_date.month != month or tx_date.year != year:
            continue

        amount = tx["amount"]
        if tx["type"] == "income":
            total_income += amount
        else:
            total_expense += amount
            by_category[tx["category_id"]] += amount
            daily[tx["date"][:10]] += amount

    cat_totals = [
        CategoryTotal(
            category_id=cid,
            category_name=category_names.get(cid, "Desconocida"),
            total=total,
        )
        for cid, total in sorted(by_category.items(), key=lambda x: x[1], reverse=True)
    ]

    daily_evolution = [
        DailyTotal(date=date, total=total)
        for date, total in sorted(daily.items())
    ]

    return MonthlyStats(
        month=month,
        year=year,
        total_income=total_income,
        total_expense=total_expense,
        balance=total_income - total_expense,
        by_category=cat_totals,
        daily_evolution=daily_evolution,
    )
