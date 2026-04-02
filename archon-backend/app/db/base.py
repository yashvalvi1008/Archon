"""
Central model registry — import all ORM models here so that
Base.metadata.create_all(engine) sees every table.
"""
from app.db.session import Base  # noqa: F401
from app.db.models.backup import BackupRecord       # noqa: F401
from app.db.models.hash_chain import HashChain      # noqa: F401
from app.db.models.job import BackupJob               # noqa: F401
from app.db.models.user import User                 # noqa: F401
from app.db.models.log_record import LogRecord      # noqa: F401
