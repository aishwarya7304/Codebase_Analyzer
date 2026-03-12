import unittest, os, sys, tempfile
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from backend.modules.linker.core import LinkerCore
from backend.modules.storage.manager import StorageManager

class TestLinker(unittest.TestCase):
    def test_linker(self):
        with tempfile.TemporaryDirectory() as root:
            db_path = os.path.join(root, "l.db")
            db = StorageManager(db_path)
            # Basic Link
            with open(os.path.join(root, "m.py"), "w") as f: f.write("import l\nl.f()")
            with open(os.path.join(root, "l.py"), "w") as f: f.write("def f(): pass")
            db.upsert_file("m.py", "h1", 10, ".py"); db.upsert_file("l.py", "h2", 10, ".py")
            LinkerCore(db_path, root).run()
            self.assertTrue(any(l['source_id']=="m.py" and l['target_id']=="l.py" for l in db.get_all_links()))
            
            # Inheritance
            with open(os.path.join(root, "p.py"), "w") as f: f.write("class A: pass")
            with open(os.path.join(root, "c.py"), "w") as f: f.write("from p import A\nclass B(A): pass")
            db.upsert_file("p.py", "hp", 10, ".py"); db.upsert_file("c.py", "hc", 10, ".py")
            LinkerCore(db_path, root).run()
            self.assertTrue(any(l['link_type']=='inheritance' and l['source_id']=="c.py" for l in db.get_all_links()))
            
            # JS/TS Inheritance
            with open(os.path.join(root, "V.js"), "w") as f: f.write("export class Vehicle {}")
            with open(os.path.join(root, "C.js"), "w") as f: f.write("import { Vehicle } from './V';\nexport class Car extends Vehicle {}")
            db.upsert_file("V.js", "hV", 10, ".js"); db.upsert_file("C.js", "hC", 10, ".js")
            LinkerCore(db_path, root).run()
            self.assertTrue(any(l['source_id']=="C.js" and l['target_id']=="V.js" for l in db.get_all_links()))

if __name__ == '__main__': unittest.main()