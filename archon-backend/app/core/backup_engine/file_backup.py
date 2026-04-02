"""
FileBackupEngine — handles full and incremental file-system backups.

Full backup       → backups/full/<YYYYMMDD_HHMMSS>_<filename>
Incremental backup → backups/incremental/<YYYYMMDD_HHMMSS>_<filename>
"""
import os
import shutil
from datetime import datetime

from app.core.backup_engine.base_backup import BackupEngine


class FileBackupEngine(BackupEngine):

    def perform_backup(self, file_path: str, backup_type: str, dest_dir: str) -> str:
        """
        Copy the source file into the appropriate sub-folder under dest_dir.

        Returns the absolute path of the created backup copy.
        """
        if backup_type not in ("full", "incremental"):
            raise ValueError(f"Unknown backup_type: {backup_type!r}")

        import tempfile
        from app.core.security.compression import compress_file
        from app.core.security.encryption import encrypt_file

        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename  = os.path.basename(file_path)
        sub_dir   = os.path.join(dest_dir, backup_type)

        os.makedirs(sub_dir, exist_ok=True)
        final_dest = os.path.join(sub_dir, f"{timestamp}_{filename}.gz.enc")

        # Process pipeline in a temporary directory
        with tempfile.TemporaryDirectory() as tmpdir:
            temp_gz = os.path.join(tmpdir, f"temp.gz")
            temp_enc = os.path.join(tmpdir, f"temp.enc")
            
            # Step A: Compress
            compress_file(file_path, temp_gz)
            
            # Step B: Encrypt
            encrypt_file(temp_gz, temp_enc)
            
            # Step C: Move to final vault path
            shutil.copy2(temp_enc, final_dest)

        return final_dest
