"""
BackupRecord ORM model — tracks every backup operation.
MySQL table: backup_records
"""
from datetime import datetime
from sqlalchemy import Column, Integer, BigInteger, String, DateTime
from app.db.session import Base


class BackupRecord(Base):
    __tablename__ = "backup_records"

    id             = Column(Integer,    primary_key=True, autoincrement=True)
    file_path      = Column(String(500), nullable=False, index=True)
    backup_path    = Column(String(500), nullable=False)
    hash           = Column(String(64),  nullable=False)
    vault_hash     = Column(String(64),  nullable=True)
    backup_type    = Column(String(20),  nullable=False)   # "full" | "incremental"
    # Incremental cursor — MySQL binlog / MongoDB oplog epoch
    binlog_file    = Column(String(200), nullable=True)    # e.g. "mysql-bin.000001"
    binlog_position= Column(BigInteger,  nullable=True)    # binlog pos OR mongo epoch
    created_at     = Column(DateTime,   default=datetime.now, nullable=False)


    def __repr__(self):
        return (
            f"<BackupRecord id={self.id} type={self.backup_type} "
            f"file={self.file_path} vault={self.backup_path} at={self.created_at}>"
        )
