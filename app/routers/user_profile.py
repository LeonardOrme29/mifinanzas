from datetime import datetime, timezone
from fastapi import APIRouter, Depends, HTTPException

from app.config import get_db
from app.dependencies import get_current_user
from app.models.user_profile import UserProfileCreate, UserProfileUpdate, UserProfileResponse
from app.services.firestore import doc_to_dict

router = APIRouter(prefix="/user-profile", tags=["user-profile"])


def _get_profile_doc(db, uid: str):
    """Busca el perfil del usuario en Firestore."""
    docs = list(
        db.collection("user_profiles")
        .where("user_id", "==", uid)
        .limit(1)
        .stream()
    )
    if not docs:
        return None, None
    return docs[0].reference, doc_to_dict(docs[0])


@router.get("/", response_model=UserProfileResponse | None)
def get_profile(user: dict = Depends(get_current_user)):
    db = get_db()
    _, data = _get_profile_doc(db, user["uid"])
    if not data:
        return None
    return data


@router.post("/", response_model=UserProfileResponse, status_code=201)
def create_or_update_profile(body: UserProfileCreate, user: dict = Depends(get_current_user)):
    db = get_db()
    ref, existing = _get_profile_doc(db, user["uid"])

    now = datetime.now(timezone.utc).isoformat()

    if existing:
        # Actualizar perfil existente
        update_data = {
            "monthly_salary": body.monthly_salary,
            "updated_at": now,
        }
        ref.update(update_data)
        updated = doc_to_dict(ref.get())
        return updated
    else:
        # Crear perfil nuevo
        data = body.model_dump()
        data["user_id"] = user["uid"]
        data["created_at"] = now
        data["updated_at"] = now
        _, doc_ref = db.collection("user_profiles").add(data)
        data["id"] = doc_ref.id
        return data


@router.put("/", response_model=UserProfileResponse)
def update_profile(body: UserProfileUpdate, user: dict = Depends(get_current_user)):
    db = get_db()
    ref, existing = _get_profile_doc(db, user["uid"])

    if not existing:
        raise HTTPException(status_code=404, detail="Perfil no encontrado")

    update_data = body.model_dump(exclude_none=True)
    if not update_data:
        raise HTTPException(status_code=400, detail="No hay campos para actualizar")

    update_data["updated_at"] = datetime.now(timezone.utc).isoformat()
    ref.update(update_data)
    return doc_to_dict(ref.get())
