from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.core.security.auth import require_admin
from app.db.repositories.user_repo import delete_user, list_users, set_user_disabled
from app.db.repositories.log_repo import add_log
from app.db.session import get_db

router = APIRouter()


class UpdateUserRequest(BaseModel):
    disabled: bool | None = None
    connected: bool | None = None
    databaseName: str | None = None


@router.get("")
def get_users(db: Session = Depends(get_db), _admin=Depends(require_admin)):
    rows = []
    for u in list_users(db):
        rows.append(
            {
                "id": u.id,
                "username": u.username,
                "email": u.email,
                "databaseName": u.database_name or "",
                "lastBackupAt": u.last_backup_at.isoformat() if u.last_backup_at else None,
                "disabled": bool(u.disabled),
                "connected": bool(u.connected),
                "role": u.role,
                "createdAt": u.created_at.isoformat() if u.created_at else None,
            }
        )
    return rows


@router.patch("/{user_id}")
def patch_user(user_id: int, payload: UpdateUserRequest, db: Session = Depends(get_db), admin=Depends(require_admin)):
    # Only disabled is wired to the UI today.
    if payload.disabled is None:
        raise HTTPException(status_code=400, detail="disabled is required")

    try:
        u = set_user_disabled(db, user_id, payload.disabled)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))

    add_log(
        db,
        level="warn" if u.disabled else "info",
        context="system",
        message=f"Admin {admin.email} set disabled={u.disabled} for {u.email}",
        actor_email=admin.email,
    )

    return {"ok": True}


@router.delete("/{user_id}")
def remove_user(user_id: int, db: Session = Depends(get_db), admin=Depends(require_admin)):
    if admin.id == user_id:
        raise HTTPException(status_code=400, detail="You cannot delete yourself")

    try:
        delete_user(db, user_id)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))

    add_log(
        db,
        level="warn",
        context="system",
        message=f"Admin {admin.email} deleted user id={user_id}",
        actor_email=admin.email,
    )

    return {"ok": True}

