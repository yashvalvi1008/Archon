"""
Abstract base class for all backup engine implementations.
"""
from abc import ABC, abstractmethod


class BackupEngine(ABC):
    """
    Base interface every backup engine must implement.
    """

    @abstractmethod
    def perform_backup(self, file_path: str, backup_type: str, dest_dir: str) -> str:
        """
        Execute the backup operation.

        Parameters
        ----------
        file_path   : Absolute path to the source file.
        backup_type : "full" or "incremental".
        dest_dir    : Root backup destination directory.

        Returns
        -------
        str : Absolute path to the created backup file.
        """
