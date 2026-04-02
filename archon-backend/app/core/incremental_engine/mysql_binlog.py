"""
MySQL Incremental Backup — Binary Log (binlog) based.

How it works:
  1. Get current binlog file + position via `SHOW MASTER STATUS`
  2. If a previous position exists, dump only events since that point
  3. Save new position after successful dump for the next incremental run
"""
import os
import subprocess
from datetime import datetime
from app.utils.logger import log_info, log_error


def get_current_binlog_position(config: dict) -> tuple[str, int]:
    """
    Queries MySQL to get the current binary log file and position.
    Returns (log_file, log_position).
    """
    mysql_path = config.get("mysql_path", "mysql")
    cmd = [
        mysql_path,
        f"-h{config.get('host', 'localhost')}",
        f"-P{config.get('port', 3306)}",
        f"-u{config.get('user', 'root')}",
        f"-p{config.get('password', '')}",
        "--execute=SHOW MASTER STATUS;",
        "--batch", "--skip-column-names"
    ]
    try:
        result = subprocess.run(cmd, capture_output=True, text=True)
        if result.returncode != 0:
            raise Exception(result.stderr)
        # Output: "mysql-bin.000001\t4096\t...\t..."
        parts = result.stdout.strip().split("\t")
        return parts[0], int(parts[1])
    except Exception as e:
        log_error(f"[BINLOG] Failed to get master status: {e}")
        raise


def run_mysql_incremental(config: dict, last_log_file: str, last_log_pos: int) -> str:
    """
    Dumps all MySQL binary log events since the last saved position.

    Args:
        config:       DB credentials dict
        last_log_file: Binlog filename from the previous run (e.g. 'mysql-bin.000001')
        last_log_pos:  Binlog position from the previous run (e.g. 4096)

    Returns:
        Path to the generated incremental .sql dump file.
    """
    timestamp   = datetime.now().strftime("%Y%m%d_%H%M%S")
    db_name     = config.get("database", "db")
    out_dir     = os.path.join("backups", "incremental")
    os.makedirs(out_dir, exist_ok=True)
    out_path    = os.path.join(out_dir, f"{db_name}_incr_{timestamp}.sql")

    # Resolve the physical path to the binlog file on the server
    binlog_dir  = config.get("binlog_dir", "/var/lib/mysql")
    binlog_path = os.path.join(binlog_dir, last_log_file)

    mysqlbinlog_path = config.get("mysqlbinlog_path",
        r"C:\Program Files\MySQL\MySQL Server 8.0\bin\mysqlbinlog.exe")

    cmd = [
        mysqlbinlog_path,
        f"--start-position={last_log_pos}",
        f"--database={db_name}",
        binlog_path,
        f"--result-file={out_path}",
    ]

    log_info(f"[BINLOG] Running incremental from pos={last_log_pos} on {last_log_file}")
    try:
        result = subprocess.run(cmd, capture_output=True)
        if result.returncode != 0:
            err = result.stderr.decode(errors="ignore")
            log_error(f"[BINLOG] mysqlbinlog failed: {err}")
            raise Exception(f"mysqlbinlog error: {err}")
        log_info(f"[BINLOG] Incremental dump written to: {out_path}")
        return out_path
    except FileNotFoundError:
        raise Exception("mysqlbinlog not found. Ensure MySQL is installed.")
