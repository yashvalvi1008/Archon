"""
Database session — Uses SQLite by default (zero-setup dev mode).
Set DB_URL in .env to override with any SQLAlchemy connection string,
e.g. mysql+pymysql://root:password@localhost/archon_backup
"""
import os
from dotenv import load_dotenv
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

# Load .env from the project root (two levels up from this file)
_ENV_PATH = os.path.join(
    os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))),
    ".env"
)
load_dotenv(_ENV_PATH)

# Default: local SQLite file so the server starts with no external DB needed.
_DEFAULT_SQLITE = "sqlite:///./archon_backup.db"
DATABASE_URL = os.getenv("DB_URL", _DEFAULT_SQLITE)

_connect_args = {}
if DATABASE_URL.startswith("sqlite"):
    _connect_args = {"check_same_thread": False}

engine = create_engine(
    DATABASE_URL,
    pool_pre_ping=True,
    pool_recycle=3600,
    echo=False,
    connect_args=_connect_args,
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()


def get_db():
    """Context manager / dependency injector for a DB session."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def init_db():
    """Create all tables that are registered against Base."""
    from app.db.base import Base as _Base  # noqa: F401
    _Base.metadata.create_all(bind=engine)
