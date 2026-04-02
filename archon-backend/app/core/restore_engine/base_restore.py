"""
Abstract base class for all database restore engines.
"""
from abc import ABC, abstractmethod

class BaseRestoreEngine(ABC):
    @abstractmethod
    def restore_database(self, config: dict, file_path: str) -> bool:
        """
        Executes the database-specific native tool to load data from file_path into the live DB.
        
        Args:
            config: Database credentials dict (host, user, password, database, port).
            file_path: Absolute path to the unencrypted, uncompressed `.sql` or data file.
            
        Returns:
            bool: True if restore was successful, False otherwise.
        """
        pass
