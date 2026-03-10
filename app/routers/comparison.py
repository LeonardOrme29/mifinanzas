from collections import defaultdict
from datetime import datetime
from fastapi import APIRouter, Depends, Query

from app.config import get_db
from app.dependencies import get_current_user
from app.models.statistics import MonthComparison, ComparisonMonth, CategoryTotal
from app.services.firestore import doc_to_dict

router = APIRouter(prefix="/comparison", tags=["comparison"])


@router.get("/months", response_model=MonthComparison)
def compare_months(
    month_a: int = Query(ge=1, le=12),
    year_a: int = Query(ge=2000),
    month_b: int = Query(ge=1, le=12),
    year_b: int = Query(ge=2000),
    user: dict = Depends(get_current_user),
):
    db = get_db()
    docs = db.collection("transactions").where("user_id", "==", user["uid"]).stream()
    category_names = {d.id: d.to_dict()["name"] for d in db.collection("categories").stream()}

    data = {
        "a": {"income": 0.0, "expense": 0.0, "cats": defaultdict(float)},
        "b": {"income": 0.0, "expense": 0.0, "cats": defaultdict(float)},
    }

    for d in docs:
        tx = doc_to_dict(d)
        tx_date = datetime.fromisoformat(tx["date"])

        if tx_date.month == month_a and tx_date.year == year_a:
            bucket = data["a"]
        elif tx_date.month == month_b and tx_date.year == year_b:
            bucket = data["b"]
        else:
            continue

        if tx["type"] == "income":
            bucket["income"] += tx["amount"]
        else:
            bucket["expense"] += tx["amount"]
            bucket["cats"][tx["category_id"]] += tx["amount"]

    def build_month(info, month, year):
        return ComparisonMonth(
            month=month,
            year=year,
            total_income=info["income"],
            total_expense=info["expense"],
            by_category=[
                CategoryTotal(
                    category_id=cid,
                    category_name=category_names.get(cid, "Desconocida"),
                    total=total,
                )
                for cid, total in sorted(info["cats"].items(), key=lambda x: x[1], reverse=True)
            ],
        )

    return MonthComparison(
        month_a=build_month(data["a"], month_a, year_a),
        month_b=build_month(data["b"], month_b, year_b),
    )
