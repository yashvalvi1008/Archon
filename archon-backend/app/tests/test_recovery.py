"""
Tests for the Recovery Engine and Self-Healing module.
"""
import os
import shutil
import tempfile
import unittest
from unittest.mock import MagicMock

# ── Minimal mock DB session ────────────────────────────────────────────────────
def _make_mock_db():
    return MagicMock()

def _write_file(path: str, content: str):
    with open(path, "w") as f:
        f.write(content)

class TestRecoveryAndHealing(unittest.TestCase):

    def setUp(self):
        # 1. Create a fake "vault" directory and a fake "source" directory
        self.tmp_vault = tempfile.mkdtemp()
        self.tmp_source = tempfile.mkdtemp()

        # 2. File paths
        self.source_file = os.path.join(self.tmp_source, "important.txt")
        self.vault_file = os.path.join(self.tmp_vault, "2026_full_important.txt")

        # 3. Create the "backup" file in the vault using the new Security pipeline
        with tempfile.NamedTemporaryFile(delete=False) as tmp:
            tmp.write(b"original secure data")
            tmp_plain = tmp.name
            
        from app.core.security.compression import compress_file
        from app.core.security.encryption import encrypt_file
        
        tmp_gz = compress_file(tmp_plain, tmp_plain + ".gz")
        self.vault_file = encrypt_file(tmp_gz, self.vault_file)

        # 4. Generate the valid vault hash
        from app.core.verification.hash_generator import generate_hash
        self.valid_vault_hash = generate_hash(self.vault_file)
        self.valid_text_hash = generate_hash(tmp_plain)

        # 5. Mock the DB record to return our fake vault file
        from datetime import datetime
        self.mock_record = MagicMock()
        self.mock_record.file_path = self.source_file
        self.mock_record.backup_path = self.vault_file
        self.mock_record.hash = self.valid_text_hash
        self.mock_record.vault_hash = self.valid_vault_hash
        self.mock_record.created_at = datetime.now()

        import app.core.recovery.recovery_manager as rm
        import app.core.recovery.self_healing as sh
        
        rm.get_last_backup = lambda db, path: self.mock_record
        sh.get_last_backup = lambda db, path: self.mock_record

    def tearDown(self):
        shutil.rmtree(self.tmp_vault, ignore_errors=True)
        shutil.rmtree(self.tmp_source, ignore_errors=True)

    def test_recovery_manager_restores_file(self):
        from app.core.recovery.recovery_manager import RecoveryManager
        
        # Source file is completely missing
        self.assertFalse(os.path.exists(self.source_file))

        db = _make_mock_db()
        success = RecoveryManager.restore_latest(self.source_file, db)
        
        self.assertTrue(success)
        self.assertTrue(os.path.exists(self.source_file))
        
        with open(self.source_file, "r") as f:
            self.assertEqual(f.read(), "original secure data")

    def test_auto_heal_missing_file(self):
        from app.core.recovery.self_healing import auto_heal
        
        # Source file is missing
        db = _make_mock_db()
        healed = auto_heal(self.source_file, db)
        
        self.assertTrue(healed)
        self.assertTrue(os.path.exists(self.source_file))

    def test_auto_heal_corrupted_file(self):
        from app.core.recovery.self_healing import auto_heal
        
        # Create a corrupted source file
        _write_file(self.source_file, "tampered hacker data")
        
        db = _make_mock_db()
        healed = auto_heal(self.source_file, db)
        
        self.assertTrue(healed)
        
        # Should be restored to original
        with open(self.source_file, "r") as f:
            self.assertEqual(f.read(), "original secure data")

if __name__ == "__main__":
    unittest.main()
