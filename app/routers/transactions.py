from datetime import datetime, timezone
from fastapi import APIRouter, Depends, HTTPException, Query

from app.config import get_db
from app.dependencies import get_current_user
from app.models.transaction import TransactionCreate, TransactionUpdate, TransactionResponse
from app.services.firestore import doc_to_dict

router = APIRouter(prefix="/transactions", tags=["transactions"])


@router.get("/", response_model=list[TransactionResponse])
def list_transactions(
    month: int | None = Query(None, ge=1, le=12),
    year: int | None = Query(None, ge=2000),
    type: str | None = Query(None),
    category_id: str | None = Query(None),
    user: dict = Depends(get_current_user),
):
    db = get_db()
    query = db.collection("transactions").where("user_id", "==", user["uid"]).order_by("date", direction="DESCENDING")

    if type:
        query = query.where("type", "==", type)
    if category_id:
        query = query.where("category_id", "==", category_id)

    docs = query.stream()
    results = []
    for d in docs:
        data = doc_to_dict(d)
        if month or year:
            tx_date = datetime.fromisoformat(data["date"])
            if month and tx_date.month != month:
                continue
            if year and tx_date.year != year:
                continue
        results.append(data)
    return results


@router.get("/{transaction_id}", response_model=TransactionResponse)
def get_transaction(transaction_id: str, user: dict = Depends(get_current_user)):
    db = get_db()
    doc = db.collection("transactions").document(transaction_id).get()
    data = doc_to_dict(doc)
    if not data or data.get("user_id") != user["uid"]:
        raise HTTPException(status_code=404, detail="Transacción no encontrada")
    return data


@router.post("/", response_model=TransactionResponse, status_code=201)
def create_transaction(body: TransactionCreate, user: dict = Depends(get_current_user)):
    db = get_db()
    data = body.model_dump()
    data["user_id"] = user["uid"]
    data["created_at"] = datetime.now(timezone.utc).isoformat()
    _, doc_ref = db.collection("transactions").add(data)
    data["id"] = doc_ref.id
    return data


@router.put("/{transaction_id}", response_model=TransactionResponse)
def update_transaction(transaction_id: str, body: TransactionUpdate, user: dict = Depends(get_current_user)):
    db = get_db()
    ref = db.collection("transactions").document(transaction_id)
    doc = ref.get()
    if not doc.exists or doc.to_dict().get("user_id") != user["uid"]:
        raise HTTPException(status_code=404, detail="Transacción no encontrada")

    update_data = body.model_dump(exclude_none=True)
    if not update_data:
        raise HTTPException(status_code=400, detail="No hay campos para actualizar")
    ref.update(update_data)
    return doc_to_dict(ref.get())


@router.delete("/{transaction_id}", status_code=204)
def delete_transaction(transaction_id: str, user: dict = Depends(get_current_user)):
    db = get_db()
    ref = db.collection("transactions").document(transaction_id)
    doc = ref.get()
    if not doc.exists or doc.to_dict().get("user_id") != user["uid"]:
        raise HTTPException(status_code=404, detail="Transacción no encontrada")
    ref.delete()
