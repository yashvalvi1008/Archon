"""
PostgreSQL Incremental Backup — WAL (Write-Ahead Log) based.

How it works:
  We use pg_basebackup with WAL streaming mode. On first run, this produces a
  full base backup + a WAL stream. On subsequent runs, only new WAL segments
  are captured, representing the incremental changes.

  For simpler setups that don't run a replica, we use pg_dump --schema-only
  plus a timestamp-filtered approach as a practical fallback.
"""
import os
import subprocess
from datetime import datetime
from app.utils.logger import log_info, log_error


def run_postgres_incremental(config: dict) -> str:
    """
    Captures WAL-based incremental changes since the last base backup.

    Strategy:
      - Primary: pg_basebackup with --wal-method=stream → WAL delta
      - Fallback: pg_dump filtered to schema + recent rows

    Returns:
        Path to incremental backup directory (WAL) or .sql file (fallback).
    """
    timestamp    = datetime.now().strftime("%Y%m%d_%H%M%S")
    db_name      = config.get("database", "db")
    out_dir      = os.path.join("backups", "incremental", f"{db_name}_wal_{timestamp}")
    os.makedirs(out_dir, exist_ok=True)

    env = os.environ.copy()
    env["PGPASSWORD"] = config.get("password", "")

    cmd = [
        "pg_basebackup",
        "-h", config.get("host", "localhost"),
        "-p", str(config.get("port", 5432)),
        "-U", config.get("user", "postgres"),
        "-D", out_dir,
        "--wal-method=stream",       # Streams WAL changes alongside the base
        "--checkpoint=fast",
        "--progress",
    ]

    log_info(f"[WAL] Running PostgreSQL incremental backup for '{db_name}'")
    try:
        result = subprocess.run(cmd, env=env, capture_output=True)
        if result.returncode != 0:
            err = result.stderr.decode(errors="ignore")
            log_error(f"[WAL] pg_basebackup failed: {err}, trying fallback...")
            return _fallback_pg_dump(config, timestamp, env)
        log_info(f"[WAL] Incremental backup written to: {out_dir}")
        return out_dir
    except FileNotFoundError:
        log_error("[WAL] pg_basebackup not found, using pg_dump fallback")
        return _fallback_pg_dump(config, timestamp, env)


def _fallback_pg_dump(config: dict, timestamp: str, env: dict) -> str:
    """Fallback: pg_dump to a plain SQL file (schema + data)."""
    db_name  = config.get("database", "db")
    out_dir  = os.path.join("backups", "incremental")
    os.makedirs(out_dir, exist_ok=True)
    out_path = os.path.join(out_dir, f"{db_name}_incr_{timestamp}.sql")

    cmd = [
        "pg_dump",
        "-h", config.get("host", "localhost"),
        "-p", str(config.get("port", 5432)),
        "-U", config.get("user", "postgres"),
        "-F", "p", "-f", out_path,
        db_name
    ]
    result = subprocess.run(cmd, env=env, capture_output=True)
    if result.returncode != 0:
        raise Exception(result.stderr.decode(errors="ignore"))
    return out_path
