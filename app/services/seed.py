from datetime import datetime, timezone
from app.config import get_db

DEFAULT_CATEGORIES = [
    {"name": "Alimentación", "subcategories": [
        {"id": "alim_super", "name": "Supermercado"},
        {"id": "alim_rest", "name": "Restaurantes"},
        {"id": "alim_deliv", "name": "Delivery"},
    ]},
    {"name": "Transporte", "subcategories": [
        {"id": "trans_pub", "name": "Transporte público"},
        {"id": "trans_taxi", "name": "Taxi/App"},
        {"id": "trans_comb", "name": "Combustible"},
    ]},
    {"name": "Vivienda", "subcategories": [
        {"id": "viv_alq", "name": "Alquiler"},
        {"id": "viv_serv", "name": "Servicios (luz, agua, gas)"},
        {"id": "viv_mant", "name": "Mantenimiento"},
    ]},
    {"name": "Salud", "subcategories": [
        {"id": "sal_med", "name": "Medicinas"},
        {"id": "sal_cons", "name": "Consultas"},
        {"id": "sal_seg", "name": "Seguro"},
    ]},
    {"name": "Entretenimiento", "subcategories": [
        {"id": "ent_stream", "name": "Streaming"},
        {"id": "ent_salidas", "name": "Salidas"},
        {"id": "ent_hobbies", "name": "Hobbies"},
    ]},
    {"name": "Educación", "subcategories": [
        {"id": "edu_cursos", "name": "Cursos"},
        {"id": "edu_libros", "name": "Libros"},
        {"id": "edu_mat", "name": "Materiales"},
    ]},
    {"name": "Ingresos", "subcategories": [
        {"id": "ing_sueldo", "name": "Sueldo"},
        {"id": "ing_free", "name": "Freelance"},
        {"id": "ing_otros", "name": "Otros ingresos"},
    ]},
]


def seed_categories_for_user(uid: str):
    """Crea las categorías por defecto para un usuario nuevo."""
    db = get_db()
    categories_ref = db.collection("categories")

    for cat in DEFAULT_CATEGORIES:
        categories_ref.add({
            "name": cat["name"],
            "subcategories": cat["subcategories"],
            "user_id": uid,
            "created_at": datetime.now(timezone.utc).isoformat(),
        })


async def seed_default_categories():
    """Legacy: ya no se usa. Las categorías se crean por usuario al registrarse."""
    pass
