"""
HashChain ORM model — immutable record of every file hash at backup time.
MySQL table: hash_chain
"""
from datetime import datetime
from sqlalchemy import Column, Integer, String, DateTime
from app.db.session import Base


class HashChain(Base):
    __tablename__ = "hash_chain"

    id         = Column(Integer, primary_key=True, autoincrement=True)
    file_path  = Column(String(500), nullable=False, index=True)
    hash_value = Column(String(64),  nullable=False)
    created_at = Column(DateTime,    default=datetime.now, nullable=False)

    def __repr__(self):
        return (
            f"<HashChain id={self.id} file={self.file_path} "
            f"hash={self.hash_value[:8]}... at={self.created_at}>"
        )
