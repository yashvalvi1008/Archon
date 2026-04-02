from app.core.backup_engine.mysql_backup import run_mysql_backup
from app.core.verification.hash_generator import generate_hash
from app.db.repositories.backup_repo import save_backup_record
from app.db.repositories.chain_repo import append_to_chain
from app.core.storage.distributor import replicate_file
from app.db.session import SessionLocal
from datetime import datetime

def execute_backup(config: dict):
    """
    Orchestrates full backup flow and blockchain audit trail integration.
    """
    # 🔹 Step 1: Run backup
    filepath = run_mysql_backup(config)

    # 🔹 Step 2: Generate hash
    file_hash = generate_hash(filepath)

    # 🔹 Step 3: Save metadata and append to Hash Chain
    db = SessionLocal()
    try:
        # Save standard backup record
        backup = save_backup_record(
            db=db,
            file_path=filepath,
            hash_value=file_hash,
            backup_type="full",
            backup_path=filepath
        )

        # Seal it in the blockchain
        chain_record = append_to_chain(db=db, file_path=filepath, current_file_hash=file_hash)

        # Distribute / Replicate to storage nodes
        replicated_paths = replicate_file(db=db, source_file_path=filepath)

        record = {
            "backup_id": backup.id,
            "chain_block_id": chain_record.id,
            "original_file": filepath,
            "replicated_to": replicated_paths,
            "hash": file_hash,
            "chain_hash": chain_record.hash_value,
            "timestamp": datetime.now().isoformat(),
            "status": "SUCCESS"
        }
    finally:
        db.close()

    return record