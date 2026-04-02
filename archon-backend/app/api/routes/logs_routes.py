from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.security.auth import require_admin
from app.db.repositories.log_repo import list_logs
from app.db.session import get_db

router = APIRouter()


@router.get("")
def get_logs(
    level: str | None = None,
    query: str | None = None,
    limit: int = 50,
    db: Session = Depends(get_db),
    _admin=Depends(require_admin),
):
    rows = []
    for r in list_logs(db, level=level, query=query, limit=limit):
        rows.append(
            {
                "id": r.id,
                "createdAt": r.created_at.isoformat() if r.created_at else None,
                "level": r.level,
                "context": r.context,
                "message": r.message,
            }
        )
    return {"rows": rows, "count": len(rows)}

