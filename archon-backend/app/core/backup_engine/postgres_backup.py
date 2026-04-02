import os
import subprocess
from datetime import datetime
from app.utils.logger import log_info, log_error


def run_postgres_backup(config: dict) -> str:
    """
    Performs PostgreSQL backup using pg_dump.
    Args:
        config (dict): DB credentials with keys: host, port, user, password, database
    Returns:
        str: path to the generated .sql dump file
    """
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"{config['database']}_{timestamp}.sql"
    tmp_dir = os.path.join("backups", "tmp")
    os.makedirs(tmp_dir, exist_ok=True)
    filepath = os.path.join(tmp_dir, filename)

    # pg_dump uses PGPASSWORD env var for password
    env = os.environ.copy()
    env["PGPASSWORD"] = config.get("password", "")

    command = [
        "pg_dump",
        "-h", config.get("host", "localhost"),
        "-p", str(config.get("port", 5432)),
        "-U", config.get("user", "postgres"),
        "-F", "p",           # plain SQL format
        "-f", filepath,
        config["database"]
    ]

    log_info(f"Starting PostgreSQL backup: {filename}")
    try:
        result = subprocess.run(command, env=env, capture_output=True)
        if result.returncode != 0:
            err = result.stderr.decode(errors="ignore")
            log_error(f"PostgreSQL Backup Failed: {err}")
            raise Exception(f"pg_dump error: {err}")
        log_info(f"PostgreSQL backup successful: {filepath}")
        return filepath
    except FileNotFoundError:
        raise Exception("pg_dump not found. Ensure PostgreSQL client tools are installed.")
