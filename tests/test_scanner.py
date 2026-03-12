import unittest, os, sys, tempfile
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from backend.modules.scanner.indexer import scan_files

class TestScan(unittest.TestCase):
    def test_scan(self):
        with tempfile.TemporaryDirectory() as root:
            os.makedirs(os.path.join(root, "src")); os.makedirs(os.path.join(root, "nm"))
            with open(os.path.join(root, "src/m.py"), "w") as f: f.write("p()")
            with open(os.path.join(root, "R.md"), "w") as f: f.write("#")
            
            self.assertTrue("src/m.py" in scan_files(root) and "nm" not in str(scan_files(root)))
            self.assertNotIn("R.md", scan_files(root, allowed_extensions=[".py"]))

if __name__ == '__main__': unittest.main()
