"""
NodeRepository — CRUD operations for StorageNode.
"""
from sqlalchemy.orm import Session
from app.db.models.storage_node import StorageNode

def get_all_nodes(db: Session) -> list[StorageNode]:
    """Retrieve all configured storage nodes."""
    return db.query(StorageNode).all()

def get_active_nodes(db: Session) -> list[StorageNode]:
    """Retrieve only the active nodes."""
    return db.query(StorageNode).filter(StorageNode.is_active == True).all()

def mark_node_offline(db: Session, node_id: int):
    """Flags a node as offline in the database."""
    node = db.query(StorageNode).filter(StorageNode.id == node_id).first()
    if node and node.is_active:
        node.is_active = False
        db.commit()

def mark_node_online(db: Session, node_id: int):
    """Flags a node as online in the database."""
    node = db.query(StorageNode).filter(StorageNode.id == node_id).first()
    if node and not node.is_active:
        node.is_active = True
        db.commit()

def setup_default_nodes(db: Session):
    """Idempotent initialization of the default 3 simulated nodes."""
    defaults = [
        {"name": "node1", "base_path": "storage/node1/"},
        {"name": "node2", "base_path": "storage/node2/"},
        {"name": "node3", "base_path": "storage/node3/"},
    ]

    for data in defaults:
        if not db.query(StorageNode).filter(StorageNode.name == data["name"]).first():
            db.add(StorageNode(**data))
    
    db.commit()
