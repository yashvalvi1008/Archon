"""
StorageNode ORM model — tracks distributed backup nodes.
"""
from sqlalchemy import Column, Integer, String, Boolean
from app.db.session import Base


class StorageNode(Base):
    __tablename__ = "storage_nodes"

    id        = Column(Integer, primary_key=True, autoincrement=True)
    name      = Column(String(50), nullable=False, unique=True, index=True) # e.g., "node1"
    base_path = Column(String(500), nullable=False) # e.g., "storage/node1/"
    is_active = Column(Boolean, default=True, nullable=False)

    def __repr__(self):
        return f"<StorageNode id={self.id} name={self.name} active={self.is_active}>"
