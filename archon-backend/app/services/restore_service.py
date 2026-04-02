from app.core.restore_engine.mysql_restore import MySQLRestore
from app.core.verification.integrity_checker import verify_file
from app.core.storage.distributor import retrieve_file
from app.db.session import SessionLocal

def run_restore(filename):
    print(f"[*] Locating file {filename} in distributed cluster...")
    db = SessionLocal()
    try:
        file_path = retrieve_file(db, filename)
        if not file_path:
            print("🚨 CRITICAL: File not found on any active storage node.")
            return
    finally:
        db.close()
    # 🔐 Verify before restore
    if not verify_file(file_path):
        print("❌ Restore aborted due to tampering")
        return

    restore = MySQLRestore(
        db_name="test_db",
        user="root"
    )

    restore.restore_backup(file_path)