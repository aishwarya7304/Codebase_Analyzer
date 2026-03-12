import unittest, os, sys
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from backend.modules.storage.manager import StorageManager

class TestStore(unittest.TestCase):
    def test_ops(self):
        db = StorageManager("s.db")
        try:
            db.upsert_file("f.py", "h", "f.py", ".py")
            self.assertEqual(db.get_files_by_status("discovered")[0]['file_id'], "f.py")
            
            db.update_status("f.py", "mapped")
            self.assertEqual(len(db.get_files_by_status("mapped")), 1)
            
            db.upsert_entity("f::n", "f.py", "n", "func", 1, 10, "h")
            self.assertEqual(db.get_all_entities()[0]['name'], "n")
        finally: 
            if os.path.exists("s.db"): os.remove("s.db")

if __name__ == '__main__': unittest.main()