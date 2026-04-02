"""
SSH Connector — Paramiko-based SSH/SFTP client.

Provides:
  SSHConnector.connect()        — open SSH session
  SSHConnector.execute(cmd)     — run a shell command on the remote host
  SSHConnector.pull_file()      — download a remote file via SFTP
  SSHConnector.push_file()      — upload a local file to remote via SFTP
  SSHConnector.close()          — close the connection
"""
import paramiko
import logging

logger = logging.getLogger(__name__)


class SSHConnector:
    """Lightweight wrapper around Paramiko SSH + SFTP."""

    def __init__(self):
        self._ssh  = paramiko.SSHClient()
        self._sftp = None
        self._ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())

    # ── Connection ─────────────────────────────────────────────────────────────
    def connect(
        self,
        host: str,
        port: int = 22,
        username: str = "root",
        password: str = None,
        key_path: str = None,
    ):
        """
        Open SSH connection.  Either password OR key_path must be provided.
        """
        try:
            if key_path:
                pkey = paramiko.RSAKey.from_private_key_file(key_path)
                self._ssh.connect(host, port=port, username=username, pkey=pkey)
            else:
                self._ssh.connect(host, port=port, username=username, password=password)

            self._sftp = self._ssh.open_sftp()
            logger.info(f"[SSH] Connected to {username}@{host}:{port}")
        except Exception as e:
            logger.error(f"[SSH] Connection failed to {host}: {e}")
            raise

    # ── Command execution ──────────────────────────────────────────────────────
    def execute(self, command: str) -> tuple[str, str]:
        """
        Run a shell command. Returns (stdout, stderr).
        Raises on non-zero exit code.
        """
        logger.info(f"[SSH] Executing: {command}")
        stdin, stdout, stderr = self._ssh.exec_command(command)
        exit_code = stdout.channel.recv_exit_status()
        out = stdout.read().decode(errors="ignore")
        err = stderr.read().decode(errors="ignore")
        if exit_code != 0:
            logger.error(f"[SSH] Command failed (exit={exit_code}): {err}")
            raise Exception(f"SSH command failed [{exit_code}]: {err}")
        return out, err

    # ── File transfers ─────────────────────────────────────────────────────────
    def pull_file(self, remote_path: str, local_path: str):
        """Download a file from remote to local via SFTP."""
        logger.info(f"[SFTP] Pulling {remote_path} → {local_path}")
        self._sftp.get(remote_path, local_path)

    def push_file(self, local_path: str, remote_path: str):
        """Upload a file from local to remote via SFTP."""
        logger.info(f"[SFTP] Pushing {local_path} → {remote_path}")
        self._sftp.put(local_path, remote_path)

    # ── Cleanup ────────────────────────────────────────────────────────────────
    def close(self):
        if self._sftp:
            self._sftp.close()
        self._ssh.close()
        logger.info("[SSH] Connection closed.")

    # ── Context manager support ────────────────────────────────────────────────
    def __enter__(self):
        return self

    def __exit__(self, *args):
        self.close()
