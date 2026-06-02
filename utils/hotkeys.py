"""
hotkeys.py — Global hotkey management for AutoTyper Pro.
"""

import sys
import subprocess

# Try to import keyboard for hotkeys
try:
    import keyboard
    HOTKEYS_AVAILABLE = True
except ImportError:
    HOTKEYS_AVAILABLE = False
    print("Warning: 'keyboard' module not found. Hotkeys disabled. Install with: pip install keyboard")


class HotkeyManager:
    """Manages global hotkeys for AutoTyper Pro."""

    def __init__(self, start_pause_callback=None, stop_callback=None):
        self.start_pause_callback = start_pause_callback
        self.stop_callback = stop_callback
        self.registered = False
        self._ensure_keyboard_module()

    def _ensure_keyboard_module(self):
        """Ensure keyboard module is installed."""
        global HOTKEYS_AVAILABLE
        if not HOTKEYS_AVAILABLE:
            try:
                subprocess.check_call([sys.executable, "-m", "pip", "install", "keyboard", "-q"])
                import keyboard
                HOTKEYS_AVAILABLE = True
            except Exception:
                pass

    def register(self):
        """Register global hotkeys."""
        if not HOTKEYS_AVAILABLE:
            self.registered = False
            return False
        
        try:
            # Remove existing hotkeys first
            self.unregister()
            
            # F9: Start/Pause
            keyboard.add_hotkey('f9', self._on_start_pause, suppress=True)
            # F10: Stop
            keyboard.add_hotkey('f10', self._on_stop, suppress=True)
            self.registered = True
            return True
        except Exception as e:
            print(f"Warning: Could not register hotkeys: {e}")
            self.registered = False
            return False

    def unregister(self):
        """Unregister all hotkeys."""
        if HOTKEYS_AVAILABLE and self.registered:
            try:
                keyboard.unhook_all()
            except:
                pass
            self.registered = False

    def _on_start_pause(self):
        """Handle F9 hotkey."""
        if self.start_pause_callback:
            self.start_pause_callback()

    def _on_stop(self):
        """Handle F10 hotkey."""
        if self.stop_callback:
            self.stop_callback()

    def is_available(self):
        """Check if hotkeys are available."""
        return HOTKEYS_AVAILABLE
