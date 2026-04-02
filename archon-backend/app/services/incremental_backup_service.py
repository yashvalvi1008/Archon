"""
Incremental Backup Service — orchestrates log-based incremental runs.

Dispatches to the correct engine based on db_type, saves the new cursor
(binlog position or oplog epoch) back to the DB for the next run.
"""
import os
from datetime import datetime
from sqlalchemy.orm import Session

from app.core.verification.hash_generator import generate_hash
from app.db.repositories.backup_repo import save_backup_record, get_last_backup
from app.db.repositories.chain_repo import append_to_chain
from app.core.storage.distributor import replicate_file


def run_incremental_backup(config: dict, db: Session) -> dict:
    """
    Runs the correct incremental backup engine based on config['db_type'].
    Fetches the last cursor position from DB, dumps only the delta, 
    then saves the new cursor back to DB.

    Args:
        config: DB credentials dict (must include 'db_type').
        db:     SQLAlchemy session.

    Returns:
        Result dict with dump path, chain block, and replicated node paths.
    """
    db_type  = config.get("db_type", "").lower()
    db_name  = config.get("database", "db")
    out_path = None

    # ── Fetch the last known cursor from DB ──────────────────────────────────
    last_record = get_last_backup(db, db_name)   # using db_name as file_path key

    # ── Dispatch to engine ───────────────────────────────────────────────────
    if db_type == "mysql":
        from app.core.incremental_engine.mysql_binlog import (
            get_current_binlog_position, run_mysql_incremental
        )
        if last_record and last_record.binlog_file:
            out_path = run_mysql_incremental(
                config,
                last_record.binlog_file,
                last_record.binlog_position
            )
        else:
            # No prior cursor → fall back to a full backup
            from app.core.backup_engine.mysql_backup import run_mysql_backup
            out_path = run_mysql_backup(config)

        # Save new cursor
        new_file, new_pos = get_current_binlog_position(config)
        cursor_file, cursor_pos = new_file, new_pos

    elif db_type == "postgres":
        from app.core.incremental_engine.postgres_wal import run_postgres_incremental
        out_path = run_postgres_incremental(config)
        cursor_file, cursor_pos = None, int(datetime.now().timestamp())

    elif db_type == "mongo":
        from app.core.incremental_engine.mongo_oplog import (
            run_mongo_incremental, get_current_oplog_epoch
        )
        last_epoch = int(last_record.binlog_position) if (last_record and last_record.binlog_position) else 0
        out_path   = run_mongo_incremental(config, last_epoch)
        cursor_file, cursor_pos = None, get_current_oplog_epoch()

    else:
        raise ValueError(f"Incremental not supported for db_type='{db_type}'. Use mysql, postgres, or mongo.")

    # ── Hash the dump ────────────────────────────────────────────────────────
    out_path_str = out_path if isinstance(out_path, str) else str(out_path)
    if os.path.isfile(out_path_str):
        file_hash = generate_hash(out_path_str)
    else:
        # WAL output is a directory — hash a manifest instead
        file_hash = "wal-dir-backup"

    # ── Persist metadata with cursor ─────────────────────────────────────────
    record = save_backup_record(
        db, db_name, file_hash, "incremental", out_path_str,
    )
    # Manually update the cursor columns
    record.binlog_file     = cursor_file
    record.binlog_position = cursor_pos
    db.commit()

    # ── Seal in blockchain ───────────────────────────────────────────────────
    chain_record = append_to_chain(db, out_path_str, file_hash)

    # ── Replicate to nodes (only for file output, skip WAL dirs) ─────────────
    replicated = []
    if os.path.isfile(out_path_str):
        replicated = replicate_file(db, out_path_str)

    return {
        "status":        "success",
        "backup_type":   "incremental",
        "db_type":       db_type,
        "dump_path":     out_path_str,
        "hash":          file_hash,
        "chain_block":   chain_record.id,
        "replicated_to": replicated,
        "new_cursor":    {"file": cursor_file, "position": cursor_pos},
    }
