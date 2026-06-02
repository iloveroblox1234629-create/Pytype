"""
settings_tab.py — Settings tab UI for AutoTyper Pro.
"""

import tkinter as tk
from tkinter import messagebox
import sys
import os

# Add parent directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from config import *


class SettingsTab:
    """Settings tab for AutoTyper Pro."""

    def __init__(self, parent, config_manager, hotkey_manager, tray_manager):
        self.parent = parent
        self.config_manager = config_manager
        self.hotkey_manager = hotkey_manager
        self.tray_manager = tray_manager

        self.frame = tk.Frame(parent, bg=BG)
        self._build_ui()

    def _build_ui(self):
        """Build the settings tab UI."""
        settings_frame = tk.Frame(self.frame, bg=BG)
        settings_frame.pack(fill="both", expand=True, padx=20, pady=20)

        # Hotkeys section
        hotkeys_card = self._card(settings_frame)
        hotkeys_card.pack(fill="x", pady=(0, 10))

        tk.Label(hotkeys_card, text="Global Hotkeys",
                 font=("Segoe UI", 10, "bold"), bg=CARD, fg=TEXT).pack(anchor="w", padx=12, pady=(8, 2))

        hotkeys_inner = tk.Frame(hotkeys_card, bg=CARD)
        hotkeys_inner.pack(fill="x", padx=12, pady=(0, 10))

        if self.hotkey_manager.is_available():
            tk.Label(hotkeys_inner, text="F9: Start/Pause Typing",
                     font=("Segoe UI", 9), bg=CARD, fg=TEXT).pack(anchor="w")
            tk.Label(hotkeys_inner, text="F10: Stop Typing",
                     font=("Segoe UI", 9), bg=CARD, fg=TEXT).pack(anchor="w", pady=(2, 0))
        else:
            tk.Label(hotkeys_inner, text="Hotkeys unavailable (install 'keyboard' module)",
                     font=("Segoe UI", 9), bg=CARD, fg=RED).pack(anchor="w")

        # System tray section
        tray_card = self._card(settings_frame)
        tray_card.pack(fill="x", pady=(0, 10))

        tk.Label(tray_card, text="System Tray",
                 font=("Segoe UI", 10, "bold"), bg=CARD, fg=TEXT).pack(anchor="w", padx=12, pady=(8, 2))

        tray_inner = tk.Frame(tray_card, bg=CARD)
        tray_inner.pack(fill="x", padx=12, pady=(0, 10))

        if self.tray_manager.is_available():
            self.tray_var = tk.BooleanVar(value=self.config_manager.get("tray", True))
            tray_check = tk.Checkbutton(
                tray_inner,
                text="Minimize to system tray instead of taskbar",
                variable=self.tray_var,
                font=("Segoe UI", 9),
                bg=CARD, fg=TEXT,
                selectcolor=SURFACE,
                activebackground=CARD,
                activeforeground=TEXT,
                relief="flat", bd=0,
                cursor="hand2",
            )
            tray_check.pack(anchor="w")
        else:
            tk.Label(tray_inner, text="System tray unavailable (install 'pystray' and 'pillow' modules)",
                     font=("Segoe UI", 9), bg=CARD, fg=RED).pack(anchor="w")

        # Burst settings section
        burst_card = self._card(settings_frame)
        burst_card.pack(fill="x", pady=(0, 10))

        tk.Label(burst_card, text="Burst Settings (when variation is enabled)",
                 font=("Segoe UI", 10, "bold"), bg=CARD, fg=TEXT).pack(anchor="w", padx=12, pady=(8, 2))

        burst_inner = tk.Frame(burst_card, bg=CARD)
        burst_inner.pack(fill="x", padx=12, pady=(0, 10))

        # Burst range
        burst_range_frame = tk.Frame(burst_inner, bg=CARD)
        burst_range_frame.pack(fill="x", pady=2)
        tk.Label(burst_range_frame, text="WPM variation range:",
                 font=("Segoe UI", 9), bg=CARD, fg=MUTED).pack(side="left")
        self.burst_range_var = tk.IntVar(value=self.config_manager.get("burst_range", DEFAULT_BURST_RANGE))
        tk.Spinbox(burst_range_frame, from_=1, to=10,
                   textvariable=self.burst_range_var, width=5,
                   font=("Segoe UI", 9), bg=SURFACE, fg=TEXT).pack(side="left", padx=5)
        tk.Label(burst_range_frame, text="± WPM",
                 font=("Segoe UI", 9), bg=CARD, fg=MUTED).pack(side="left")

        # Burst length
        burst_length_frame = tk.Frame(burst_inner, bg=CARD)
        burst_length_frame.pack(fill="x", pady=2)
        tk.Label(burst_length_frame, text="Burst length (chars):",
                 font=("Segoe UI", 9), bg=CARD, fg=MUTED).pack(side="left")
        self.burst_length_var = tk.StringVar(value=self.config_manager.get("burst_length", DEFAULT_BURST_LENGTH))
        tk.Entry(burst_length_frame, textvariable=self.burst_length_var, width=10,
                 font=("Segoe UI", 9), bg=SURFACE, fg=TEXT, relief="flat", bd=1).pack(side="left", padx=5)
        tk.Label(burst_length_frame, text="characters (format: min-max)",
                 font=("Segoe UI", 9), bg=CARD, fg=MUTED).pack(side="left")

        # Apply button
        apply_btn = self._btn(settings_frame, "Apply Settings", ACCENT, self._apply_settings)
        apply_btn.pack(pady=20)

    def _card(self, parent):
        """Create a card frame."""
        return tk.Frame(parent, bg=CARD, bd=0,
                        highlightthickness=1, highlightbackground=BORDER)

    def _btn(self, parent, text, bg, cmd, fg="#ffffff", width=None):
        """Create a styled button."""
        btn = tk.Button(
            parent, text=text,
            font=("Segoe UI", 10, "bold"),
            bg=bg, fg=fg,
            activebackground=bg, activeforeground=fg,
            relief="flat", bd=0,
            padx=20, pady=8,
            cursor="hand2",
            command=cmd,
        )
        if width:
            btn.config(width=width)
        return btn

    def _apply_settings(self):
        """Apply settings."""
        # Update config from UI
        self.config_manager.update({
            "burst_range": self.burst_range_var.get(),
            "burst_length": self.burst_length_var.get(),
        })

        if self.tray_manager.is_available():
            self.config_manager.set("tray", self.tray_var.get())

        self.config_manager.save()

        # Restart hotkeys
        self.hotkey_manager.register()

        messagebox.showinfo("Settings", "Settings applied successfully!")
