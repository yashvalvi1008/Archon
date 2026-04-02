"""
JobRepository — manages BackupJob records in MySQL.
"""
from typing import List, Optional
from sqlalchemy.orm import Session
from app.db.models.job import BackupJob
from app.db.schemas.job_schema import BackupJobCreate, BackupJobUpdate

class BackupJobRepository:
    def __init__(self, db: Session | None = None):
        """
        Pass a Session explicitly (preferred).
        If omitted, opens its own session (legacy / standalone use).
        """
        if db is not None:
            self._db = db
            self._owns_session = False
        else:
            from app.db.session import SessionLocal
            self._db = SessionLocal()
            self._owns_session = True

    def get_job(self, job_id: int) -> Optional[BackupJob]:
        return self._db.query(BackupJob).filter(BackupJob.id == job_id).first()
        
    def get_job_by_name(self, name: str) -> Optional[BackupJob]:
        return self._db.query(BackupJob).filter(BackupJob.name == name).first()

    def get_all_jobs(self, skip: int = 0, limit: int = 100) -> List[BackupJob]:
        return self._db.query(BackupJob).offset(skip).limit(limit).all()

    def get_active_jobs(self) -> List[BackupJob]:
        return self._db.query(BackupJob).filter(BackupJob.is_active == True).all()

    def create_job(self, job_in: BackupJobCreate) -> BackupJob:
        db_job = BackupJob(**job_in.model_dump())
        self._db.add(db_job)
        self._db.commit()
        self._db.refresh(db_job)
        return db_job

    def update_job(self, job_id: int, job_in: BackupJobUpdate) -> Optional[BackupJob]:
        db_job = self.get_job(job_id)
        if not db_job:
            return None
        update_data = job_in.model_dump(exclude_unset=True)
        for field, value in update_data.items():
            setattr(db_job, field, value)
        self._db.commit()
        self._db.refresh(db_job)
        return db_job

    def delete_job(self, job_id: int) -> bool:
        db_job = self.get_job(job_id)
        if not db_job:
            return False
        self._db.delete(db_job)
        self._db.commit()
        return True

    def close(self):
        if self._owns_session:
            self._db.close()