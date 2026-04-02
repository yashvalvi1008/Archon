"""
Automated tests for the Full & Incremental Backup pipeline.
Uses temp directories and an in-memory mock repo — no live MySQL required.
"""
import os
import shutil
import tempfile
import unittest
from unittest.mock import MagicMock


# ── Minimal mock DB session ────────────────────────────────────────────────────
def _make_mock_db(last_backup=None):
    db = MagicMock()
    return db


# ── Helpers ────────────────────────────────────────────────────────────────────
def _write_file(path: str, content: str):
    with open(path, "w") as f:
        f.write(content)


class TestBackupStrategy(unittest.TestCase):
    """Unit tests for strategy.decide_backup_type — no real DB required."""

    def setUp(self):
        from app.core.verification.hash_generator import generate_hash
        self.generate_hash = generate_hash

        from app.core.scheduler.strategy import decide_backup_type
        self.decide = decide_backup_type

        self.tmp = tempfile.mkdtemp()
        self.file_path = os.path.join(self.tmp, "sample.txt")
        _write_file(self.file_path, "hello world")

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def test_full_backup_when_no_prior_record(self):
        """No prior backup → strategy must return 'full'."""
        db = _make_mock_db()

        # Patch get_last_backup to return None
        import app.core.scheduler.strategy as strat
        strat.get_last_backup = lambda db, path: None

        current_hash = self.generate_hash(self.file_path)
        result = self.decide(self.file_path, current_hash, db)
        self.assertEqual(result, "full")

    def test_incremental_when_hash_changed(self):
        """Prior backup exists & hash changed → 'incremental'."""
        from datetime import datetime, timedelta

        db = _make_mock_db()
        old_record = MagicMock()
        old_record.hash = "oldhashvalue"
        old_record.created_at = datetime.now() - timedelta(hours=1)

        import app.core.scheduler.strategy as strat
        strat.get_last_backup = lambda db, path: old_record

        current_hash = self.generate_hash(self.file_path)   # new hash != old
        result = self.decide(self.file_path, current_hash, db)
        self.assertEqual(result, "incremental")

    def test_skip_when_hash_unchanged(self):
        """Same hash, recent backup → 'skip'."""
        from datetime import datetime, timedelta

        current_hash = self.generate_hash(self.file_path)

        db = _make_mock_db()
        old_record = MagicMock()
        old_record.hash = current_hash           # same hash

        old_record.created_at = datetime.now() - timedelta(hours=1)

        import app.core.scheduler.strategy as strat
        strat.get_last_backup = lambda db, path: old_record

        result = self.decide(self.file_path, current_hash, db)
        self.assertEqual(result, "skip")

    def test_full_backup_when_old_backup(self):
        """Last backup > 24 h ago → 'full' regardless of hash."""
        from datetime import datetime, timedelta

        current_hash = self.generate_hash(self.file_path)

        db = _make_mock_db()
        old_record = MagicMock()
        old_record.hash = current_hash           # same hash, but old

        old_record.created_at = datetime.now() - timedelta(hours=25)

        import app.core.scheduler.strategy as strat
        strat.get_last_backup = lambda db, path: old_record

        result = self.decide(self.file_path, current_hash, db)
        self.assertEqual(result, "full")


class TestFileBackupEngine(unittest.TestCase):
    """Unit tests for FileBackupEngine.perform_backup."""

    def setUp(self):
        self.src_dir  = tempfile.mkdtemp()
        self.dest_dir = tempfile.mkdtemp()
        self.file_path = os.path.join(self.src_dir, "data.txt")
        _write_file(self.file_path, "backup content")

    def tearDown(self):
        shutil.rmtree(self.src_dir, ignore_errors=True)
        shutil.rmtree(self.dest_dir, ignore_errors=True)

    def test_full_backup_creates_file_in_full_subfolder(self):
        from app.core.backup_engine.file_backup import FileBackupEngine
        engine = FileBackupEngine()
        dest = engine.perform_backup(self.file_path, "full", self.dest_dir)
        self.assertTrue(os.path.isfile(dest))
        self.assertIn("full", dest)
        self.assertIn("data.txt", dest)

    def test_incremental_backup_creates_file_in_incremental_subfolder(self):
        from app.core.backup_engine.file_backup import FileBackupEngine
        engine = FileBackupEngine()
        dest = engine.perform_backup(self.file_path, "incremental", self.dest_dir)
        self.assertTrue(os.path.isfile(dest))
        self.assertIn("incremental", dest)

    def test_invalid_backup_type_raises(self):
        from app.core.backup_engine.file_backup import FileBackupEngine
        engine = FileBackupEngine()
        with self.assertRaises(ValueError):
            engine.perform_backup(self.file_path, "unknown", self.dest_dir)


if __name__ == "__main__":
    unittest.main()
