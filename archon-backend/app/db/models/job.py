"""
Database model for defining scheduled Backup Jobs.
"""
from sqlalchemy import Column, Integer, String, Boolean, DateTime
from app.db.session import Base
from datetime import datetime

class BackupJob(Base):
    __tablename__ = "backup_jobs"

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(100), nullable=False, unique=True, index=True)
    
    # Target Configuration
    target_type = Column(String(50), nullable=False) # 'mysql', 'postgres', 'mongo', 'sqlite', 'file'
    target_host = Column(String(200), nullable=True)
    target_port = Column(Integer,      nullable=True)
    target_user = Column(String(100), nullable=True)
    target_password = Column(String(200), nullable=True)
    target_db   = Column(String(100), nullable=True)
    target_path = Column(String(500), nullable=True) # Used for file or sqlite backup
    
    # Scheduling & Status
    cron_expression = Column(String(50), nullable=False) # e.g. "0 2 * * *"
    is_active       = Column(Boolean, default=True)
    
    # Auto-DR Thresholds
    auto_heal_enabled = Column(Boolean, default=False)
    health_check_interval_seconds = Column(Integer, default=60)
    max_failures = Column(Integer, default=3)
    current_failures = Column(Integer, default=0)
    
    created_at      = Column(DateTime, default=datetime.now, nullable=False)

    def __repr__(self):
        return f"<BackupJob id={self.id} name={self.name} type={self.target_type} cron={self.cron_expression}>"
