"""
Recovery Manager — Handles the retrieval and restoration of corrupted/deleted files
from the backup vault, and time-travel versioning.
"""
import os
import shutil
import logging
from sqlalchemy.orm import Session

from app.db.repositories.backup_repo import get_last_backup, get_all_backups
from app.core.verification.hash_generator import generate_hash


logger = logging.getLogger(__name__)


class RecoveryManager:
    """Manages restoring files from the latest valid backup."""

    @staticmethod
    def restore_latest(file_path: str, db: Session) -> bool:
        """
        Restores the latest backup of `file_path` from the vault.
        Returns True if successful, False otherwise.
        """
        record = get_last_backup(db, file_path)

        if not record:
            logger.error(f"[RECOVERY FAIL] No backup history found for {file_path}")
            return False

        if not record.backup_path or not os.path.exists(record.backup_path):
            logger.error(f"[RECOVERY FAIL] Vault file missing at {record.backup_path}")
            return False

        # Verify the vault file hasn't been tampered with
        if record.vault_hash:
            vault_hash = generate_hash(record.backup_path)
            if vault_hash != record.vault_hash:
                logger.error(f"[RECOVERY FAIL] Vault file itself is corrupted! {record.backup_path}")
                return False

        # Everything is intact → Restore!
        try:
            import tempfile
            from app.core.security.encryption import decrypt_file
            from app.core.security.compression import decompress_file
            
            # Ensure the directory of the original file exists (in case it was deleted)
            os.makedirs(os.path.dirname(file_path), exist_ok=True)
            
            with tempfile.TemporaryDirectory() as tmpdir:
                temp_gz = os.path.join(tmpdir, "temp.gz")
                
                # Step A: Decrypt
                decrypt_file(record.backup_path, temp_gz)
                
                # Step B: Decompress directly to the original file_path
                decompress_file(temp_gz, file_path)
                
            logger.info(f"[RESTORE SUCCESS] {os.path.basename(file_path)} recovered securely from vault.")
            return True
        except Exception as e:
            logger.exception(f"[RECOVERY ERROR] Failed to recover file: {e}")
            return False
