"""
PostgreSQL Restore Engine — executes `psql` securely.
"""
import os
import subprocess
from app.utils.logger import root_logger as logger
from app.core.restore_engine.base_restore import BaseRestoreEngine

class PostgresRestore(BaseRestoreEngine):
    def restore_database(self, config: dict, file_path: str) -> bool:
        logger.info(f"[RESTORE] Starting Postgres restore for target DB: {config.get('database')}")

        host = config.get("host", "localhost")
        port = str(config.get("port", 5432))
        user = config.get("user", "postgres")
        password = config.get("password", "")
        db_name = config.get("database", "")

        psql_path = config.get("psql_path", "psql")

        command = [
            psql_path,
            "-h", host,
            "-p", port,
            "-U", user,
            "-d", db_name,
            "-f", file_path,
            "-v", "ON_ERROR_STOP=1"
        ]

        env = os.environ.copy()
        if password:
            env["PGPASSWORD"] = password

        try:
            process = subprocess.run(
                command,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                env=env
            )

            if process.returncode != 0:
                error_msg = process.stderr.decode(errors="ignore")
                logger.error(f"[RESTORE] Postgres Restore Failed: {error_msg}")
                return False

            logger.info(f"[RESTORE] Postgres Restore completed successfully for {db_name}")
            return True

        except FileNotFoundError:
            logger.error(f"[RESTORE] Backup file or 'psql' binary not found.")
            return False
        except Exception as e:
            logger.exception(f"[RESTORE] Unhandled error during Postgres restore: {e}")
            return False
