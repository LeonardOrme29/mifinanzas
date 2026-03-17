import os
import httpx
from fastapi import APIRouter, HTTPException
from firebase_admin import auth

from app.models.auth import AuthRequest, AuthResponse, RefreshTokenRequest, RefreshTokenResponse
from app.services.seed import seed_categories_for_user

router = APIRouter(prefix="/auth", tags=["auth"])

FIREBASE_API_KEY = os.getenv("FIREBASE_API_KEY", "")
FIREBASE_SIGN_IN_URL = f"https://identitytoolkit.googleapis.com/v1/accounts:signInWithPassword?key={FIREBASE_API_KEY}"
FIREBASE_SIGN_UP_URL = f"https://identitytoolkit.googleapis.com/v1/accounts:signUp?key={FIREBASE_API_KEY}"
FIREBASE_REFRESH_URL = "https://securetoken.googleapis.com/v1/token"


@router.post("/register", response_model=AuthResponse, status_code=201)
def register(body: AuthRequest):
    # 1. Crear usuario (Admin SDK)
    try:
        user = auth.create_user(email=body.email, password=body.password)
    except auth.EmailAlreadyExistsError:
        raise HTTPException(status_code=409, detail="El correo ya está registrado")
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

    # 2. LOGIN para obtener el token (REST API)
    print(FIREBASE_API_KEY)
    # Cambiamos FIREBASE_SIGN_UP_URL por FIREBASE_SIGN_IN_URL
    resp = httpx.post(FIREBASE_SIGN_IN_URL, json={
        "email": body.email,
        "password": body.password,
        "returnSecureToken": True,
    })

    if resp.status_code != 200:
        raise HTTPException(
            status_code=500, 
        )

    data = resp.json()

    # Crear categorías por defecto para el usuario nuevo
    seed_categories_for_user(user.uid)

    return AuthResponse(
        uid=user.uid,
        email=body.email,
        token=data["idToken"],
        refreshToken=data["refreshToken"]
    )


@router.post("/login", response_model=AuthResponse)
def login(body: AuthRequest):
    resp = httpx.post(FIREBASE_SIGN_IN_URL, json={
        "email": body.email,
        "password": body.password,
        "returnSecureToken": True,
    })

    if resp.status_code != 200:
        error_message = resp.json().get("error", {}).get("message", "")
        if "EMAIL_NOT_FOUND" in error_message or "INVALID_PASSWORD" in error_message:
            raise HTTPException(status_code=401, detail="Correo o contraseña incorrectos")
        if "INVALID_LOGIN_CREDENTIALS" in error_message:
            raise HTTPException(status_code=401, detail="Correo o contraseña incorrectos")
        raise HTTPException(status_code=401, detail="Error de autenticación")

    data = resp.json()
    return AuthResponse(
        uid=data["localId"],
        email=body.email,
        token=data["idToken"],
        refreshToken=data["refreshToken"]
    )


@router.post("/refresh", response_model=RefreshTokenResponse)
def refresh_token(body: RefreshTokenRequest):
    """Refrescar el access token usando el refresh token de Firebase"""
    resp = httpx.post(FIREBASE_REFRESH_URL, json={
        "grant_type": "refresh_token",
        "refresh_token": body.refreshToken,
    }, params={"key": FIREBASE_API_KEY})

    if resp.status_code != 200:
        raise HTTPException(status_code=401, detail="Token inválido o expirado")

    data = resp.json()
    return RefreshTokenResponse(token=data["id_token"])
