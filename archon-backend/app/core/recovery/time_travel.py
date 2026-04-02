"""
Time Travel — Point-in-time recovery using versioned backup records.

Provides:
  list_versions()      — show all saved backups for a file
  restore_to_version() — roll back a file to any historical backup
"""
import os
import tempfile
import logging
from sqlalchemy.orm import Session

from app.db.models.backup import BackupRecord
from app.db.repositories.backup_repo import get_all_backups
from app.core.verification.hash_generator import generate_hash
from app.core.security.encryption import decrypt_file
from app.core.security.compression import decompress_file

logger = logging.getLogger(__name__)


def list_versions(file_path: str, db: Session) -> list[dict]:
    """
    Returns all versioned backups for a given original file path,
    ordered oldest → newest so they read like a timeline.
    """
    records = (
        db.query(BackupRecord)
        .filter(BackupRecord.file_path == file_path)
        .order_by(BackupRecord.created_at.asc())
        .all()
    )

    return [
        {
            "backup_id":   r.id,
            "backup_type": r.backup_type,
            "hash":        r.hash,
            "backup_path": r.backup_path,
            "timestamp":   r.created_at.isoformat(),
        }
        for r in records
    ]


def restore_to_version(backup_id: int, target_file_path: str, db: Session) -> dict:
    """
    Restores a file to the exact state captured in the given BackupRecord ID.

    Pipeline:
      1. Fetch the BackupRecord by backup_id
      2. Verify the vault file's hash hasn't been tampered with
      3. Decrypt the vault file
      4. Decompress it to target_file_path
      5. Return success info with the restored timestamp

    Args:
        backup_id:        ID of the BackupRecord to restore from.
        target_file_path: Where to write the restored file.
        db:               SQLAlchemy session.

    Returns:
        Dict with status, restored timestamp, and hash.
    """
    record: BackupRecord = db.query(BackupRecord).filter(BackupRecord.id == backup_id).first()

    if not record:
        return {"is_valid": False, "error": f"No backup record found with id={backup_id}"}

    vault_path = record.backup_path

    # ── 1. Check vault file exists ────────────────────────────────────────────
    if not os.path.exists(vault_path):
        return {
            "is_valid": False,
            "error":    f"Vault file missing on disk: {vault_path}"
        }

    # ── 2. Verify vault integrity ─────────────────────────────────────────────
    if record.vault_hash:
        current_vault_hash = generate_hash(vault_path)
        if current_vault_hash != record.vault_hash:
            return {
                "is_valid": False,
                "error":    f"Vault tampered! Vault hash mismatch for backup_id={backup_id}"
            }

    # ── 3. Decrypt + Decompress to target ────────────────────────────────────
    try:
        os.makedirs(os.path.dirname(os.path.abspath(target_file_path)), exist_ok=True)

        with tempfile.TemporaryDirectory() as tmpdir:
            temp_gz = os.path.join(tmpdir, "temp_restore.gz")
            decrypt_file(vault_path, temp_gz)
            decompress_file(temp_gz, target_file_path)

        logger.info(f"[TIME-TRAVEL] Restored to version {backup_id} at {record.created_at}")
        return {
            "is_valid":          True,
            "backup_id":         backup_id,
            "restored_timestamp": record.created_at.isoformat(),
            "restored_hash":     record.hash,
            "target":            target_file_path,
        }

    except Exception as e:
        logger.exception(f"[TIME-TRAVEL] Restore failed for backup_id={backup_id}: {e}")
        return {"is_valid": False, "error": str(e)}
