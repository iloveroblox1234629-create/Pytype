import tempfile
import unittest
from pathlib import Path

from core.config_manager import ConfigManager
from gui.typing_tab import TypingTab


class _FakeVar:
    def __init__(self, value):
        self.value = value

    def get(self):
        return self.value

    def set(self, value):
        self.value = value


class _FakeButton:
    def __init__(self):
        self.config_calls = []

    def config(self, **kwargs):
        self.config_calls.append(kwargs)


class _FakeFrame:
    @staticmethod
    def clipboard_get():
        return ""


class _FakeTypingWorker:
    def __init__(self):
        self.started_with = None

    def start(self, **kwargs):
        self.started_with = kwargs


class TypingDefaultsTest(unittest.TestCase):
    def test_saves_typing_defaults_to_config_file(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            config_file = Path(temp_dir) / "config.json"
            manager = ConfigManager(str(config_file))
            tab = TypingTab.__new__(TypingTab)
            tab.config_manager = manager
            tab.wpm_var = _FakeVar(145)
            tab.delay_var = _FakeVar(8)
            tab.variation_var = _FakeVar(False)
            tab.special_keys_var = _FakeVar(True)

            tab._save_typing_defaults()

            reloaded = ConfigManager(str(config_file))
            self.assertEqual(reloaded.get("wpm"), 145)
            self.assertEqual(reloaded.get("delay"), 8)
            self.assertFalse(reloaded.get("variation"))
            self.assertTrue(reloaded.get("special_keys"))

    def test_start_persists_defaults_used_by_typing_worker(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            config_file = Path(temp_dir) / "config.json"
            manager = ConfigManager(str(config_file))
            worker = _FakeTypingWorker()
            tab = TypingTab.__new__(TypingTab)
            tab.config_manager = manager
            tab.typing_worker = worker
            tab.frame = _FakeFrame()
            tab.start_btn = _FakeButton()
            tab.pause_btn = _FakeButton()
            tab.stop_btn = _FakeButton()
            tab.wpm_var = _FakeVar(92)
            tab.delay_var = _FakeVar(4)
            tab.variation_var = _FakeVar(True)
            tab.special_keys_var = _FakeVar(True)
            tab._get_text = lambda: "hello"

            tab._start()

            self.assertEqual(worker.started_with["wpm"], 92)
            self.assertEqual(worker.started_with["delay"], 4)
            self.assertTrue(worker.started_with["variation"])
            self.assertTrue(worker.started_with["special_keys"])

            reloaded = ConfigManager(str(config_file))
            self.assertEqual(reloaded.get("wpm"), 92)
            self.assertEqual(reloaded.get("delay"), 4)
            self.assertTrue(reloaded.get("variation"))
            self.assertTrue(reloaded.get("special_keys"))


if __name__ == "__main__":
    unittest.main()
