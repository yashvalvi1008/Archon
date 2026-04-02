"""
Pydantic schemas for the Recovery and Restore APIs.
"""
from pydantic import BaseModel
from typing import Optional

class RestoreJobRequest(BaseModel):
    backup_id: int
    target_type: str # 'mysql', 'postgres', 'mongo', 'file'
    target_host: Optional[str] = "localhost"
    target_port: Optional[int] = None
    target_user: Optional[str] = None
    target_password: Optional[str] = None
    target_db: Optional[str] = None
    target_path: Optional[str] = None # Used if file

class RestoreJobResponse(BaseModel):
    status: str
    message: str
    restored_timestamp: Optional[str] = None

class AutoHealRequest(BaseModel):
    file_path: str
