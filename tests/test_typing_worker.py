import unittest

from core.typer import TypingWorker


class _FakeKeyboard:
    def __init__(self):
        self.calls = []

    def type(self, text):
        self.calls.append(("type", text))

    def press(self, key):
        self.calls.append(("press", key))

    def release(self, key):
        self.calls.append(("release", key))


class TypingWorkerTest(unittest.TestCase):
    def test_moves_cursor_left_after_typing_when_offset_is_set(self):
        worker = TypingWorker.__new__(TypingWorker)
        worker.keyboard = _FakeKeyboard()
        worker.stop_event = type("Event", (), {"is_set": lambda self: False})()
        worker.pause_event = type("Event", (), {"is_set": lambda self: False})()
        worker.status_callback = None
        worker.finish_callback = None
        worker.is_typing = True
        worker.is_paused = False

        worker._type_worker(
            text="abc",
            wpm=6000,
            delay=0,
            variation=False,
            special_keys=False,
            burst_range=0,
            burst_length="1-1",
            cursor_offset=2,
        )

        press_calls = [call for call in worker.keyboard.calls if call[0] == "press"]
        release_calls = [call for call in worker.keyboard.calls if call[0] == "release"]

        self.assertEqual(len(press_calls), 2)
        self.assertEqual(len(release_calls), 2)


if __name__ == "__main__":
    unittest.main()
