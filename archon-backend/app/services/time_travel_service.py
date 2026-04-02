"""
Time Travel Service — thin orchestration layer between API and time_travel engine.
"""
from sqlalchemy.orm import Session
from app.core.recovery.time_travel import list_versions, restore_to_version


def get_versions(file_path: str, db: Session) -> list[dict]:
    """Returns all available backup versions for a given file path."""
    return list_versions(file_path, db)


def restore_version(backup_id: int, target_file_path: str, db: Session) -> dict:
    """Restores a file to the exact state of the given backup_id."""
    return restore_to_version(backup_id, target_file_path, db)
