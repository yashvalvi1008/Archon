import os
import subprocess
from datetime import datetime
from app.utils.logger import log_info, log_error


def run_mongo_backup(config: dict) -> str:
    """
    Performs MongoDB backup using mongodump.
    Args:
        config (dict): DB credentials with keys: host, port, user, password, database
    Returns:
        str: path to the generated .gz archive
    """
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"{config['database']}_{timestamp}.gz"
    tmp_dir = os.path.join("backups", "tmp")
    os.makedirs(tmp_dir, exist_ok=True)
    filepath = os.path.join(tmp_dir, filename)

    host = config.get("host", "localhost")
    port = str(config.get("port", 27017))
    db   = config["database"]
    user = config.get("user", "")
    pwd  = config.get("password", "")

    command = [
        "mongodump",
        "--host", host,
        "--port", port,
        "--db", db,
        "--archive=" + filepath,
        "--gzip",
    ]
    if user:
        command += ["--username", user, "--password", pwd, "--authenticationDatabase", "admin"]

    log_info(f"Starting MongoDB backup: {filename}")
    try:
        result = subprocess.run(command, capture_output=True)
        if result.returncode != 0:
            err = result.stderr.decode(errors="ignore")
            log_error(f"MongoDB Backup Failed: {err}")
            raise Exception(f"mongodump error: {err}")
        log_info(f"MongoDB backup successful: {filepath}")
        return filepath
    except FileNotFoundError:
        raise Exception("mongodump not found. Ensure MongoDB Database Tools are installed.")
