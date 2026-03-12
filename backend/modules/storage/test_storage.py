import unittest
import os
import sys
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
try:
    # When executed as a module/package this works
    from .manager import StorageManager
except Exception:
    # When run directly as a script, import via the package path
    from STORAGE_TOOL.manager import StorageManager


# ONE-LINE COMMENT: Validates the StorageManager API endpoints and database persistence.

class TestStorage(unittest.TestCase):
    def setUp(self):
        self.db_name = "test_storage.db"
        self.db = StorageManager(self.db_name)

    def tearDown(self):
        if os.path.exists(self.db_name):
            os.remove(self.db_name)

    def test_upsert_and_retrieve(self):
        self.db.upsert_file("main.py", "hash123", 50, ".py")
        files = self.db.get_files_by_status("discovered")
        self.assertEqual(len(files), 1)
        self.assertEqual(files[0]['file_id'], "main.py")

    def test_linking(self):
        self.db.create_link("a.py", "b.py")
        summary = self.db.get_summary()
        self.assertEqual(summary["links"], 1)

if __name__ == "__main__":
    unittest.main()