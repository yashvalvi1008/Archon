from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.services.restore_service import run_restore
from app.services.time_travel_service import get_versions, restore_version
from app.services.recovery_service import trigger_time_travel_restore, trigger_auto_heal
from app.db.schemas.restore_schema import RestoreJobRequest, AutoHealRequest
from app.db.session import SessionLocal
from app.core.security.auth import get_current_user
from app.db.repositories.log_repo import add_log

router = APIRouter()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

class RestoreToVersionRequest(BaseModel):
    backup_id: int
    target_file_path: str

@router.post("/run", summary="Run a Restore from Distributed Nodes")
def trigger_restore(filename: str, db: Session = Depends(get_db), user=Depends(get_current_user)):
    """
    Transparently locates the fastest healthy node holding the requested backup,
    verifies it computationally, and executes the data restore.
    """
    try:
        run_restore(filename)
        add_log(db, level="info", context="restore", message=f"Restore run for {filename}", actor_email=user.email)
        return {"status": "success", "message": f"Restore completed for {filename}"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/versions", summary="List All Historical Versions (Time-Travel Menu)")
def list_file_versions(file_path: str, db: Session = Depends(get_db), _user=Depends(get_current_user)):
    """
    Returns a chronological list of all available backup versions for a file path.
    Use the `backup_id` from this response to restore to any specific point in time.
    """
    versions = get_versions(file_path, db)
    if not versions:
        raise HTTPException(status_code=404, detail=f"No backup versions found for: {file_path}")
    return {"file_path": file_path, "versions": versions, "count": len(versions)}

@router.post("/to-version", summary="Restore to a Specific Version (Time-Travel)")
def restore_to_version(request: RestoreToVersionRequest, db: Session = Depends(get_db), user=Depends(get_current_user)):
    """
    Restores a file to the **exact state** captured in a given backup version.

    - Verifies vault integrity before restoring (tamper-proof)
    - Decrypts + decompresses the backup
    - Writes the restored file to `target_file_path`
    """
    result = restore_version(request.backup_id, request.target_file_path, db)
    if not result.get("is_valid"):
        raise HTTPException(status_code=400, detail=result.get("error", "Restore failed"))
    add_log(db, level="info", context="restore", message=f"Restore to version backup_id={request.backup_id}", actor_email=user.email)
    return result

@router.post("/database", summary="Time Travel & Restore to Live Database")
def restore_live_database(request: RestoreJobRequest, db: Session = Depends(get_db), user=Depends(get_current_user)):
    """
    Decrypts a backup file from the vault and natively loads it into the target Database.
    """
    result = trigger_time_travel_restore(db, request)
    if result.get("status") == "error":
        raise HTTPException(status_code=500, detail=result.get("message"))
    add_log(db, level="info", context="restore", message=f"Restore database backup_id={request.backup_id}", actor_email=user.email)
    return result

@router.post("/self-heal", summary="Auto-Heal Missing Cluster Files")
def auto_heal_file(request: AutoHealRequest, db: Session = Depends(get_db), user=Depends(get_current_user)):
    """
    Scans all nodes for a specific missing file and dynamically reconstructs it.
    """
    result = trigger_auto_heal(db, request.file_path)
    if result.get("status") == "error":
        raise HTTPException(status_code=500, detail=result.get("message"))
    add_log(db, level="info", context="system", message=f"Auto-heal requested for {request.file_path}", actor_email=user.email)
    return result
