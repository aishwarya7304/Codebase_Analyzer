import unittest, os, sys
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from unittest.mock import patch
from backend.modules.analysis.orchestrator import AnalysisAgent
from backend.modules.storage.manager import StorageManager
import backend.settings as S

class TestAnalysis(unittest.TestCase):
    def setUp(self):
        self.db = StorageManager("test_analysis.db")
        self.db.upsert_file("test.py", "hash1", 10, ".py")
        self.db.upsert_entity("test.py::main", "test.py", "main", "function", 1, 5, "hash")
        S.global_settings.analysis_strategy = "complete"
    def tearDown(self):
        if os.path.exists("test_analysis.db"): os.remove("test_analysis.db")
    @patch("backend.modules.analysis.orchestrator.bridge.get_llm_response", return_value="Summary")
    @patch("backend.modules.analysis.orchestrator.manager.broadcast")
    def test_analyze(self, _, __):
        with open("test.py", "w") as f: f.write("def main(): pass")
        try:
            AnalysisAgent(".", "test_analysis.db").analyze_entities()
            self.assertEqual(self.db.get_description("test.py::main", is_entity=True), "Summary")
        finally:
            if os.path.exists("test.py"): os.remove("test.py")

if __name__ == '__main__': unittest.main()