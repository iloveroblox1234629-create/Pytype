"""
utils — Utilities package for AutoTyper Pro.
"""

__all__ = ["HotkeyManager", "HOTKEYS_AVAILABLE", "TrayManager", "TRAY_AVAILABLE", "SnippetManager"]


def __getattr__(name):
    """Load optional utility modules only when their symbols are requested."""
    if name in {"HotkeyManager", "HOTKEYS_AVAILABLE"}:
        from . import hotkeys
        return getattr(hotkeys, name)
    if name in {"TrayManager", "TRAY_AVAILABLE"}:
        from . import tray
        return getattr(tray, name)
    if name == "SnippetManager":
        from .snippets import SnippetManager
        return SnippetManager
    raise AttributeError(f"module 'utils' has no attribute {name!r}")
