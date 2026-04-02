from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.core.security.auth import create_access_token, hash_password, verify_password, get_current_user
from app.db.repositories.user_repo import create_user, get_user_by_email, get_user_by_username
from app.db.repositories.log_repo import add_log
from app.db.session import get_db

router = APIRouter()


class RegisterRequest(BaseModel):
    name: str
    email: str
    password: str
    role: str = "user"


class LoginRequest(BaseModel):
    email: str
    password: str


def _normalize_email(email: str) -> str:
    return (email or "").strip().lower()


def _make_username(name: str, email: str) -> str:
    base = (name or "").strip().lower().replace(" ", ".")
    if not base:
        base = (email.split("@")[0] if email and "@" in email else "user")
    base = "".join(ch for ch in base if ch.isalnum() or ch in "._-")
    return base[:40] or "user"


@router.post("/register")
def register(payload: RegisterRequest, db: Session = Depends(get_db)):
    name = (payload.name or "").strip()
    email = _normalize_email(payload.email)
    password = payload.password or ""
    role = "admin" if payload.role == "admin" else "user"

    if not name or not email or not password:
        raise HTTPException(status_code=400, detail="All fields are required")
    if len(password) < 6:
        raise HTTPException(status_code=400, detail="Password must be at least 6 characters")

    if get_user_by_email(db, email):
        raise HTTPException(status_code=409, detail="Email already registered")

    username = _make_username(name, email)
    # ensure unique username
    suffix = 0
    candidate = username
    while get_user_by_username(db, candidate):
        suffix += 1
        candidate = f"{username}{suffix}"
    username = candidate

    user = create_user(db, name=name, username=username, email=email, password_hash=hash_password(password), role=role)
    token = create_access_token(user_id=user.id, role=user.role)
    add_log(db, level="info", context="auth", message=f"User registered: {user.email}", actor_email=user.email)

    return {
        "access_token": token,
        "token_type": "bearer",
        "user": {"id": user.id, "name": user.name, "username": user.username, "email": user.email, "role": user.role},
    }


@router.post("/login")
def login(payload: LoginRequest, db: Session = Depends(get_db)):
    email = _normalize_email(payload.email)
    password = payload.password or ""
    if not email or not password:
        raise HTTPException(status_code=400, detail="Email and password are required")

    user = get_user_by_email(db, email)
    if not user or not verify_password(password, user.password_hash):
        add_log(db, level="warn", context="auth", message=f"Failed login for {email}", actor_email=email)
        raise HTTPException(status_code=401, detail="Invalid email or password")
    if user.disabled:
        raise HTTPException(status_code=403, detail="User disabled")

    token = create_access_token(user_id=user.id, role=user.role)
    add_log(db, level="info", context="auth", message=f"Login: {user.email}", actor_email=user.email)

    return {
        "access_token": token,
        "token_type": "bearer",
        "user": {"id": user.id, "name": user.name, "username": user.username, "email": user.email, "role": user.role},
    }


@router.get("/me")
def me(user=Depends(get_current_user)):
    return {
        "id": user.id, 
        "name": user.name, 
        "username": user.username, 
        "email": user.email, 
        "role": user.role,
        "database_name": user.database_name,
        "connected": user.connected
    }

