"""
Remote DB Connector — backs up a database on a remote host via SSH.

Pipeline:
  1. SSH into remote server
  2. Run the correct dump command (mysqldump, pg_dump, mongodump) there
  3. Pull the dump file back locally via SFTP
  4. Hash, seal in blockchain, replicate to nodes
"""
import os
from datetime import datetime
from sqlalchemy.orm import Session

from app.core.connectors.ssh_connector import SSHConnector
from app.core.verification.hash_generator import generate_hash
from app.db.repositories.backup_repo import save_backup_record
from app.db.repositories.chain_repo import append_to_chain
from app.core.storage.distributor import replicate_file
from app.utils.logger import log_info, log_error


def _build_remote_dump_command(db_config: dict, remote_out_path: str) -> str:
    """Returns the CLI dump command to run on the remote server."""
    db_type  = db_config.get("db_type", "mysql").lower()
    db_name  = db_config["database"]
    user     = db_config.get("user", "root")
    password = db_config.get("password", "")
    host     = db_config.get("db_host", "127.0.0.1")  # DB host as seen from remote server
    port     = db_config.get("port", None)

    if db_type == "mysql":
        port = port or 3306
        return (
            f"mysqldump -h{host} -P{port} -u{user} -p{password} "
            f"{db_name} > {remote_out_path}"
        )
    elif db_type == "postgres":
        port = port or 5432
        return (
            f"PGPASSWORD={password} pg_dump -h {host} -p {port} "
            f"-U {user} -F p -f {remote_out_path} {db_name}"
        )
    elif db_type == "mongo":
        port = port or 27017
        auth = f"--username {user} --password {password} --authenticationDatabase admin" if user else ""
        return (
            f"mongodump --host {host} --port {port} --db {db_name} "
            f"{auth} --archive={remote_out_path} --gzip"
        )
    else:
        raise ValueError(f"Unsupported db_type for remote backup: {db_type}")


def run_remote_backup(ssh_config: dict, db_config: dict, db: Session) -> dict:
    """
    Backs up a database from a remote host via SSH + SFTP.

    Args:
        ssh_config: dict with keys: host, port, username, password, key_path (optional)
        db_config:  dict with keys: db_type, database, user, password, db_host, port
        db:         SQLAlchemy session for metadata persistence

    Returns:
        Result dict with local dump path, hash, chain block, and node replicas.
    """
    timestamp      = datetime.now().strftime("%Y%m%d_%H%M%S")
    db_name        = db_config.get("database", "db")
    db_type        = db_config.get("db_type", "mysql")
    ext            = ".gz" if db_type == "mongo" else ".sql"
    remote_tmp     = f"/tmp/{db_name}_{timestamp}{ext}"
    local_out_dir  = os.path.join("backups", "remote")
    os.makedirs(local_out_dir, exist_ok=True)
    local_out_path = os.path.join(local_out_dir, f"{db_name}_{timestamp}{ext}")

    dump_cmd = _build_remote_dump_command(db_config, remote_tmp)

    with SSHConnector() as ssh:
        ssh.connect(
            host     = ssh_config["host"],
            port     = ssh_config.get("port", 22),
            username = ssh_config.get("username", "root"),
            password = ssh_config.get("password"),
            key_path = ssh_config.get("key_path"),
        )

        log_info(f"[REMOTE] Running dump on {ssh_config['host']}...")
        ssh.execute(dump_cmd)

        log_info(f"[REMOTE] Pulling {remote_tmp} → {local_out_path}")
        ssh.pull_file(remote_tmp, local_out_path)

        # Clean up remote temp file
        try:
            ssh.execute(f"rm -f {remote_tmp}")
        except Exception:
            pass

    # ── Hash + Chain + Replicate ──────────────────────────────────────────────
    file_hash     = generate_hash(local_out_path)
    backup_record = save_backup_record(db, db_name, file_hash, f"remote_{db_type}", local_out_path)
    chain_record  = append_to_chain(db, local_out_path, file_hash)
    replicated    = replicate_file(db, local_out_path)

    log_info(f"[REMOTE] Backup complete. Stored at {local_out_path}")
    return {
        "status":        "success",
        "source_host":   ssh_config["host"],
        "db_name":       db_name,
        "db_type":       db_type,
        "local_path":    local_out_path,
        "hash":          file_hash,
        "chain_block":   chain_record.id,
        "replicated_to": replicated,
    }
