"""
MySQL Restore Engine — executes `mysql` safely via subprocess.
"""
import os
import subprocess
from app.utils.logger import root_logger as logger
from app.core.restore_engine.base_restore import BaseRestoreEngine

class MySQLRestore(BaseRestoreEngine):
    def restore_database(self, config: dict, file_path: str) -> bool:
        logger.info(f"[RESTORE] Starting MySQL restore for target DB: {config.get('database')}")

        host = config.get("host", "localhost")
        port = str(config.get("port", 3306))
        user = config.get("user", "root")
        password = config.get("password", "")
        db_name = config.get("database", "")

        mysql_path = config.get("mysql_path", r"C:\Program Files\MySQL\MySQL Server 8.0\bin\mysql.exe")

        command = [
            mysql_path,
            f"-h{host}",
            f"-P{port}",
            f"-u{user}",
            db_name
        ]

        # Securely pass password via environment variable avoiding CLI injection
        env = os.environ.copy()
        if password:
            env["MYSQL_PWD"] = password

        try:
            with open(file_path, "rb") as sql_file:
                process = subprocess.run(
                    command,
                    stdin=sql_file,
                    stdout=subprocess.PIPE,
                    stderr=subprocess.PIPE,
                    env=env
                )

            if process.returncode != 0:
                error_msg = process.stderr.decode(errors="ignore")
                logger.error(f"[RESTORE] MySQL Restore Failed: {error_msg}")
                return False

            logger.info(f"[RESTORE] MySQL Restore completed successfully for {db_name}")
            return True

        except FileNotFoundError:
            logger.error(f"[RESTORE] Backup file or 'mysql' binary not found.")
            return False
        except Exception as e:
            logger.exception(f"[RESTORE] Unhandled error during MySQL restore: {e}")
            return False