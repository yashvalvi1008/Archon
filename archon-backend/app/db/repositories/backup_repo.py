"""
BackupRepository — MySQL-backed CRUD for BackupRecord.
"""
from datetime import datetime
from sqlalchemy.orm import Session
from app.db.models.backup import BackupRecord


def save_backup_record(
    db: Session, file_path: str, hash_value: str, backup_type: str, backup_path: str, vault_hash: str = None
) -> BackupRecord:
    """Insert a new backup record and return it."""
    record = BackupRecord(
        file_path=file_path,
        backup_path=backup_path,
        hash=hash_value,
        vault_hash=vault_hash,
        backup_type=backup_type,
        created_at=datetime.now(),
    )
    db.add(record)
    db.commit()
    db.refresh(record)
    return record


def get_last_backup(db: Session, file_path: str) -> BackupRecord | None:
    """Return the most recent BackupRecord for a given file path, or None."""
    return (
        db.query(BackupRecord)
        .filter(BackupRecord.file_path == file_path)
        .order_by(BackupRecord.created_at.desc())
        .first()
    )


def get_all_backups(db: Session) -> list[BackupRecord]:
    """Return all backup records ordered newest-first."""
    return db.query(BackupRecord).order_by(BackupRecord.created_at.desc()).all()


def get_backup_by_path(file_path: str):
    """
    Legacy compatibility shim used by integrity_checker.
    Opens its own session — prefer get_last_backup() with injected session.
    """
    from app.db.session import SessionLocal
    db = SessionLocal()
    try:
        return get_last_backup(db, file_path)
    finally:
        db.close()