"""
Job Builder Factory — builds the execution callable for a scheduled Backup Job.
"""
import os
from datetime import datetime
from app.utils.logger import root_logger as logger
from app.core.verification.hash_generator import generate_hash

def build_backup_task(job_id: int):
    """
    Returns an executable function for APScheduler.
    The function performs a Full or Incremental backup based on the day of the week,
    records the operation, and handles database interactions.
    """
    def task():
        # Open DB session specifically for this run
        from app.db.session import SessionLocal, init_db
        init_db()
        db = SessionLocal()
        
        try:
            from app.db.repositories.job_repo import BackupJobRepository
            repo = BackupJobRepository(db)
            job = repo.get_job(job_id)
            
            if not job or not job.is_active:
                logger.warning(f"[JOB BUILDER] Job {job_id} not found or inactive. Skipping run.")
                return

            logger.info(f"[JOB START] Executing scheduled backup for job: {job.name} ({job.target_type})")
            
            from app.core.scheduler.strategy import decide_db_backup_type
            backup_type = decide_db_backup_type(job.name, db)
            logger.info(f"[JOB STRATEGY] {job.name} evaluated to -> {backup_type.upper()}")

            config = {
                "host": job.target_host,
                "port": job.target_port,
                "user": job.target_user,
                "password": job.target_password,
                "database": job.target_db,
            }

            dest_path = None
            binlog_file = None
            binlog_pos = None

            if job.target_type == "mysql":
                if backup_type == "full":
                    from app.core.backup_engine.mysql_backup import run_mysql_backup
                    dest_path = run_mysql_backup(config)
                    try:
                        from app.core.incremental_engine.mysql_binlog import get_current_binlog_position
                        b_file, b_pos = get_current_binlog_position(config)
                        binlog_file = b_file
                        binlog_pos = b_pos
                    except Exception as e:
                        logger.warning(f"Could not fetch binlog position (incremental backups may fail later): {e}")

                elif backup_type == "incremental":
                    from app.db.models.backup import BackupRecord
                    last_record = db.query(BackupRecord).filter(
                        BackupRecord.file_path == job.name,
                        BackupRecord.binlog_file.isnot(None)
                    ).order_by(BackupRecord.created_at.desc()).first()

                    if last_record and last_record.binlog_file:
                        from app.core.incremental_engine.mysql_binlog import run_mysql_incremental, get_current_binlog_position
                        dest_path = run_mysql_incremental(config, last_record.binlog_file, last_record.binlog_position)
                        try:
                            b_file, b_pos = get_current_binlog_position(config)
                            binlog_file = b_file
                            binlog_pos = b_pos
                        except Exception:
                            pass
                    else:
                        logger.warning(f"[BINLOG] No previous binlog state for {job.name}. Forcing FULL backup.")
                        from app.core.backup_engine.mysql_backup import run_mysql_backup
                        backup_type = "full"
                        dest_path = run_mysql_backup(config)

            elif job.target_type == "postgres":
                logger.warning("Postgres backup engine placeholder reached.")
                dest_path = f"/tmp/{job.name}_pg.sql"
                with open(dest_path, "w") as f: f.write("PG DUMP PLACEHOLDER")

            elif job.target_type == "file":
                from app.core.backup_engine.file_backup import FileBackupEngine
                engine = FileBackupEngine()
                
                _BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
                dest_dir = os.path.join(_BASE_DIR, "backups")
                
                dest_path = engine.perform_backup(job.target_path, backup_type, dest_dir)

            else:
                logger.error(f"Unsupported target type: {job.target_type}")
                return

            # Save the backup record metadata
            if dest_path and os.path.exists(dest_path):
                vault_hash = generate_hash(dest_path)
                from app.db.models.backup import BackupRecord
                record = BackupRecord(
                    file_path=job.name,
                    backup_path=dest_path,
                    hash="DB_BACKUP_TARGET_HASH",  # DBs don't have static source file hashes
                    vault_hash=vault_hash,
                    backup_type=backup_type,
                    binlog_file=binlog_file,
                    binlog_position=binlog_pos,
                    created_at=datetime.now()
                )
                db.add(record)
                db.commit()
                logger.info(f"[JOB COMPLETE] Metadata saved for job {job.name}")

        except Exception as exc:
            logger.exception(f"[JOB ERROR] Scheduled task failed for job {job_id}: {exc}")
            from app.utils.alerts import send_notification
            send_notification(
                title=f"Backup Job {job_id} Failed!",
                message=f"Catastrophic failure processing scheduled job: {str(exc)}",
                is_error=True
            )
        finally:
            db.close()

    return task
