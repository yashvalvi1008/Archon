from fastapi import APIRouter, HTTPException, Depends
from typing import List
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.db.schemas.job_schema import BackupJobCreate, BackupJobResponse
from app.services.scheduler_service import SchedulerService
from app.core.security.auth import require_admin
from app.db.repositories.log_repo import add_log

router = APIRouter()

@router.post("/start", summary="Start Background Scheduler Engine")
def start_scheduler(db: Session = Depends(get_db), admin=Depends(require_admin)):
    """
    Starts the full APScheduler engine, loading all active DB jobs.
    """
    service = SchedulerService(db)
    if service.start_engine():
        add_log(db, level="info", context="scheduler", message="Scheduler started", actor_email=admin.email)
        return {"status": "started", "message": "Background APScheduler engine booted successfully."}
    return {"status": "running", "message": "Scheduler is already running."}

@router.post("/stop", summary="Stop Background Scheduler Engine")
def stop_scheduler(db: Session = Depends(get_db), admin=Depends(require_admin)):
    """
    Gracefully shuts down running jobs.
    """
    service = SchedulerService(db)
    if service.stop_engine():
        add_log(db, level="warn", context="scheduler", message="Scheduler stopped", actor_email=admin.email)
        return {"status": "stopped", "message": "Background APScheduler gracefully shut down."}
    return {"status": "stopped", "message": "Scheduler was not running."}

@router.post("/jobs", response_model=BackupJobResponse, summary="Create a new Scheduled Backup Job")
def create_backup_job(job_in: BackupJobCreate, db: Session = Depends(get_db), admin=Depends(require_admin)):
    """
    Registers a new BackupJob in the Metadata DB and schedules it.
    """
    service = SchedulerService(db)
    add_log(db, level="info", context="scheduler", message=f"Job created: {job_in.name}", actor_email=admin.email)
    return service.create_job(job_in)

@router.get("/jobs", response_model=List[BackupJobResponse], summary="List all Scheduled Backup Jobs")
def list_backup_jobs(db: Session = Depends(get_db), _admin=Depends(require_admin)):
    """
    Retrieves all configured backup jobs from the Metadata database.
    """
    service = SchedulerService(db)
    return service.get_all_jobs()

@router.delete("/jobs/{job_id}", summary="Delete a Scheduled Backup Job")
def delete_backup_job(job_id: int, db: Session = Depends(get_db), admin=Depends(require_admin)):
    """
    Removes a backup job from the DB and stops its cron schedule.
    """
    service = SchedulerService(db)
    if service.delete_job(job_id):
        add_log(db, level="warn", context="scheduler", message=f"Job deleted: {job_id}", actor_email=admin.email)
        return {"status": "deleted", "message": f"Job {job_id} deleted successfully."}
    raise HTTPException(status_code=404, detail="Job not found.")
