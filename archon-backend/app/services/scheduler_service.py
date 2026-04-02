"""
Scheduler Service — Orchestrates BackupJobs with Database and ArchonCronManager.
"""
from typing import List
from sqlalchemy.orm import Session
from app.utils.logger import root_logger as logger

from app.db.repositories.job_repo import BackupJobRepository
from app.db.schemas.job_schema import BackupJobCreate, BackupJobUpdate
from app.core.scheduler.cron_manager import cron_manager

class SchedulerService:
    def __init__(self, db: Session):
        self.db = db
        self.repo = BackupJobRepository(db)

    def start_engine(self):
        """Starts the APScheduler and loads jobs from the DB."""
        if not cron_manager.scheduler.running:
            cron_manager.start_scheduler()
            self._schedule_daily_report_if_needed()
            self._schedule_health_monitor_if_needed()
            return True
        return False

    def stop_engine(self):
        """Stops the APScheduler."""
        if cron_manager.scheduler.running:
            cron_manager.shutdown()
            return True
        return False

    def get_all_jobs(self):
        return self.repo.get_all_jobs()

    def create_job(self, job_in: BackupJobCreate):
        new_job = self.repo.create_job(job_in)
        if new_job.is_active and cron_manager.scheduler.running:
            cron_manager.add_or_update_job(new_job)
        return new_job

    def delete_job(self, job_id: int):
        success = self.repo.delete_job(job_id)
        if success and cron_manager.scheduler.running:
            cron_manager.remove_job(job_id)
        return success

    def _schedule_daily_report_if_needed(self):
        def daily_report_task():
            from app.db.session import SessionLocal, init_db
            init_db()
            with SessionLocal() as db_session:
                try:
                    from app.services.report_generator import generate_daily_report
                    generate_daily_report(db_session)
                except Exception as e:
                    logger.error(f"Daily report generation failed: {e}")
                
        if not cron_manager.scheduler.get_job('daily_report'):
            cron_manager.scheduler.add_job(
                daily_report_task, 
                "cron", 
                hour=23, 
                minute=59,
                id='daily_report'
            )
            logger.info("[SCHEDULED] Daily Report Job → runs at 23:59 daily")

    def _schedule_health_monitor_if_needed(self):
        def health_monitor_task():
            from app.db.session import SessionLocal, init_db
            init_db()
            with SessionLocal() as db_session:
                try:
                    from app.core.recovery.active_monitor import run_health_checks
                    run_health_checks(db_session)
                except Exception as e:
                    logger.error(f"Health monitor sweep failed: {e}")
                
        if not cron_manager.scheduler.get_job('health_monitor'):
            cron_manager.scheduler.add_job(
                health_monitor_task, 
                "interval", 
                seconds=60,
                id='health_monitor'
            )
            logger.info("[SCHEDULED] Auto-DR Health Monitor → runs every 60 seconds")