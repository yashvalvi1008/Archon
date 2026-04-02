from fastapi import APIRouter, HTTPException, Depends
from sqlalchemy.orm import Session
from app.db.session import SessionLocal
from app.core.verification.chain_validator import validate_chain
from app.services.verification_service import verify_backup_service
from app.db.repositories.backup_repo import get_all_backups
from app.core.security.auth import get_current_user
from app.db.repositories.log_repo import add_log

router = APIRouter()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@router.get("/chain", summary="Verify Blockchain Ledger")
def verify_ledger(db: Session = Depends(get_db), user=Depends(get_current_user)):
    """
    Runs the cryptographic validator over the entire backup chain.
    """
    result = validate_chain(db)
    if not result["is_valid"]:
        raise HTTPException(status_code=400, detail=result["message"])
    add_log(db, level="info", context="verify", message="Chain verification ran", actor_email=user.email)
    return {"status": "secure", "detail": result["message"]}

@router.get("/file", summary="Verify Single Backup File")
def verify_file(filename: str, db: Session = Depends(get_db), user=Depends(get_current_user)):
    """
    Verifies the integrity of a single physical backup file.
    """
    import os
    file_path = os.path.join("backups", filename)
    result = verify_backup_service(file_path)
    if not result["is_valid"]:
        raise HTTPException(status_code=400, detail=result.get("error", "Hash mismatch. Tampering detected!"))
    add_log(db, level="info", context="verify", message=f"File verification ran for {filename}", actor_email=user.email)
    return {"status": "secure", "computed_hash": result["computed_hash"]}


@router.get("/hash", summary="Verify Backup By SHA-256")
def verify_by_hash(hash: str, db: Session = Depends(get_db), user=Depends(get_current_user)):
    """
    Looks up a BackupRecord by stored SHA-256 hash and verifies the underlying artifact.
    """
    h = (hash or "").strip().lower()
    if not h:
        raise HTTPException(status_code=400, detail="hash is required")

    record = None
    for r in get_all_backups(db):
        if (r.hash or "").strip().lower() == h:
            record = r
            break

    if not record:
        return {"match": False}

    result = verify_backup_service(record.backup_path)
    if not result["is_valid"]:
        raise HTTPException(status_code=400, detail=result.get("error", "Hash mismatch. Tampering detected!"))
    add_log(db, level="info", context="verify", message="Hash verification succeeded", actor_email=user.email)

    return {
        "match": True,
        "verified": True,
        "backup": {
            "id": record.id,
            "file_path": record.file_path,
            "backup_type": record.backup_type,
            "created_at": record.created_at.isoformat() if record.created_at else None,
            "hash": record.hash,
            "backup_path": record.backup_path,
        },
        "computed_hash": result.get("computed_hash"),
    }
