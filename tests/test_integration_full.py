import unittest, os, sys, tempfile, json
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from backend.modules.scanner.indexer import scan_files
from backend.modules.middleware.orchestrator import SyncOrchestrator
from backend.modules.linker.core import LinkerCore
from backend.modules.graph.generator import GraphGenerator

class TestInt(unittest.TestCase):
    def test_flow(self):
        with tempfile.TemporaryDirectory() as root:
            db, g_out = os.path.join(root, "i.db"), os.path.join(root, "g.json")
            with open(os.path.join(root, "m.py"), "w") as f: f.write("import u\nu.h()")
            with open(os.path.join(root, "u.py"), "w") as f: f.write("def h(): pass")
            
            self.assertEqual(len(scan_files(root)), 2)
            self.assertEqual(SyncOrchestrator(root, db).sync_file_list(["m.py", "u.py"])['processed'], 2)
            self.assertTrue(LinkerCore(db, root).run()['links'] > 0)
            
            gen = GraphGenerator(db)
            gen.sync_from_db(); gen.export_json(g_out)
            with open(g_out) as f: self.assertTrue(len(json.load(f)['files']) >= 2)

if __name__ == '__main__': unittest.main()
