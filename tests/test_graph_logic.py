import unittest, os, sys
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from backend.modules.graph.generator import GraphGenerator
from backend.modules.storage.manager import StorageManager

class TestGraph(unittest.TestCase):
    def test_sync(self):
        db = StorageManager("g.db")
        db.upsert_file("a.py", "h1", 10, ".py"); db.upsert_file("b.py", "h2", 20, ".py")
        db.update_status("a.py", "mapped"); db.update_status("b.py", "mapped")
        db.create_link("a.py", "b.py", "import")
        gen = GraphGenerator("g.db")
        gen.sync_from_db()
        self.assertTrue(gen.graph.has_edge("a.py", "b.py"))
        self.assertIn("cycles", gen.analyze())
        if os.path.exists("g.db"): os.remove("g.db")

if __name__ == '__main__': unittest.main()