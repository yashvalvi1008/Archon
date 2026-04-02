import os
import sqlite3
import shutil
from datetime import datetime
from app.utils.logger import log_info, log_error


def run_sqlite_backup(config: dict) -> str:
    """
    Performs SQLite backup using Python's built-in sqlite3 module.
    Zero external dependencies — uses the online backup API for a safe hot copy.
    Args:
        config (dict): Must contain 'database' key with path to the .db file.
    Returns:
        str: path to the backup .db file
    """
    source_path = config["database"]  # For SQLite, 'database' is the file path
    if not os.path.exists(source_path):
        raise FileNotFoundError(f"SQLite database not found at: {source_path}")

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    db_name = os.path.splitext(os.path.basename(source_path))[0]
    filename = f"{db_name}_{timestamp}.db"
    tmp_dir = os.path.join("backups", "tmp")
    os.makedirs(tmp_dir, exist_ok=True)
    filepath = os.path.join(tmp_dir, filename)

    log_info(f"Starting SQLite backup: {filename}")
    try:
        # Use the safe online backup API — works even on a live database
        source_conn = sqlite3.connect(source_path)
        dest_conn   = sqlite3.connect(filepath)
        source_conn.backup(dest_conn)
        dest_conn.close()
        source_conn.close()
        log_info(f"SQLite backup successful: {filepath}")
        return filepath
    except Exception as e:
        log_error(f"SQLite Backup Failed: {e}")
        raise
