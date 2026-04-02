"""
User ORM model — used for auth + user management.
MySQL table: users
"""
from datetime import datetime

from sqlalchemy import Boolean, Column, DateTime, Integer, String

from app.db.session import Base


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(120), nullable=False)
    username = Column(String(120), nullable=False, unique=True, index=True)
    email = Column(String(255), nullable=False, unique=True, index=True)
    password_hash = Column(String(255), nullable=False)
    role = Column(String(20), nullable=False, default="user")  # "admin" | "user"

    disabled = Column(Boolean, nullable=False, default=False)
    database_name = Column(String(255), nullable=True)
    connected = Column(Boolean, nullable=False, default=False)
    db_host = Column(String(255), nullable=True)
    db_port = Column(Integer, nullable=True)
    db_user = Column(String(255), nullable=True)
    db_password = Column(String(255), nullable=True)

    last_backup_at = Column(DateTime, nullable=True)
    created_at = Column(DateTime, default=datetime.now, nullable=False)

