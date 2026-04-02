"""
Active Heartbeat Monitor — Continuous Autonomous Disaster Recovery
"""
from sqlalchemy.orm import Session
from app.utils.logger import root_logger as logger
from app.db.models.job import BackupJob
import subprocess

def ping_database(job: BackupJob) -> bool:
    """Returns True if database is alive and accepting connections."""
    if job.target_type == "mysql":
        cmd = [
            "mysqladmin",
            f"-h{job.target_host}",
            f"-P{job.target_port}",
            f"-u{job.target_user}"
        ]
        if job.target_password:
            cmd.append(f"-p{job.target_password}")
        cmd.append("ping")
        
        try:
            res = subprocess.run(cmd, capture_output=True, timeout=10)
            target_out = res.stdout.decode().lower()
            return res.returncode == 0 and "mysqld is alive" in target_out
        except Exception:
            return False
            
    elif job.target_type == "postgres":
        import os
        env = os.environ.copy()
        if job.target_password:
            env["PGPASSWORD"] = job.target_password
        cmd = ["pg_isready", "-h", job.target_host, "-p", str(job.target_port), "-U", job.target_user]
        try:
            res = subprocess.run(cmd, env=env, capture_output=True, timeout=10)
            return res.returncode == 0
        except Exception:
            return False
            
    # For unsupported types (file, etc.), skip active pinging safely.
    return True

def run_health_checks(db: Session):
    """
    Sweeps active BackupJobs with auto-heal enabled.
    """
    jobs = db.query(BackupJob).filter(BackupJob.is_active == True, BackupJob.auto_heal_enabled == True).all()
    
    for job in jobs:
        is_alive = ping_database(job)
        if is_alive:
            if job.current_failures > 0:
                job.current_failures = 0
                db.commit()
                logger.info(f"[HEALTH-CHECK] Database {job.name} recovered organically and is healthy.")
        else:
            job.current_failures += 1
            logger.warning(f"[HEALTH-CHECK] WARNING: Database {job.name} failed ping! Consecutive failures: {job.current_failures}/{job.max_failures}")
            
            if job.current_failures >= job.max_failures:
                logger.error(f"[AUTO-DR] CATASTROPHIC FAILURE DETECTED on {job.name}. Triggering autonomous recovery...")
                
                # Reset counter to avoid infinite loops if the recovery fails
                job.current_failures = 0
                
                from app.db.models.backup import BackupRecord
                last_vault = db.query(BackupRecord).filter(
                    BackupRecord.file_path == job.name
                ).order_by(BackupRecord.created_at.desc()).first()
                
                if last_vault:
                    logger.info(f"[AUTO-DR] Pulling Vault Backup ID {last_vault.id} ...")
                    from app.db.schemas.restore_schema import RestoreJobRequest
                    request = RestoreJobRequest(
                        backup_id=last_vault.id,
                        target_type=job.target_type,
                        target_host=job.target_host,
                        target_port=job.target_port,
                        target_user=job.target_user,
                        target_password=job.target_password,
                        target_db=job.target_db,
                        target_path=job.target_path
                    )
                    from app.services.recovery_service import trigger_time_travel_restore
                    result = trigger_time_travel_restore(db, request)
                    
                    if result.get("status") == "success":
                        logger.info(f"[AUTO-DR] Target '{job.name}' recovered autonomously.")
                        # Send alert
                        try:
                            from app.utils.alerts import send_notification
                            send_notification(
                                title="Auto-DR Healed Database!",
                                message=f"Catastrophic downtime detected on '{job.name}'. Rapidly time-traveled to {last_vault.created_at}.",
                                is_error=False
                            )
                        except Exception:
                            pass
                    else:
                        logger.error(f"[AUTO-DR] Auto-recovery failed structurally: {result.get('message')}")
                else:
                    logger.error(f"[AUTO-DR] No vault backup found for {job.name} to heal from.")
            db.commit()
