"""
tray.py — System tray support for AutoTyper Pro.
"""

import sys
import subprocess
import threading
from config import BG, ACCENT, TEXT

# Try to import pystray for system tray
try:
    import pystray
    from PIL import Image, ImageDraw
    TRAY_AVAILABLE = True
except ImportError:
    TRAY_AVAILABLE = False
    print("Note: 'pystray' and 'Pillow' not found. System tray disabled. Install with: pip install pystray pillow")


class TrayManager:
    """Manages system tray icon for AutoTyper Pro."""

    def __init__(self, show_callback=None, hide_callback=None, quit_callback=None):
        self.show_callback = show_callback
        self.hide_callback = hide_callback
        self.quit_callback = quit_callback
        self.icon = None
        self._ensure_tray_modules()

    def _ensure_tray_modules(self):
        """Ensure pystray and pillow are installed."""
        global TRAY_AVAILABLE
        if not TRAY_AVAILABLE:
            try:
                subprocess.check_call([sys.executable, "-m", "pip", "install", "pystray", "pillow", "-q"])
                import pystray
                from PIL import Image, ImageDraw
                TRAY_AVAILABLE = True
            except Exception:
                pass

    def _create_icon_image(self):
        """Create a simple tray icon."""
        image = Image.new('RGB', (64, 64), color=BG)
        dc = ImageDraw.Draw(image)
        dc.rectangle([16, 16, 48, 48], fill=ACCENT)
        dc.text((20, 25), "A", fill=TEXT)
        return image

    def start(self):
        """Start the system tray icon in a background thread."""
        if not TRAY_AVAILABLE:
            return False
        
        try:
            menu = pystray.Menu(
                pystray.MenuItem("Show", self._on_show, default=True),
                pystray.MenuItem("Hide", self._on_hide),
                pystray.Menu.SEPARATOR,
                pystray.MenuItem("Quit", self._on_quit)
            )
            
            self.icon = pystray.Icon(
                "AutoTyper Pro",
                self._create_icon_image(),
                "AutoTyper Pro",
                menu
            )
            
            threading.Thread(target=self.icon.run, daemon=True).start()
            return True
        except Exception as e:
            print(f"Warning: Could not start tray icon: {e}")
            return False

    def stop(self):
        """Stop the system tray icon."""
        if self.icon:
            try:
                self.icon.stop()
            except:
                pass
            self.icon = None

    def is_available(self):
        """Check if system tray is available."""
        return TRAY_AVAILABLE

    def _on_show(self):
        """Handle Show menu item."""
        if self.show_callback:
            self.show_callback()

    def _on_hide(self):
        """Handle Hide menu item."""
        if self.hide_callback:
            self.hide_callback()

    def _on_quit(self):
        """Handle Quit menu item."""
        if self.quit_callback:
            self.quit_callback()
