import uuid
from datetime import datetime, timezone
from fastapi import APIRouter, Depends, HTTPException

from app.config import get_db
from app.dependencies import get_current_user
from app.models.category import (
    CategoryCreate, CategoryUpdate, CategoryResponse,
    SubcategoryCreate, SubcategoryResponse,
)
from app.services.firestore import doc_to_dict

router = APIRouter(prefix="/categories", tags=["categories"])


def _get_user_category_ref(db, category_id: str, uid: str):
    """Obtiene referencia a categoría verificando que pertenece al usuario."""
    ref = db.collection("categories").document(category_id)
    doc = ref.get()
    if not doc.exists:
        raise HTTPException(status_code=404, detail="Categoría no encontrada")
    data = doc.to_dict()
    if data.get("user_id") != uid:
        raise HTTPException(status_code=404, detail="Categoría no encontrada")
    return ref, doc


@router.get("/", response_model=list[CategoryResponse])
def list_categories(user: dict = Depends(get_current_user)):
    db = get_db()
    docs = (
        db.collection("categories")
        .where("user_id", "==", user["uid"])
        .order_by("created_at")
        .stream()
    )
    return [doc_to_dict(d) for d in docs]


@router.get("/{category_id}", response_model=CategoryResponse)
def get_category(category_id: str, user: dict = Depends(get_current_user)):
    db = get_db()
    ref, doc = _get_user_category_ref(db, category_id, user["uid"])
    return doc_to_dict(doc)


@router.post("/", response_model=CategoryResponse, status_code=201)
def create_category(body: CategoryCreate, user: dict = Depends(get_current_user)):
    db = get_db()
    data = {
        "name": body.name,
        "subcategories": [],
        "user_id": user["uid"],
        "created_at": datetime.now(timezone.utc).isoformat(),
    }
    _, doc_ref = db.collection("categories").add(data)
    data["id"] = doc_ref.id
    return data


@router.put("/{category_id}", response_model=CategoryResponse)
def update_category(category_id: str, body: CategoryUpdate, user: dict = Depends(get_current_user)):
    db = get_db()
    ref, _ = _get_user_category_ref(db, category_id, user["uid"])
    ref.update({"name": body.name})
    return doc_to_dict(ref.get())


@router.delete("/{category_id}", status_code=204)
def delete_category(category_id: str, user: dict = Depends(get_current_user)):
    db = get_db()
    ref, _ = _get_user_category_ref(db, category_id, user["uid"])
    ref.delete()


# --- Subcategories ---

@router.post("/{category_id}/subcategories", response_model=SubcategoryResponse, status_code=201)
def add_subcategory(category_id: str, body: SubcategoryCreate, user: dict = Depends(get_current_user)):
    db = get_db()
    ref, _ = _get_user_category_ref(db, category_id, user["uid"])

    sub = {"id": uuid.uuid4().hex[:8], "name": body.name}
    from google.cloud.firestore_v1 import ArrayUnion
    ref.update({"subcategories": ArrayUnion([sub])})
    return sub


@router.put("/{category_id}/subcategories/{sub_id}", response_model=SubcategoryResponse)
def update_subcategory(category_id: str, sub_id: str, body: SubcategoryCreate, user: dict = Depends(get_current_user)):
    db = get_db()
    ref, doc = _get_user_category_ref(db, category_id, user["uid"])

    data = doc.to_dict()
    subs = data.get("subcategories", [])
    found = False
    for s in subs:
        if s["id"] == sub_id:
            s["name"] = body.name
            found = True
            break
    if not found:
        raise HTTPException(status_code=404, detail="Subcategoría no encontrada")

    ref.update({"subcategories": subs})
    return {"id": sub_id, "name": body.name}


@router.delete("/{category_id}/subcategories/{sub_id}", status_code=204)
def delete_subcategory(category_id: str, sub_id: str, user: dict = Depends(get_current_user)):
    db = get_db()
    ref, doc = _get_user_category_ref(db, category_id, user["uid"])

    data = doc.to_dict()
    subs = data.get("subcategories", [])
    new_subs = [s for s in subs if s["id"] != sub_id]
    if len(new_subs) == len(subs):
        raise HTTPException(status_code=404, detail="Subcategoría no encontrada")

    ref.update({"subcategories": new_subs})
