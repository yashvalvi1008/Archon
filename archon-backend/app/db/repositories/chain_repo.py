"""
ChainRepository — MySQL-backed CRUD for HashChain.
"""
from datetime import datetime
import hashlib
from sqlalchemy.orm import Session
from app.db.models.hash_chain import HashChain


def get_latest_chain_record(db: Session) -> HashChain | None:
    """Return the most recent HashChain record."""
    return (
        db.query(HashChain)
        .order_by(HashChain.id.desc())
        .first()
    )


def append_to_chain(db: Session, file_path: str, current_file_hash: str) -> HashChain:
    """
    Append a new backup to the blockchain.
    If a previous block exists, chains it: SHA256(current_file_hash + previous_chain_hash)
    """
    latest = get_latest_chain_record(db)
    
    if latest:
        # Chain the hashes together securely
        combined = current_file_hash + latest.hash_value
        new_chain_hash = hashlib.sha256(combined.encode("utf-8")).hexdigest()
    else:
        # Genesis block
        new_chain_hash = current_file_hash

    new_record = HashChain(
        file_path=file_path,
        hash_value=new_chain_hash,
        created_at=datetime.now()
    )
    
    db.add(new_record)
    db.commit()
    db.refresh(new_record)
    return new_record
