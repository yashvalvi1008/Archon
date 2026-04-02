"""
Backup Strategy — decides whether to perform a full, incremental, or skip backup.
"""
from datetime import datetime, timedelta, timezone
from sqlalchemy.orm import Session

from app.db.repositories.backup_repo import get_last_backup


# Age threshold: if the last backup is older than this, force a full backup
FULL_BACKUP_THRESHOLD_HOURS = 24


def decide_backup_type(
    file_path: str,
    current_hash: str,
    db: Session,
) -> str:
    """
    Legacy strategy for file-based backups.
    Returns one of: "full" | "incremental" | "skip"
    """
    last = get_last_backup(db, file_path)

    if last is None:
        return "full"

    # Both stored timestamp and current time should be local naive datetimes
    last_time = last.created_at
    if last_time.tzinfo is not None:
        last_time = last_time.replace(tzinfo=None)

    age = datetime.now() - last_time
    if age > timedelta(hours=FULL_BACKUP_THRESHOLD_HOURS):
        return "full"

    if last.hash != current_hash:
        return "incremental"

    return "skip"


def decide_db_backup_type(job_name: str, db: Session) -> str:
    """
    Day-based strategy for smart database backups.
    Returns: "full" or "incremental"
    
    Rules:
    1. If no previous full backup exists for this job, return 'full'.
    2. If today is Sunday (weekday == 6), return 'full'.
    3. Else (Monday-Saturday), return 'incremental'.
    """
    from app.db.models.backup import BackupRecord
    
    # Check if a full backup exists for this target
    # The backup engine logs 'file_path' = job_name for DB backups
    last_full = db.query(BackupRecord).filter(
        BackupRecord.file_path == job_name,
        BackupRecord.backup_type == "full"
    ).first()

    if not last_full:
        return "full"

    # Sunday is index 6
    if datetime.now().weekday() == 6:
        return "full"

    return "incremental"
