import os
import hashlib
from sqlalchemy.orm import Session
from app.db.models.hash_chain import HashChain
from app.core.verification.hash_generator import generate_hash


def validate_chain(db: Session) -> dict:
    """
    Validates the entire blockchain of backups.
    Returns a dict with 'is_valid' (bool) and 'message' (str).
    """
    records = db.query(HashChain).order_by(HashChain.id.asc()).all()

    if not records:
        return {"is_valid": True, "message": "Chain is empty. No backups to validate."}

    previous_chain_hash = None

    for idx, record in enumerate(records):
        file_path = record.file_path

        # 1. Check if file even exists
        if not os.path.exists(file_path):
            return {
                "is_valid": False, 
                "message": f"CRITICAL: File missing at block #{record.id} ({file_path})"
            }

        # 2. Hash the current file
        current_file_hash = generate_hash(file_path)

        # 3. Calculate expected chain hash
        if idx == 0:
            # Genesis block
            expected_chain_hash = current_file_hash
        else:
            # Chained block
            combined = current_file_hash + previous_chain_hash
            expected_chain_hash = hashlib.sha256(combined.encode("utf-8")).hexdigest()

        # 4. Compare with the stored ledger
        if expected_chain_hash != record.hash_value:
            return {
                "is_valid": False,
                "message": f"CRITICAL: Chain broken at block #{record.id}! Tampering detected on {file_path}. Hash mismatch."
            }

        previous_chain_hash = record.hash_value

    return {"is_valid": True, "message": f"Blockchain is valid and secure. ({len(records)} blocks verified)"}
