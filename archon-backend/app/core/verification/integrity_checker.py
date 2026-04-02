from app.core.verification.hash_generator import generate_hash
from app.db.repositories.backup_repo import get_backup_by_path
from app.utils.logger import log_info, log_error


def verify_backup(file_path: str) -> bool:
    """
    Verifies integrity of a backup file using DB-stored hash.
    Returns True if verified, False if tampered.
    Raises Exception if backup record not found.
    """

    # 🔹 Fetch stored metadata from DB
    record = get_backup_by_path(file_path)

    if not record:
        log_error(f"No backup record found for: {file_path}")
        raise Exception(f"Backup record not found for {file_path}")

    # 🔹 Extract stored hash (SQLAlchemy object or dict)
    stored_hash = getattr(record, "hash", None) or record.get("hash")

    if not stored_hash:
        log_error(f"No hash value found for backup: {file_path}")
        raise Exception(f"Hash missing in DB for {file_path}")

    # 🔹 Generate fresh hash of the file
    current_hash = generate_hash(file_path)

    # 🔹 Compare hashes
    if stored_hash == current_hash:
        log_info(f"Integrity Verified ✅ for {file_path}")
        return True
    else:
        log_error(f"File Tampered ❌: {file_path}")
        return False


# Alias used by restore_service and other callers
verify_file = verify_backup