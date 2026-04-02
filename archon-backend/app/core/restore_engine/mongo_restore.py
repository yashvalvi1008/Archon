"""
MongoDB Restore Engine — executes `mongorestore` securely.
"""
import os
import subprocess
from app.utils.logger import root_logger as logger
from app.core.restore_engine.base_restore import BaseRestoreEngine

class MongoRestore(BaseRestoreEngine):
    def restore_database(self, config: dict, file_path: str) -> bool:
        logger.info(f"[RESTORE] Starting Mongo restore for target DB: {config.get('database')}")

        host = config.get("host", "localhost")
        port = str(config.get("port", 27017))
        user = config.get("user", "")
        password = config.get("password", "")
        db_name = config.get("database", "")

        mongo_path = config.get("mongorestore_path", "mongorestore")

        command = [
            mongo_path,
            "--host", f"{host}:{port}",
            "--db", db_name,
            "--archive=" + file_path,
            "--gzip"  # Assuming standard backups use gzip archiving mapping in mongorestore
        ]

        if user and password:
            command.extend(["--username", user, "--password", password])

        env = os.environ.copy()

        try:
            process = subprocess.run(
                command,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                env=env
            )

            if process.returncode != 0:
                error_msg = process.stderr.decode(errors="ignore")
                logger.error(f"[RESTORE] Mongo Restore Failed: {error_msg}")
                return False

            logger.info(f"[RESTORE] Mongo Restore completed successfully for {db_name}")
            return True

        except FileNotFoundError:
            logger.error(f"[RESTORE] Backup file or 'mongorestore' binary not found.")
            return False
        except Exception as e:
            logger.exception(f"[RESTORE] Unhandled error during Mongo restore: {e}")
            return False
