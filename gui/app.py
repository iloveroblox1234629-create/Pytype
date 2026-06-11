"""
app.py — Main application class for AutoTyper Pro.
"""

import tkinter as tk
from tkinter import ttk, messagebox
import sys
import os

# Add parent directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from config import *
from core.config_manager import ConfigManager
from core.typer import TypingWorker
from utils.hotkeys import HotkeyManager
from utils.tray import TrayManager
from utils.snippets import SnippetManager
from gui.typing_tab import TypingTab
from gui.snippets_tab import SnippetsTab
from gui.settings_tab import SettingsTab


class AutoTyperPro:
    """Main application class for AutoTyper Pro."""

    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        self.root.title(WINDOW_TITLE)
        self.root.geometry(WINDOW_GEOMETRY)
        self.root.minsize(*WINDOW_MIN_SIZE)
        self.root.configure(bg=BG)

        # Initialize managers
        self.config_manager = ConfigManager()
        self.snippet_manager = SnippetManager()
        self.typing_worker = TypingWorker(
            status_callback=self._on_typing_status,
            finish_callback=self._on_typing_finish
        )
        self.hotkey_manager = HotkeyManager(
            start_pause_callback=self._hotkey_start_pause,
            stop_callback=self._hotkey_stop
        )
        self.tray_manager = TrayManager(
            show_callback=self._show_window,
            hide_callback=self._hide_window,
            quit_callback=self._quit_app
        )
        self.tray_started = False

        # State
        self.live_wpm_var = tk.StringVar(value="")

        # Build UI
        self._configure_styles()
        self._build_ui()
        self._setup_hotkeys()
        self._setup_tray()
        self._update_status("Ready — paste your text, set a speed, then click Start")

    def _configure_styles(self) -> None:
        """Configure ttk styles."""
        style = ttk.Style()
        style.theme_use("clam")

        style.configure(
            "Speed.Horizontal.TScale",
            background=CARD,
            troughcolor=SURFACE,
            sliderlength=22,
            sliderrelief="flat",
            borderwidth=0,
        )
        style.map("Speed.Horizontal.TScale",
                  background=[("active", CARD)],
                  troughcolor=[("active", SURFACE)])

        style.configure("Vertical.TScrollbar",
                        background=CARD, troughcolor=SURFACE,
                        bordercolor=CARD, arrowcolor=MUTED,
                        relief="flat")

    def _build_ui(self) -> None:
        """Build the main user interface."""
        # Header
        header = tk.Frame(self.root, bg=BG)
        header.pack(fill="x", padx=20, pady=(16, 6))

        tk.Label(header, text="⌨  AutoTyper Pro",
                 font=("Segoe UI", 18, "bold"), bg=BG, fg=TEXT).pack(side="left")
        tk.Label(header, text="Paste  ·  Set speed  ·  Click Start (F9)",
                 font=("Segoe UI", 10), bg=BG, fg=MUTED).pack(side="left", padx=14)

        # Main notebook for tabs
        self.notebook = ttk.Notebook(self.root)
        self.notebook.pack(fill="both", expand=True, padx=20, pady=4)

        # Create tabs
        self.typing_tab = TypingTab(
            self.notebook,
            config_manager=self.config_manager,
            typing_worker=self.typing_worker,
            live_wpm_var=self.live_wpm_var
        )
        self.snippets_tab = SnippetsTab(
            self.notebook,
            snippet_manager=self.snippet_manager,
            typing_tab=self.typing_tab
        )
        self.settings_tab = SettingsTab(
            self.notebook,
            config_manager=self.config_manager,
            hotkey_manager=self.hotkey_manager,
            tray_manager=self.tray_manager
        )

        self.notebook.add(self.typing_tab.frame, text="  Typing  ")
        self.notebook.add(self.snippets_tab.frame, text="  Snippets  ")
        self.notebook.add(self.settings_tab.frame, text="  Settings  ")

        # Status bar
        self.status_var = tk.StringVar()
        tk.Label(self.root, textvariable=self.status_var,
                 font=("Segoe UI", 9), bg=SURFACE, fg=MUTED,
                 anchor="w", padx=14, pady=6).pack(fill="x", side="bottom")

    def _update_status(self, msg: str, color: str = MUTED) -> None:
        """Update status bar message."""
        self.root.after(0, lambda: self.status_var.set(msg))

    def _on_typing_status(self, msg: str, color: str) -> None:
        """Handle typing status updates."""
        # Check for live WPM updates
        if msg.startswith("LIVE_WPM:"):
            live_msg = msg[9:]  # Remove prefix
            self.root.after(0, lambda: self.live_wpm_var.set(live_msg))
        else:
            self._update_status(msg, color)

    def _on_typing_finish(self, msg: str) -> None:
        """Handle typing finish."""
        self.root.after(0, lambda: [
            self.typing_tab.start_btn.config(state="normal"),
            self.typing_tab.pause_btn.config(state="disabled", text="⏸  Pause"),
            self.typing_tab.stop_btn.config(state="disabled"),
            self.status_var.set(msg),
            self.live_wpm_var.set(""),
        ])

    def _setup_hotkeys(self) -> None:
        """Setup global hotkeys."""
        self.hotkey_manager.register()

    def _setup_tray(self) -> None:
        """Setup system tray."""
        if self.tray_manager.is_available() and self.config_manager.get("tray", True):
            self.tray_started = self.tray_manager.start()
            if self.tray_started:
                self.root.protocol("WM_DELETE_WINDOW", self._on_closing)

    def _hotkey_start_pause(self) -> None:
        """Handle F9 hotkey for start/pause."""
        if self.typing_worker.is_typing:
            if self.typing_worker.is_paused:
                self.typing_tab._resume()
            else:
                self.typing_tab._pause()
        else:
            self.typing_tab._start()

    def _hotkey_stop(self) -> None:
        """Handle F10 hotkey for stop."""
        if self.typing_worker.is_typing:
            self.typing_tab._stop()

    def _show_window(self) -> None:
        """Show the main window."""
        self.root.after(0, self._show_window_async)

    def _show_window_async(self) -> None:
        """Async show window."""
        self.root.deiconify()
        self.root.lift()
        self.root.focus_force()

    def _hide_window(self) -> None:
        """Hide the main window."""
        self.root.after(0, self.root.withdraw)

    def _quit_app(self) -> None:
        """Quit the application."""
        self.root.after(0, self._destroy_app)

    def _on_closing(self) -> None:
        """Handle window close event."""
        if self.tray_started:
            self._hide_window()
        else:
            self._destroy_app()

    def _destroy_app(self) -> None:
        """Destroy the application."""
        self.typing_worker.stop()
        self.hotkey_manager.unregister()
        self.tray_manager.stop()
        self.root.destroy()
