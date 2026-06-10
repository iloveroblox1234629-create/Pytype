import unittest
from unittest.mock import patch

from utils import tray
from gui.app import AutoTyperPro


class _FakeDraw:
    def rectangle(self, *args, **kwargs):
        pass

    def text(self, *args, **kwargs):
        pass


class _FakeImage:
    @staticmethod
    def new(*args, **kwargs):
        return object()


class _FakeImageDraw:
    @staticmethod
    def Draw(*args, **kwargs):
        return _FakeDraw()


class _FakeMenu:
    SEPARATOR = object()

    def __init__(self, *items):
        self.items = items


class _FakeMenuItem:
    def __init__(self, *args, **kwargs):
        self.args = args
        self.kwargs = kwargs


class _FakeIcon:
    instances = []

    def __init__(self, *args):
        self.args = args
        self.run_detached_called = False
        self.run_called = False
        _FakeIcon.instances.append(self)

    def run_detached(self):
        self.run_detached_called = True

    def run(self):
        self.run_called = True


class _FakeIconWithoutDetached:
    instances = []

    def __init__(self, *args):
        self.args = args
        self.run_called = False
        _FakeIconWithoutDetached.instances.append(self)

    def run(self):
        self.run_called = True


class _FakePystray:
    Menu = _FakeMenu
    MenuItem = _FakeMenuItem
    Icon = _FakeIcon


class _FakePystrayWithoutDetached:
    Menu = _FakeMenu
    MenuItem = _FakeMenuItem
    Icon = _FakeIconWithoutDetached


class _FakeConfigManager:
    def __init__(self, tray_enabled=True):
        self.tray_enabled = tray_enabled

    def get(self, key, default=None):
        if key == "tray":
            return self.tray_enabled
        return default


class _FakeTrayManager:
    def __init__(self, available=True, started=True):
        self.available = available
        self.started = started

    def is_available(self):
        return self.available

    def start(self):
        return self.started


class _FakeRoot:
    def __init__(self):
        self.protocol_calls = []

    def protocol(self, *args):
        self.protocol_calls.append(args)


class TrayManagerTest(unittest.TestCase):
    def setUp(self):
        _FakeIcon.instances = []
        _FakeIconWithoutDetached.instances = []

    def test_uses_detached_tray_run_on_macos(self):
        with patch.object(tray, "TRAY_AVAILABLE", True), \
             patch.object(tray, "pystray", _FakePystray, create=True), \
             patch.object(tray, "Image", _FakeImage, create=True), \
             patch.object(tray, "ImageDraw", _FakeImageDraw, create=True), \
             patch.object(tray.sys, "platform", "darwin"), \
             patch.object(tray.threading, "Thread") as thread_class:
            manager = tray.TrayManager()
            self.assertTrue(manager.start())

        self.assertEqual(len(_FakeIcon.instances), 1)
        self.assertTrue(_FakeIcon.instances[0].run_detached_called)
        self.assertFalse(_FakeIcon.instances[0].run_called)
        thread_class.assert_not_called()

    def test_macos_without_detached_tray_run_does_not_start_thread(self):
        with patch.object(tray, "TRAY_AVAILABLE", True), \
             patch.object(tray, "pystray", _FakePystrayWithoutDetached, create=True), \
             patch.object(tray, "Image", _FakeImage, create=True), \
             patch.object(tray, "ImageDraw", _FakeImageDraw, create=True), \
             patch.object(tray.sys, "platform", "darwin"), \
             patch.object(tray.threading, "Thread") as thread_class, \
             patch("builtins.print") as print_call:
            manager = tray.TrayManager()
            self.assertFalse(manager.start())

        self.assertEqual(len(_FakeIconWithoutDetached.instances), 1)
        self.assertIsNone(manager.icon)
        self.assertFalse(_FakeIconWithoutDetached.instances[0].run_called)
        thread_class.assert_not_called()
        print_call.assert_called_once()

    def test_app_only_enables_close_to_tray_when_tray_starts(self):
        app = AutoTyperPro.__new__(AutoTyperPro)
        app.root = _FakeRoot()
        app.config_manager = _FakeConfigManager(tray_enabled=True)
        app.tray_manager = _FakeTrayManager(available=True, started=False)
        app.tray_started = False

        app._setup_tray()

        self.assertFalse(app.tray_started)
        self.assertEqual(app.root.protocol_calls, [])

    def test_app_tracks_started_tray(self):
        app = AutoTyperPro.__new__(AutoTyperPro)
        app.root = _FakeRoot()
        app.config_manager = _FakeConfigManager(tray_enabled=True)
        app.tray_manager = _FakeTrayManager(available=True, started=True)
        app.tray_started = False

        app._setup_tray()

        self.assertTrue(app.tray_started)
        self.assertEqual(app.root.protocol_calls, [("WM_DELETE_WINDOW", app._on_closing)])

    def test_app_closing_destroys_when_tray_did_not_start(self):
        app = AutoTyperPro.__new__(AutoTyperPro)
        app.config_manager = _FakeConfigManager(tray_enabled=True)
        app.tray_manager = _FakeTrayManager(available=True, started=False)
        app.tray_started = False
        calls = []
        app._hide_window = lambda: calls.append("hide")
        app._destroy_app = lambda: calls.append("destroy")

        app._on_closing()

        self.assertEqual(calls, ["destroy"])


if __name__ == "__main__":
    unittest.main()
