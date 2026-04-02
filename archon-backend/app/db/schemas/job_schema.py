"""
Pydantic schemas for the BackupJob model.
"""
from pydantic import BaseModel
from typing import Optional
from datetime import datetime

class BackupJobBase(BaseModel):
    name: str
    target_type: str
    target_host: Optional[str] = None
    target_port: Optional[int] = None
    target_user: Optional[str] = None
    target_password: Optional[str] = None
    target_db: Optional[str] = None
    target_path: Optional[str] = None
    cron_expression: str
    is_active: bool = True
    
    # Auto-DR
    auto_heal_enabled: bool = False
    health_check_interval_seconds: int = 60
    max_failures: int = 3
    current_failures: int = 0

class BackupJobCreate(BackupJobBase):
    pass

class BackupJobUpdate(BaseModel):
    name: Optional[str] = None
    target_type: Optional[str] = None
    target_host: Optional[str] = None
    target_port: Optional[int] = None
    target_user: Optional[str] = None
    target_password: Optional[str] = None
    target_db: Optional[str] = None
    target_path: Optional[str] = None
    cron_expression: Optional[str] = None
    is_active: Optional[bool] = None
    
    auto_heal_enabled: Optional[bool] = None
    health_check_interval_seconds: Optional[int] = None
    max_failures: Optional[int] = None

class BackupJobResponse(BackupJobBase):
    id: int
    created_at: datetime

    class Config:
        from_attributes = True  # Pydantic v2 equivalent of orm_mode=True
