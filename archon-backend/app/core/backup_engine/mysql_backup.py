import os
import subprocess
from datetime import datetime
from app.config.settings import BACKUP_DIR
from app.utils.logger import log_info, log_error


def run_mysql_backup(config: dict):
    """
    Performs MySQL backup using mysqldump.

    Args:
        config (dict): DB credentials

    Returns:
        str: backup file path
    """

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"{config['database']}_{timestamp}.sql"
    filepath = os.path.join(BACKUP_DIR, filename)

    # ✅ IMPORTANT: Use full path for Windows
    mysqldump_path = r"C:\Program Files\MySQL\MySQL Server 8.0\bin\mysqldump.exe"

    command = [
        mysqldump_path,
        f"-h{config['host']}",
        f"-P{config['port']}",
        f"-u{config['user']}",
        f"-p{config['password']}",
        config["database"]
    ]

    log_info(f"Starting MySQL backup: {filename}")

    try:
        # Run mysqldump and capture output
        process = subprocess.Popen(
            command,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE
        )

        stdout, stderr = process.communicate()

        # ❌ If error occurs
        if process.returncode != 0:
            error_msg = stderr.decode(errors="ignore")
            log_error(f"MySQL Backup Failed: {error_msg}")
            raise Exception(f"MySQL Error: {error_msg}")

        # ✅ Write backup file
        with open(filepath, "wb") as f:
            f.write(stdout)

        log_info(f"Backup successful: {filepath}")
        return filepath

    except FileNotFoundError:
        raise Exception(
            "mysqldump not found. Check MySQL installation path."
        )

    except Exception as e:
        log_error(str(e))
        raise