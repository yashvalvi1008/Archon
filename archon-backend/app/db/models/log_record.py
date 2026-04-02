"""
LogRecord ORM model — audit / system logs used by admin dashboard.
MySQL table: log_records
"""
from datetime import datetime

from sqlalchemy import Column, DateTime, Integer, String

from app.db.session import Base


class LogRecord(Base):
    __tablename__ = "log_records"

    id = Column(Integer, primary_key=True, autoincrement=True)
    level = Column(String(16), nullable=False, index=True)  # info|warn|error
    context = Column(String(80), nullable=False, index=True)  # auth|backup|restore|system|scheduler|verify
    message = Column(String(2000), nullable=False)
    actor_email = Column(String(255), nullable=True, index=True)

    created_at = Column(DateTime, default=datetime.now, nullable=False, index=True)

