import unittest
import os
import sys
from pathlib import Path

# Ensure the repository root is on sys.path so absolute imports like
# `from STORAGE_TOOL.manager import StorageManager` in `orchestrator.py`
# can be resolved when this script is run directly from `MIDDLEWARE/`.
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from orchestrator import SyncOrchestrator

# ONE-LINE COMMENT: Tests the middleware's ability to coordinate file processing and database storage.

class TestOrchestrator(unittest.TestCase):
    def setUp(self):
        # ONE-LINE COMMENT: Creates a temporary project environment for testing the sync engine.
        self.root = Path("test_project")
        self.root.mkdir(exist_ok=True)
        (self.root / "app.py").write_text("print('hello')")
        self.sync = SyncOrchestrator(self.root, "test_sync.db")

    def tearDown(self):
        # ONE-LINE COMMENT: Cleans up test files and the temporary database after test execution.
        import shutil
        shutil.rmtree(self.root)
        if os.path.exists("test_sync.db"):
            os.remove("test_sync.db")

    def test_sync_flow(self):
        # ONE-LINE COMMENT: Validates that a file list is correctly hashed and saved via the middleware.
        report = self.sync.sync_file_list(["app.py"])
        self.assertEqual(report["processed"], 1)
        self.assertEqual(len(report["errors"]), 0)

if __name__ == "__main__":
    unittest.main()