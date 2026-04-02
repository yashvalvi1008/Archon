"""
Recovery Service — Ties time-travel decryption to database restoration plugins.
"""
import os
from sqlalchemy.orm import Session
from app.utils.logger import root_logger as logger

def trigger_time_travel_restore(db: Session, request):
    """
    1. Triggers time_travel.py to decrypt the backup file.
    2. Uses BaseRestoreEngine plugins to load data into the live DB.
    """
    from app.core.recovery.time_travel import restore_to_version
    from app.config.settings import BACKUP_DIR
    
    # Decrypt the file temporarily
    temp_restored_file = os.path.join(BACKUP_DIR, "temp", f"restore_{request.backup_id}.sql")
    os.makedirs(os.path.dirname(temp_restored_file), exist_ok=True)
    
    logger.info(f"[RECOVERY SERVICE] Decrypting Backup ID {request.backup_id}...")
    result = restore_to_version(request.backup_id, temp_restored_file, db)
    
    if not result.get("is_valid"):
        return {"status": "error", "message": result.get("error")}

    logger.info(f"[RECOVERY SERVICE] Decryption successful. Triggering {request.target_type.upper()} loading...")
    
    config = {
        "host": request.target_host,
        "port": request.target_port,
        "user": request.target_user,
        "password": request.target_password,
        "database": request.target_db
    }

    success = False
    try:
        if request.target_type == "mysql":
            from app.core.restore_engine.mysql_restore import MySQLRestore
            success = MySQLRestore().restore_database(config, temp_restored_file)
        elif request.target_type == "postgres":
            from app.core.restore_engine.postgres_restore import PostgresRestore
            success = PostgresRestore().restore_database(config, temp_restored_file)
        elif request.target_type == "mongo":
            from app.core.restore_engine.mongo_restore import MongoRestore
            success = MongoRestore().restore_database(config, temp_restored_file)
        elif request.target_type == "file":
            # Just move the decrypted file to the target_path
            import shutil
            shutil.move(temp_restored_file, request.target_path)
            success = True
        else:
            return {"status": "error", "message": f"Unsupported target type {request.target_type}"}

        if success:
            return {
                "status": "success", 
                "message": f"Database {request.target_db} successfully restored.", 
                "restored_timestamp": result.get("restored_timestamp")
            }
        else:
            return {"status": "error", "message": "Database CLI command failed. Check logs."}
    finally:
        # Cleanup securely
        if request.target_type != "file" and os.path.exists(temp_restored_file):
            os.remove(temp_restored_file)
            logger.info("[RECOVERY SERVICE] De-provisioned temporary SQL block.")

def trigger_auto_heal(db: Session, file_path: str):
    """
    Scans internal cluster nodes and heals corrupted files.
    """
    from app.core.recovery.self_healing import heal_cluster
    try:
        heal_cluster(db, os.path.basename(file_path))
        return {"status": "success", "message": f"Auto-heal triggered for {file_path}"}
    except Exception as e:
        logger.exception(f"[RECOVERY SERVICE] Auto heal error: {e}")
        return {"status": "error", "message": str(e)}
