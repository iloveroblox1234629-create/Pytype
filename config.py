"""
config.py — Colour palette, constants, and file paths for AutoTyper Pro.
"""

import os

# ── Colour palette ───────────────────────────────────────────────────────────
BG      = "#1e1e2e"
CARD    = "#2a2a3e"
SURFACE = "#13131f"
BORDER  = "#3a3a5c"
ACCENT  = "#7c6af7"
TEXT    = "#cdd6f4"
MUTED   = "#6c7086"
GREEN   = "#a6e3a1"
RED     = "#f38ba8"
YELLOW  = "#f9e2af"
BLUE    = "#89b4fa"
WHITE   = "#ffffff"

# ── File paths ───────────────────────────────────────────────────────────────
HOME_DIR     = os.path.expanduser("~")
CONFIG_FILE  = os.path.join(HOME_DIR, ".autotyper_pro_config")
SNIPPETS_FILE = os.path.join(HOME_DIR, ".autotyper_snippets")

# ── Typing defaults ──────────────────────────────────────────────────────────
DEFAULT_WPM          = 60
DEFAULT_DELAY        = 3
DEFAULT_VARIATION    = True
DEFAULT_SPECIAL_KEYS = False
DEFAULT_BURST_RANGE  = 5
DEFAULT_BURST_LENGTH = "5-25"
CHARS_PER_WORD       = 5

# ── UI defaults ──────────────────────────────────────────────────────────────
WINDOW_TITLE   = "AutoTyper Pro"
WINDOW_GEOMETRY = "720x620"
WINDOW_MIN_SIZE = (580, 520)

# ── Placeholder text ─────────────────────────────────────────────────────────
PLACEHOLDER = "Paste or type the text you want AutoTyper to type for you…"
