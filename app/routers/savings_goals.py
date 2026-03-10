from datetime import datetime, timezone
from fastapi import APIRouter, Depends, HTTPException
from google.cloud.firestore_v1 import Increment

from app.config import get_db
from app.dependencies import get_current_user
from app.models.savings_goal import (
    SavingsGoalCreate, SavingsGoalUpdate, SavingsGoalProgress, SavingsGoalResponse,
)
from app.services.firestore import doc_to_dict

router = APIRouter(prefix="/savings-goals", tags=["savings-goals"])


@router.get("/", response_model=list[SavingsGoalResponse])
def list_goals(user: dict = Depends(get_current_user)):
    db = get_db()
    docs = db.collection("savings_goals").where("user_id", "==", user["uid"]).order_by("created_at").stream()
    return [doc_to_dict(d) for d in docs]


@router.get("/{goal_id}", response_model=SavingsGoalResponse)
def get_goal(goal_id: str, user: dict = Depends(get_current_user)):
    db = get_db()
    doc = db.collection("savings_goals").document(goal_id).get()
    data = doc_to_dict(doc)
    if not data or data.get("user_id") != user["uid"]:
        raise HTTPException(status_code=404, detail="Meta no encontrada")
    return data


@router.post("/", response_model=SavingsGoalResponse, status_code=201)
def create_goal(body: SavingsGoalCreate, user: dict = Depends(get_current_user)):
    db = get_db()
    data = body.model_dump()
    data["user_id"] = user["uid"]
    data["created_at"] = datetime.now(timezone.utc).isoformat()
    _, doc_ref = db.collection("savings_goals").add(data)
    data["id"] = doc_ref.id
    return data


@router.put("/{goal_id}", response_model=SavingsGoalResponse)
def update_goal(goal_id: str, body: SavingsGoalUpdate, user: dict = Depends(get_current_user)):
    db = get_db()
    ref = db.collection("savings_goals").document(goal_id)
    doc = ref.get()
    if not doc.exists or doc.to_dict().get("user_id") != user["uid"]:
        raise HTTPException(status_code=404, detail="Meta no encontrada")

    update_data = body.model_dump(exclude_none=True)
    if not update_data:
        raise HTTPException(status_code=400, detail="No hay campos para actualizar")
    ref.update(update_data)
    return doc_to_dict(ref.get())


@router.patch("/{goal_id}/progress", response_model=SavingsGoalResponse)
def add_progress(goal_id: str, body: SavingsGoalProgress, user: dict = Depends(get_current_user)):
    db = get_db()
    ref = db.collection("savings_goals").document(goal_id)
    doc = ref.get()
    if not doc.exists or doc.to_dict().get("user_id") != user["uid"]:
        raise HTTPException(status_code=404, detail="Meta no encontrada")

    current_data = doc.to_dict()
    new_amount = current_data.get("current_amount", 0) + body.amount

    # No permitir monto negativo
    if new_amount < 0:
        raise HTTPException(status_code=400, detail="El monto ahorrado no puede ser negativo")

    update_data = {"current_amount": new_amount}

    # Marcar como completada si alcanzó el objetivo
    if new_amount >= current_data.get("target_amount", 0) and not current_data.get("completed_at"):
        update_data["completed_at"] = datetime.now(timezone.utc).isoformat()
    # Desmarcar si el monto baja del objetivo
    elif new_amount < current_data.get("target_amount", 0) and current_data.get("completed_at"):
        update_data["completed_at"] = None

    ref.update(update_data)
    return doc_to_dict(ref.get())


@router.delete("/{goal_id}", status_code=204)
def delete_goal(goal_id: str, user: dict = Depends(get_current_user)):
    db = get_db()
    ref = db.collection("savings_goals").document(goal_id)
    doc = ref.get()
    if not doc.exists or doc.to_dict().get("user_id") != user["uid"]:
        raise HTTPException(status_code=404, detail="Meta no encontrada")
    ref.delete()
