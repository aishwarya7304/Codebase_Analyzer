import unittest, sys, os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from backend.modules.hashing.engine import get_logic_hash

class TestHash(unittest.TestCase):
    def test_hash(self):
        self.assertEqual(get_logic_hash("def f():\n #c\n return 1", ".py"), get_logic_hash("def f():\n return 1", ".py"))
        self.assertEqual(get_logic_hash("p('hi')", ".py"), get_logic_hash("p('hi')", ".py"))

if __name__ == '__main__':
    unittest.main()