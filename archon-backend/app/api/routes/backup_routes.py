from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel
from typing import Optional
from sqlalchemy.orm import Session

from app.services.backup_service import execute_backup
from app.services.multi_db_backup_service import run_multi_db_backup
from app.services.incremental_backup_service import run_incremental_backup
from app.core.connectors.remote_db_connector import run_remote_backup
from app.config.db_config import DB_CONFIG
from app.db.session import SessionLocal
from app.db.repositories.backup_repo import get_all_backups
import os
from app.core.security.auth import get_current_user
from app.db.repositories.log_repo import add_log

router = APIRouter()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

class DBConfig(BaseModel):
    db_type: str            # "mysql" | "postgres" | "mongo" | "sqlite"
    database: str           # DB name, or full path for SQLite
    host: Optional[str]     = "localhost"
    port: Optional[int]     = None
    user: Optional[str]     = None
    password: Optional[str] = None

class SSHConfig(BaseModel):
    host: str
    port: int               = 22
    username: str           = "root"
    password: Optional[str] = None
    key_path: Optional[str] = None   # Path to a local private key file

@router.post("/create", summary="Trigger a Single-DB Backup")
def trigger_backup(db: Session = Depends(get_db), user=Depends(get_current_user)):
    """
    Creates a new backup for the specific user's MySQL DB, seals it in the blockchain,
    and replicates it across all storage nodes.
    """
    if not user.connected or not user.db_host:
        raise HTTPException(status_code=400, detail="Database connection not configured for this user.")
        
    user_db_config = {
        "host": user.db_host,
        "port": user.db_port or 3306,
        "user": user.db_user,
        "password": user.db_password,
        "database": user.database_name
    }
    
    try:
        result = execute_backup(user_db_config)
        try:
            add_log(db, level="info", context="backup", message=f"Full backup triggered for {user.database_name}", actor_email=user.email)
        except Exception:
            pass
        return {"status": "success", "data": result}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("", summary="List Backup Records")
def list_backups(db: Session = Depends(get_db), _user=Depends(get_current_user)):
    """
    Lists backup records stored in the metadata DB (newest first).
    Adds `size_bytes` if the backup artifact exists on disk.
    """
    rows = []
    for r in get_all_backups(db):
        size_bytes = None
        try:
            if r.backup_path and os.path.exists(r.backup_path):
                size_bytes = os.path.getsize(r.backup_path)
        except Exception:
            size_bytes = None

        rows.append(
            {
                "id": r.id,
                "file_path": r.file_path,
                "backup_path": r.backup_path,
                "hash": r.hash,
                "vault_hash": r.vault_hash,
                "backup_type": r.backup_type,
                "created_at": r.created_at.isoformat() if r.created_at else None,
                "size_bytes": size_bytes,
            }
        )

    return {"rows": rows, "count": len(rows)}

@router.post("/multi-db", summary="Multi-Database Backup Bundle")
def trigger_multi_db_backup(configs: list[DBConfig], db: Session = Depends(get_db), user=Depends(get_current_user)):
    """
    Accepts a list of database configurations.
    Dumps each one, hashes every file, seals them in the blockchain,
    bundles everything (+ a manifest.json) into a ZIP, and replicates
    the archive across all distributed storage nodes.
    """
    try:
        result = run_multi_db_backup([c.model_dump() for c in configs], db)
        add_log(db, level="info", context="backup", message="Multi-db backup triggered", actor_email=user.email)
        return result
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/incremental", summary="Run Incremental Backup (Log-Based)")
def trigger_incremental_backup(config: DBConfig, db: Session = Depends(get_db), user=Depends(get_current_user)):
    """
    Runs a log-based incremental backup for a single database:
    - **MySQL** — dumps binary log events since the last saved binlog position
    - **PostgreSQL** — streams WAL delta using pg_basebackup
    - **MongoDB** — dumps oplog entries since the last stored epoch timestamp

    The new log cursor is saved automatically to the DB so the next
    incremental run picks up exactly where this one left off.
    """
    try:
        result = run_incremental_backup(config.model_dump(), db)
        add_log(db, level="info", context="backup", message="Incremental backup triggered", actor_email=user.email)
        return result
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


class RemoteBackupRequest(BaseModel):
    ssh: SSHConfig
    db: DBConfig

@router.post("/remote", summary="Remote Database Backup via SSH")
def trigger_remote_backup(request: RemoteBackupRequest, db: Session = Depends(get_db), user=Depends(get_current_user)):
    """
    SSHes into a remote server, executes the correct dump command there,
    pulls the file back via SFTP, then hashes, seals in the blockchain,
    and replicates to all distributed storage nodes.

    - `ssh` block: connection details for the remote server
    - `db` block: database credentials as seen FROM the remote server
    """
    try:
        result = run_remote_backup(
            ssh_config=request.ssh.model_dump(),
            db_config=request.db.model_dump(),
            db=db
        )
        add_log(db, level="info", context="backup", message="Remote backup triggered", actor_email=user.email)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
