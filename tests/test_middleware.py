import unittest, os, sys, tempfile
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from backend.modules.middleware.orchestrator import SyncOrchestrator
from backend.modules.storage.manager import StorageManager

class TestMid(unittest.TestCase):
    def test_sync(self):
        with tempfile.TemporaryDirectory() as root:
            db = os.path.join(root, "m.db")
            sm, orch = StorageManager(db), SyncOrchestrator(root, db)
            
            with open(os.path.join(root, "n.py"), "w") as f: f.write("p()")
            self.assertEqual(orch.sync_file_list(["n.py"])['processed'], 1)
            self.assertEqual(len(sm.get_files_by_status("discovered")), 1)
            
            sm.upsert_file("o.py", "h", "o.py", ".py")
            orch.sync_file_list([])
            self.assertEqual(len(sm.get_files_by_status("discovered")), 0)

if __name__ == '__main__': unittest.main()
