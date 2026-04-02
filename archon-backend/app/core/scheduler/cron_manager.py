"""
Cron Manager — Orchestrates APScheduler runtime and BackupJobs.
"""
from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.cron import CronTrigger
from app.utils.logger import root_logger as logger

class ArchonCronManager:
    """Manages scheduled jobs dynamically with DB integration."""
    
    def __init__(self):
        self.scheduler = BackgroundScheduler()

    def start_scheduler(self):
        """Starts the background scheduler and loads all active DB jobs."""
        from app.db.session import SessionLocal, init_db
        init_db()
        
        with SessionLocal() as db:
            from app.db.repositories.job_repo import BackupJobRepository
            repo = BackupJobRepository(db)
            jobs = repo.get_active_jobs()
            
            for job in jobs:
                self._schedule_job(job)
                
        self.scheduler.start()
        logger.info("[CRON MANAGER] APScheduler started successfully and jobs loaded.")

    def _schedule_job(self, job):
        """Registers a specific BackupJob into APScheduler."""
        from app.core.scheduler.job_builder import build_backup_task
        task_func = build_backup_task(job.id)
        
        try:
            trigger = CronTrigger.from_crontab(job.cron_expression)
            # Use job.id string as the apscheduler job ID for easy modification later
            self.scheduler.add_job(
                task_func,
                trigger=trigger,
                id=str(job.id),
                replace_existing=True
            )
            logger.info(f"[CRON MANAGER] Successfully scheduled job: '{job.name}' with cron '{job.cron_expression}'")
        except Exception as e:
            logger.error(f"[CRON MANAGER] Failed to schedule job {job.name}: {e}")

    def add_or_update_job(self, job):
        """Called dynamically when a user adds/edits a job via API."""
        self._schedule_job(job)

    def remove_job(self, job_id: int):
        """Called when a user deletes/pauses a job via API."""
        str_id = str(job_id)
        if self.scheduler.get_job(str_id):
            self.scheduler.remove_job(str_id)
            logger.info(f"[CRON MANAGER] Removed job {job_id} from running schedule.")

    def shutdown(self):
        self.scheduler.shutdown()

# Singleton instance for the whole application
cron_manager = ArchonCronManager()
