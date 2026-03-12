import unittest, os, sys
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from unittest.mock import patch, MagicMock
from backend.modules.llm import bridge
import backend.settings as S

class TestLLM(unittest.TestCase):
    def setUp(self): self.old = S.global_settings
    def tearDown(self): S.global_settings = self.old

    @patch("backend.modules.llm.bridge.ask_ollama", return_value="Hi")
    def test_local(self, _):
        S.global_settings = MagicMock(use_llm=True, llm_mode="local")
        self.assertEqual(bridge.get_llm_response("hi"), "Hi")

    def test_off(self):
        S.global_settings = MagicMock(use_llm=False)
        self.assertIn("disabled", bridge.get_llm_response("hi"))

if __name__ == '__main__': unittest.main()