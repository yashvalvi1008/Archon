"""
MultiDB Backup Service — Orchestrates backups for any mix of databases.

Pipeline:
  1. Dispatch each DB config to its engine (MySQL/Postgres/Mongo/SQLite)
  2. Hash every dump file
  3. Save hash metadata to the DB
  4. Generate manifest.json
  5. Bundle all dumps + manifest into a timestamped ZIP
  6. Replicate the ZIP to all distributed storage nodes
"""
import os
import json
import zipfile
import shutil
from datetime import datetime
from sqlalchemy.orm import Session

from app.core.verification.hash_generator import generate_hash
from app.db.repositories.backup_repo import save_backup_record
from app.db.repositories.chain_repo import append_to_chain
from app.core.storage.distributor import replicate_file


# ── Engine dispatcher ─────────────────────────────────────────────────────────
def _run_engine(config: dict) -> str:
    """Route a single DB config to the correct backup engine."""
    db_type = config.get("db_type", "").lower()

    if db_type == "mysql":
        from app.core.backup_engine.mysql_backup import run_mysql_backup
        return run_mysql_backup(config)
    elif db_type == "postgres":
        from app.core.backup_engine.postgres_backup import run_postgres_backup
        return run_postgres_backup(config)
    elif db_type == "mongo":
        from app.core.backup_engine.mongo_backup import run_mongo_backup
        return run_mongo_backup(config)
    elif db_type == "sqlite":
        from app.core.backup_engine.sqlite_backup import run_sqlite_backup
        return run_sqlite_backup(config)
    else:
        raise ValueError(f"Unsupported db_type: '{db_type}'. Use mysql, postgres, mongo, or sqlite.")


# ── Main orchestrator ─────────────────────────────────────────────────────────
def run_multi_db_backup(db_configs: list[dict], db: Session) -> dict:
    """
    Args:
        db_configs: List of DB config dicts, each with at least 'db_type' and 'database'.
        db: SQLAlchemy session for metadata persistence.
    Returns:
        A result dict with zip_path, manifest, and replication info.
    """
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    tmp_dir   = os.path.join("backups", "tmp")
    zip_name  = f"multi_db_backup_{timestamp}.zip"
    zip_path  = os.path.join("backups", zip_name)
    os.makedirs(tmp_dir, exist_ok=True)
    os.makedirs("backups", exist_ok=True)

    manifest = {
        "timestamp": datetime.now().isoformat(),
        "databases": []
    }

    dump_files = []

    # 1. Dump each database and hash the result
    for config in db_configs:
        db_name   = config.get("database", "unknown")
        db_type   = config.get("db_type", "unknown")
        dump_path = _run_engine(config)
        file_hash = generate_hash(dump_path)

        # Save to blockchain + backup records
        save_backup_record(db, dump_path, file_hash, f"full_{db_type}", dump_path)
        append_to_chain(db, dump_path, file_hash)

        dump_files.append(dump_path)
        manifest["databases"].append({
            "db_name":   db_name,
            "db_type":   db_type,
            "dump_file": os.path.basename(dump_path),
            "sha256":    file_hash,
        })

    # 2. Write manifest.json into tmp dir
    manifest_path = os.path.join(tmp_dir, "manifest.json")
    with open(manifest_path, "w", encoding="utf-8") as f:
        json.dump(manifest, f, indent=2)

    # 3. Bundle dumps + manifest into ZIP
    with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as zf:
        for dump in dump_files:
            zf.write(dump, arcname=os.path.basename(dump))
        zf.write(manifest_path, arcname="manifest.json")

    # 4. Replicate the ZIP across distributed storage nodes
    replicated_paths = replicate_file(db, zip_path)

    # 5. Cleanup tmp directory
    shutil.rmtree(tmp_dir, ignore_errors=True)

    return {
        "status":           "success",
        "zip_path":         zip_path,
        "replicated_to":    replicated_paths,
        "manifest":         manifest,
    }
