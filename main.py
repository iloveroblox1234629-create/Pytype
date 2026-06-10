#!/usr/bin/env python3
"""
main.py — Entry point for AutoTyper Pro.

Run with: python main.py
"""

import tkinter as tk
from gui.app import AutoTyperPro
from config import BG, TEXT


def main():
    """Launch AutoTyper Pro."""
    root = tk.Tk()
    root.tk_setPalette(background=BG, foreground=TEXT)
    app = AutoTyperPro(root)

    # Start minimized to tray if configured
    if app.tray_started:
        root.withdraw()

    root.mainloop()


if __name__ == "__main__":
    main()
