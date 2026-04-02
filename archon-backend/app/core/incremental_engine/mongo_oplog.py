"""
MongoDB Incremental Backup — Oplog (Operations Log) based.

How it works:
  MongoDB's `local.oplog.rs` is a capped collection that records every insert,
  update, and delete with a BSON Timestamp. We save the timestamp of the last
  backup run, then query the oplog for operations that happened after it.

  mongodump --db=local --collection=oplog.rs
            --query='{"ts": {"$gt": {"$timestamp": {"t": <epoch>, "i": 0}}}}'
"""
import os
import json
import subprocess
from datetime import datetime
from app.utils.logger import log_info, log_error


def run_mongo_incremental(config: dict, last_epoch: int) -> str:
    """
    Dumps MongoDB oplog entries since the given Unix epoch timestamp.

    Args:
        config:      DB credentials dict.
        last_epoch:  Unix timestamp (int) of the last successful backup run.

    Returns:
        Path to the generated .gz oplog dump.
    """
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    db_name   = config.get("database", "db")
    out_dir   = os.path.join("backups", "incremental")
    os.makedirs(out_dir, exist_ok=True)
    out_path  = os.path.join(out_dir, f"{db_name}_oplog_{timestamp}.gz")

    # Build the oplog query — only entries newer than last_epoch
    oplog_query = json.dumps({
        "ts": {"$gt": {"$timestamp": {"t": last_epoch, "i": 0}}}
    })

    host = config.get("host", "localhost")
    port = str(config.get("port", 27017))
    user = config.get("user", "")
    pwd  = config.get("password", "")

    cmd = [
        "mongodump",
        "--host",        host,
        "--port",        port,
        "--db",          "local",
        "--collection",  "oplog.rs",
        "--query",       oplog_query,
        "--archive=" +   out_path,
        "--gzip",
    ]
    if user:
        cmd += ["--username", user, "--password", pwd,
                "--authenticationDatabase", "admin"]

    log_info(f"[OPLOG] Running MongoDB incremental since epoch={last_epoch}")
    try:
        result = subprocess.run(cmd, capture_output=True)
        if result.returncode != 0:
            err = result.stderr.decode(errors="ignore")
            log_error(f"[OPLOG] mongodump failed: {err}")
            raise Exception(f"mongodump oplog error: {err}")
        log_info(f"[OPLOG] Incremental dump written to: {out_path}")
        return out_path
    except FileNotFoundError:
        raise Exception("mongodump not found. Ensure MongoDB Database Tools are installed.")


def get_current_oplog_epoch() -> int:
    """Returns the current Unix timestamp to save after a successful run."""
    return int(datetime.now().timestamp())
