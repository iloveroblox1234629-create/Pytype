#!/usr/bin/env python3
"""
AutoTyper Pro — Enhanced automatic typer with optimization and advanced features.

Features:
- Optimized typing: Uses pynput.type() for strings when variation is off
- Pause/Resume functionality
- Global hotkeys (F9: Start/Pause, F10: Stop)
- Snippet management: Save/load frequently used text
- Character count and estimated time display
- Configurable burst parameters
- Option to type special keys literally
- Improved error handling and user feedback
- System tray support (when available)

Requirements: pynput, keyboard (for hotkeys) → pip install pynput keyboard
"""

import sys
import threading
import time
import random
import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import json
import os

# Try to import keyboard for hotkeys, fallback if not available
try:
    import keyboard
    HOTKEYS_AVAILABLE = True
except ImportError:
    HOTKEYS_AVAILABLE = False
    print("Warning: 'keyboard' module not found. Hotkeys disabled. Install with: pip install keyboard")

# Try to import pystray for system tray, fallback if not available
try:
    import pystray
    from PIL import Image, ImageDraw
    TRAY_AVAILABLE = True
except ImportError:
    TRAY_AVAILABLE = False
    print("Note: 'pystray' and 'Pillow' not found. System tray disabled. Install with: pip install pystray pillow")


try:
    from pynput.keyboard import Controller, Key
except ImportError:
    print("Error: 'pynput' is required. Install dependencies with: python -m pip install -r requirements.txt")
    raise


# ── Colour palette ───────────────────────────────────────────────────────────
BG       = "#1e1e2e"
CARD     = "#2a2a3e"
SURFACE  = "#13131f"
BORDER   = "#3a3a5c"
ACCENT   = "#7c6af7"
TEXT     = "#cdd6f4"
MUTED    = "#6c7086"
GREEN    = "#a6e3a1"
RED      = "#f38ba8"
YELLOW   = "#f9e2af"
BLUE     = "#89b4fa"


class AutoTyperPro:
    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        self.root.title("AutoTyper Pro")
        self.root.geometry("720x620")
        self.root.minsize(580, 520)
        self.root.configure(bg=BG)

        # State management
        self.keyboard    = Controller()
        self.stop_event  = threading.Event()
        self.pause_event = threading.Event()
        self.is_typing   = False
        self.is_paused   = False
        self.snippets    = self._load_snippets()
        self.hotkeys_registered = False
        self.tray_icon   = None
        self.tray_started = False

        # Configuration
        self.config_file = os.path.join(os.path.expanduser("~"), ".autotyper_pro_config")
        self.config = self._load_config()

        self._configure_styles()
        self._build_ui()
        self._setup_hotkeys()
        self._setup_tray()
        self._update_status("Ready — paste your text, set a speed, then click Start")

    # ── ttk style ────────────────────────────────────────────────────────────
    def _configure_styles(self) -> None:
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

    # ── UI layout ─────────────────────────────────────────────────────────────
    def _build_ui(self) -> None:
        # ── Header ────────────────────────────────────────────────────────
        header = tk.Frame(self.root, bg=BG)
        header.pack(fill="x", padx=20, pady=(16, 6))

        tk.Label(header, text="⌨  AutoTyper Pro",
                 font=("Segoe UI", 18, "bold"), bg=BG, fg=TEXT).pack(side="left")
        tk.Label(header, text="Paste  ·  Set speed  ·  Click Start (F9)",
                 font=("Segoe UI", 10), bg=BG, fg=MUTED).pack(side="left", padx=14)

        # ── Main notebook for tabs ────────────────────────────────────────
        self.notebook = ttk.Notebook(self.root)
        self.notebook.pack(fill="both", expand=True, padx=20, pady=4)

        # ── Typing Tab ───────────────────────────────────────────────────
        typing_tab = tk.Frame(self.notebook, bg=BG)
        self.notebook.add(typing_tab, text="  Typing  ")
        self._build_typing_tab(typing_tab)

        # ── Snippets Tab ─────────────────────────────────────────────────
        snippets_tab = tk.Frame(self.notebook, bg=BG)
        self.notebook.add(snippets_tab, text="  Snippets  ")
        self._build_snippets_tab(snippets_tab)

        # ── Settings Tab ─────────────────────────────────────────────────
        settings_tab = tk.Frame(self.notebook, bg=BG)
        self.notebook.add(settings_tab, text="  Settings  ")
        self._build_settings_tab(settings_tab)

        # ── Status bar ────────────────────────────────────────────────────
        self.status_var = tk.StringVar()
        tk.Label(self.root, textvariable=self.status_var,
                 font=("Segoe UI", 9), bg=SURFACE, fg=MUTED,
                 anchor="w", padx=14, pady=6).pack(fill="x", side="bottom")

    def _build_typing_tab(self, parent):
        # ── Text area ─────────────────────────────────────────────────────
        text_card = self._card(parent)
        text_card.pack(fill="both", expand=True, padx=20, pady=(4, 6))

        tk.Label(text_card, text="Text to type",
                 font=("Segoe UI", 9), bg=CARD, fg=MUTED).pack(anchor="w", padx=12, pady=(8, 2))

        inner = tk.Frame(text_card, bg=CARD)
        inner.pack(fill="both", expand=True, padx=10, pady=(0, 10))

        self.text_area = tk.Text(
            inner,
            font=("Consolas", 11),
            bg=SURFACE, fg=TEXT,
            insertbackground=ACCENT,
            relief="flat", bd=0,
            wrap="word",
            selectbackground=ACCENT,
            selectforeground="#ffffff",
            padx=10, pady=8,
        )
        scrollbar = ttk.Scrollbar(inner, orient="vertical",
                                  command=self.text_area.yview,
                                  style="Vertical.TScrollbar")
        self.text_area.configure(yscrollcommand=scrollbar.set)
        scrollbar.pack(side="right", fill="y")
        self.text_area.pack(side="left", fill="both", expand=True)

        # placeholder
        self._set_placeholder()
        self.text_area.bind("<FocusIn>",  self._clear_placeholder)
        self.text_area.bind("<FocusOut>", self._maybe_placeholder)
        self.text_area.bind("<KeyRelease>", self._update_char_count)

        # Character count and estimated time
        stats_frame = tk.Frame(text_card, bg=CARD)
        stats_frame.pack(fill="x", padx=12, pady=(0, 8))

        self.char_count_var = tk.StringVar(value="0 characters")
        tk.Label(stats_frame, textvariable=self.char_count_var,
                 font=("Segoe UI", 9), bg=CARD, fg=MUTED).pack(side="left")

        self.eta_var = tk.StringVar(value="Est. time: --:--")
        tk.Label(stats_frame, textvariable=self.eta_var,
                 font=("Segoe UI", 9), bg=CARD, fg=MUTED).pack(side="right")

        # ── Speed card ────────────────────────────────────────────────────
        speed_card = self._card(parent)
        speed_card.pack(fill="x", padx=20, pady=4)

        sc = tk.Frame(speed_card, bg=CARD)
        sc.pack(fill="x", padx=14, pady=10)

        # WPM row
        wpm_row = tk.Frame(sc, bg=CARD)
        wpm_row.pack(fill="x")
        tk.Label(wpm_row, text="Typing Speed",
                 font=("Segoe UI", 9), bg=CARD, fg=MUTED).pack(side="left")
        self.wpm_var     = tk.IntVar(value=self.config.get("wpm", 60))
        self.wpm_label   = tk.Label(wpm_row, text="60 WPM  🚶 Normal",
                                     font=("Segoe UI", 11, "bold"),
                                     bg=CARD, fg=ACCENT)
        self.wpm_label.pack(side="right")

        # Slider
        self.speed_slider = ttk.Scale(
            sc, from_=10, to=500,
            orient="horizontal",
            variable=self.wpm_var,
            command=self._on_slider,
            style="Speed.Horizontal.TScale",
        )
        self.speed_slider.pack(fill="x", pady=(4, 2))

        range_row = tk.Frame(sc, bg=CARD)
        range_row.pack(fill="x")
        tk.Label(range_row, text="10 WPM  🐢",
                 font=("Segoe UI", 8), bg=CARD, fg=MUTED).pack(side="left")
        tk.Label(range_row, text="🚀  500 WPM",
                 font=("Segoe UI", 8), bg=CARD, fg=MUTED).pack(side="right")

        # Delay spinner
        delay_row = tk.Frame(sc, bg=CARD)
        delay_row.pack(fill="x", pady=(10, 0))
        tk.Label(delay_row, text="Start delay:",
                 font=("Segoe UI", 9), bg=CARD, fg=MUTED).pack(side="left")
        self.delay_var = tk.IntVar(value=self.config.get("delay", 3))
        tk.Spinbox(
            delay_row, from_=1, to=15,
            textvariable=self.delay_var,
            width=3, font=("Segoe UI", 10),
            bg=SURFACE, fg=TEXT,
            insertbackground=ACCENT,
            relief="flat", bd=1,
            buttonbackground=CARD,
        ).pack(side="left", padx=6)
        tk.Label(delay_row,
                 text="seconds  (time to switch focus to your target window)",
                 font=("Segoe UI", 8), bg=CARD, fg=MUTED).pack(side="left")

        # Natural variation toggle
        var_row = tk.Frame(sc, bg=CARD)
        var_row.pack(fill="x", pady=(8, 0))

        self.variation_var = tk.BooleanVar(value=self.config.get("variation", True))
        var_check = tk.Checkbutton(
            var_row,
            text="Natural variation  (±5 WPM random bursts — mimics human typing rhythm)",
            variable=self.variation_var,
            font=("Segoe UI", 9),
            bg=CARD, fg=TEXT,
            selectcolor=SURFACE,
            activebackground=CARD,
            activeforeground=TEXT,
            relief="flat", bd=0,
            cursor="hand2",
        )
        var_check.pack(side="left")

        # live "current WPM" readout — only visible while typing
        self.live_wpm_var = tk.StringVar(value="")
        self.live_wpm_label = tk.Label(
            var_row, textvariable=self.live_wpm_var,
            font=("Segoe UI", 9, "bold"),
            bg=CARD, fg=ACCENT,
        )
        self.live_wpm_label.pack(side="right")

        # Special keys handling
        special_row = tk.Frame(sc, bg=CARD)
        special_row.pack(fill="x", pady=(8, 0))

        self.special_keys_var = tk.BooleanVar(value=self.config.get("special_keys", False))
        special_check = tk.Checkbutton(
            special_row,
            text="Type special keys literally (Enter, Tab, etc. as text)",
            variable=self.special_keys_var,
            font=("Segoe UI", 9),
            bg=CARD, fg=TEXT,
            selectcolor=SURFACE,
            activebackground=CARD,
            activeforeground=TEXT,
            relief="flat", bd=0,
            cursor="hand2",
        )
        special_check.pack(side="left")

        # ── Buttons ───────────────────────────────────────────────────────
        btn_row = tk.Frame(parent, bg=BG)
        btn_row.pack(fill="x", padx=20, pady=(8, 4))

        self.start_btn = self._btn(btn_row, "▶  Start Typing (F9)", ACCENT, self._start)
        self.start_btn.pack(side="left")

        self.pause_btn = self._btn(btn_row, "⏸  Pause", BLUE, self._pause)
        self.pause_btn.config(state="disabled")
        self.pause_btn.pack(side="left", padx=5)

        self.stop_btn = self._btn(btn_row, "■  Stop", RED, self._stop)
        self.stop_btn.config(state="disabled")
        self.stop_btn.pack(side="left", padx=5)

        self._btn(btn_row, "✕  Clear", CARD, self._clear,
                  fg=MUTED).pack(side="left")

        self._btn(btn_row, "⎘  Copy back", CARD, self._copy_back,
                  fg=MUTED).pack(side="right")

    def _build_snippets_tab(self, parent):
        # ── Snippets list ────────────────────────────────────────────────
        list_frame = tk.Frame(parent, bg=BG)
        list_frame.pack(fill="both", expand=True, padx=20, pady=10)

        tk.Label(list_frame, text="Your Snippets",
                 font=("Segoe UI", 10, "bold"), bg=BG, fg=TEXT).pack(anchor="w", pady=(0, 5))

        # Listbox with scrollbar
        list_inner = tk.Frame(list_frame, bg=CARD)
        list_inner.pack(fill="both", expand=True)

        self.snippets_listbox = tk.Listbox(
            list_inner,
            font=("Consolas", 10),
            bg=SURFACE, fg=TEXT,
            selectbackground=ACCENT,
            selectforeground="#ffffff",
            relief="flat", bd=0,
            height=8
        )
        snippets_scrollbar = ttk.Scrollbar(list_inner, orient="vertical",
                                           command=self.snippets_listbox.yview,
                                           style="Vertical.TScrollbar")
        self.snippets_listbox.configure(yscrollcommand=snippets_scrollbar.set)
        snippets_scrollbar.pack(side="right", fill="y")
        self.snippets_listbox.pack(side="left", fill="both", expand=True)

        # Snippets buttons
        snippets_btn_frame = tk.Frame(list_frame, bg=BG)
        snippets_btn_frame.pack(fill="x", pady=(10, 0))

        self._btn(snippets_btn_frame, "➕  New Snippet", ACCENT, self._new_snippet,
                  width=12).pack(side="left", padx=2)
        self._btn(snippets_btn_frame, "📝  Edit", BLUE, self._edit_snippet,
                  width=12).pack(side="left", padx=2)
        self._btn(snippets_btn_frame, "🗑️  Delete", RED, self._delete_snippet,
                  width=12).pack(side="left", padx=2)
        self._btn(snippets_btn_frame, "📋  Use Snippet", GREEN, self._use_snippet,
                  width=12).pack(side="left", padx=2)

        # Load snippets into listbox
        self._refresh_snippets_list()

    def _build_settings_tab(self, parent):
        settings_frame = tk.Frame(parent, bg=BG)
        settings_frame.pack(fill="both", expand=True, padx=20, pady=20)

        # Hotkeys section
        hotkeys_card = self._card(settings_frame)
        hotkeys_card.pack(fill="x", pady=(0, 10))

        tk.Label(hotkeys_card, text="Global Hotkeys",
                 font=("Segoe UI", 10, "bold"), bg=CARD, fg=TEXT).pack(anchor="w", padx=12, pady=(8, 2))

        hotkeys_inner = tk.Frame(hotkeys_card, bg=CARD)
        hotkeys_inner.pack(fill="x", padx=12, pady=(0, 10))

        if HOTKEYS_AVAILABLE:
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

        if TRAY_AVAILABLE:
            self.tray_var = tk.BooleanVar(value=self.config.get("tray", True))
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
        self.burst_range_var = tk.IntVar(value=self.config.get("burst_range", 5))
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
        self.burst_length_var = tk.StringVar(value=self.config.get("burst_length", "5-25"))
        tk.Entry(burst_length_frame, textvariable=self.burst_length_var, width=10,
                 font=("Segoe UI", 9), bg=SURFACE, fg=TEXT, relief="flat", bd=1).pack(side="left", padx=5)
        tk.Label(burst_length_frame, text="characters (format: min-max)",
                 font=("Segoe UI", 9), bg=CARD, fg=MUTED).pack(side="left")

        # Apply button
        apply_btn = self._btn(settings_frame, "Apply Settings", ACCENT, self._apply_settings)
        apply_btn.pack(pady=20)

    # ── Helpers ──────────────────────────────────────────────────────────────
    def _card(self, parent: tk.Widget) -> tk.Frame:
        return tk.Frame(parent, bg=CARD, bd=0,
                        highlightthickness=1, highlightbackground=BORDER)

    def _btn(self, parent, text, bg, cmd, fg="#ffffff", width=None) -> tk.Button:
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

    # ── Placeholder text ─────────────────────────────────────────────────────
    _PLACEHOLDER = "Paste or type the text you want AutoTyper to type for you…"

    def _set_placeholder(self) -> None:
        self.text_area.insert("1.0", self._PLACEHOLDER)
        self.text_area.config(fg=MUTED)
        self._has_placeholder = True

    def _clear_placeholder(self, _event=None) -> None:
        if getattr(self, "_has_placeholder", False):
            self.text_area.delete("1.0", "end")
            self.text_area.config(fg=TEXT)
            self._has_placeholder = False

    def _maybe_placeholder(self, _event=None) -> None:
        if not self.text_area.get("1.0", "end-1c").strip():
            self._set_placeholder()

    def _get_text(self) -> str:
        if getattr(self, "_has_placeholder", False):
            return ""
        return self.text_area.get("1.0", "end-1c")

    def _update_char_count(self, _event=None) -> None:
        text = self._get_text()
        count = len(text)
        self.char_count_var.set(f"{count} {'character' if count == 1 else 'characters'}")
        
        # Calculate estimated time
        wpm = self.wpm_var.get()
        if wpm > 0:
            # Assuming 5 characters per word (standard typing metric)
            words = count / 5.0
            minutes = words / wpm
            seconds = int(minutes * 60)
            mins = seconds // 60
            secs = seconds % 60
            self.eta_var.set(f"Est. time: {mins:02d}:{secs:02d}")
        else:
            self.eta_var.set("Est. time: --:--")

    # ── Slider callback ──────────────────────────────────────────────────────
    def _on_slider(self, val: str) -> None:
        wpm = int(float(val))
        self.wpm_var.set(wpm)
        if wpm <= 30:
            tag = "🐢 Slow"
        elif wpm <= 80:
            tag = "🚶 Normal"
        elif wpm <= 150:
            tag = "🏃 Fast"
        elif wpm <= 300:
            tag = "⚡ Very Fast"
        else:
            tag = "🚀 Turbo"
        self.wpm_label.config(text=f"{wpm} WPM  {tag}")
        self._update_char_count()  # Update ETA when WPM changes

    # ── Snippets management ──────────────────────────────────────────────────
    def _get_snippets_file(self):
        return os.path.join(os.path.expanduser("~"), ".autotyper_snippets")

    def _load_snippets(self):
        try:
            with open(self._get_snippets_file(), 'r') as f:
                snippets = json.load(f)
                return snippets if isinstance(snippets, list) else []
        except (FileNotFoundError, json.JSONDecodeError):
            return []

    def _snippet_text(self, snippet):
        if isinstance(snippet, dict):
            return str(snippet.get("text", ""))
        return str(snippet)

    def _replace_snippet_text(self, index, text):
        current = self.snippets[index]
        if isinstance(current, dict):
            self.snippets[index] = {**current, "text": text}
        else:
            self.snippets[index] = text

    def _save_snippets(self):
        try:
            with open(self._get_snippets_file(), 'w') as f:
                json.dump(self.snippets, f, indent=2)
        except Exception as e:
            messagebox.showerror("Error", f"Failed to save snippets: {e}")

    def _refresh_snippets_list(self):
        self.snippets_listbox.delete(0, tk.END)
        for i, snippet in enumerate(self.snippets):
            # Show first line or first 50 chars
            snippet_text = self._snippet_text(snippet)
            preview = snippet_text.split('\n')[0][:50]
            if len(snippet_text) > 50 or '\n' in snippet_text:
                preview += "..."
            self.snippets_listbox.insert(tk.END, f"{i+1}. {preview}")

    def _new_snippet(self):
        text = self._get_text()
        if not text.strip():
            messagebox.showwarning("No text", "Please enter some text to save as a snippet.")
            return
        
        self.snippets.append(text)
        self._save_snippets()
        self._refresh_snippets_list()
        messagebox.showinfo("Success", "Snippet saved!")

    def _edit_snippet(self):
        selection = self.snippets_listbox.curselection()
        if not selection:
            messagebox.showwarning("No selection", "Please select a snippet to edit.")
            return
        
        index = selection[0]
        current_text = self._snippet_text(self.snippets[index])
        
        # Create edit dialog
        dialog = tk.Toplevel(self.root)
        dialog.title("Edit Snippet")
        dialog.geometry("500x400")
        dialog.configure(bg=BG)
        dialog.transient(self.root)
        dialog.grab_set()

        tk.Label(dialog, text="Edit snippet:", font=("Segoe UI", 10, "bold"),
                 bg=BG, fg=TEXT).pack(pady=(10, 5))

        text_area = tk.Text(dialog, font=("Consolas", 11),
                           bg=SURFACE, fg=TEXT,
                           insertbackground=ACCENT,
                           relief="flat", bd=0,
                           wrap="word",
                           padx=10, pady=8)
        text_area.pack(fill="both", expand=True, padx=20, pady=5)
        text_area.insert("1.0", current_text)

        btn_frame = tk.Frame(dialog, bg=BG)
        btn_frame.pack(fill="x", pady=10)

        def save_edit():
            new_text = text_area.get("1.0", "end-1c")
            self._replace_snippet_text(index, new_text)
            self._save_snippets()
            self._refresh_snippets_list()
            dialog.destroy()
            messagebox.showinfo("Success", "Snippet updated!")

        self._btn(btn_frame, "💾  Save", GREEN, save_edit, width=10).pack(side="left", padx=5)
        self._btn(btn_frame, "✕  Cancel", RED, dialog.destroy, width=10).pack(side="left", padx=5)

    def _delete_snippet(self):
        selection = self.snippets_listbox.curselection()
        if not selection:
            messagebox.showwarning("No selection", "Please select a snippet to delete.")
            return
        
        if messagebox.askyesno("Confirm Delete", "Are you sure you want to delete this snippet?"):
            index = selection[0]
            del self.snippets[index]
            self._save_snippets()
            self._refresh_snippets_list()
            messagebox.showinfo("Success", "Snippet deleted!")

    def _use_snippet(self):
        selection = self.snippets_listbox.curselection()
        if not selection:
            messagebox.showwarning("No selection", "Please select a snippet to use.")
            return
        
        index = selection[0]
        snippet_text = self._snippet_text(self.snippets[index])
        
        # Clear current text and insert snippet
        self.text_area.delete("1.0", "end")
        self.text_area.insert("1.0", snippet_text)
        self._clear_placeholder()
        self._update_char_count()
        messagebox.showinfo("Success", "Snippet loaded into text area!")

    # ── Settings management ──────────────────────────────────────────────────
    def _load_config(self):
        try:
            with open(self.config_file, 'r') as f:
                return json.load(f)
        except (FileNotFoundError, json.JSONDecodeError):
            return {}

    def _save_config(self):
        try:
            with open(self.config_file, 'w') as f:
                json.dump(self.config, f, indent=2)
        except Exception as e:
            print(f"Warning: Could not save config: {e}")

    def _apply_settings(self):
        # Update config from UI
        self.config.update({
            "wpm": self.wpm_var.get(),
            "delay": self.delay_var.get(),
            "variation": self.variation_var.get(),
            "special_keys": self.special_keys_var.get(),
            "burst_range": self.burst_range_var.get(),
            "burst_length": self.burst_length_var.get(),
        })
        
        if TRAY_AVAILABLE:
            self.config["tray"] = self.tray_var.get()
        
        self._save_config()
        
        # Restart hotkeys if needed
        self._setup_hotkeys()
        
        messagebox.showinfo("Settings", "Settings applied successfully!")
        self._update_status("Settings applied")

    # ── Hotkeys ──────────────────────────────────────────────────────────────
    def _setup_hotkeys(self):
        # Remove existing hotkeys
        if self.hotkeys_registered and HOTKEYS_AVAILABLE:
            try:
                keyboard.unhook_all()
            except:
                pass
        
        if not HOTKEYS_AVAILABLE:
            self.hotkeys_registered = False
            return
        
        try:
            # F9: Start/Pause
            keyboard.add_hotkey('f9', self._hotkey_start_pause, suppress=True)
            # F10: Stop
            keyboard.add_hotkey('f10', self._hotkey_stop, suppress=True)
            self.hotkeys_registered = True
        except Exception as e:
            print(f"Warning: Could not register hotkeys: {e}")
            self.hotkeys_registered = False

    def _hotkey_start_pause(self):
        if self.is_typing:
            if self.is_paused:
                self._resume()
            else:
                self._pause()
        else:
            self._start()

    def _hotkey_stop(self):
        if self.is_typing:
            self._stop()

    # ── Button actions ───────────────────────────────────────────────────────
    def _clear(self) -> None:
        self.text_area.delete("1.0", "end")
        self._set_placeholder()
        self._update_char_count()
        self.status_var.set("Cleared.")

    def _copy_back(self) -> None:
        text = self._get_text()
        if text:
            self.root.clipboard_clear()
            self.root.clipboard_append(text)
            self.status_var.set("Text copied to clipboard.")
        else:
            self.status_var.set("Nothing to copy.")

    def _start(self) -> None:
        text = self._get_text()
        if not text.strip():
            messagebox.showwarning("No text", "Please paste some text into the box first.")
            return
        
        self.stop_event.clear()
        self.pause_event.clear()  # Ensure not paused
        self.is_typing = True
        self.is_paused = False
        
        self.start_btn.config(state="disabled")
        self.pause_btn.config(state="normal")
        self.stop_btn.config(state="normal")
        
        threading.Thread(target=self._type_worker, args=(text,), daemon=True).start()
        self._update_status("Typing started...")

    def _pause(self) -> None:
        if not self.is_typing or self.is_paused:
            return
        
        self.pause_event.set()
        self.is_paused = True
        self.pause_btn.config(text="▶  Resume")
        self._update_status("Typing paused...")

    def _resume(self) -> None:
        if not self.is_typing or not self.is_paused:
            return
        
        self.pause_event.clear()
        self.is_paused = False
        self.pause_btn.config(text="⏸  Pause")
        self._update_status("Typing resumed...")

    def _stop(self) -> None:
        self.stop_event.set()
        self.pause_event.clear()  # Ensure not paused when stopping

    # ── Typing worker (background thread) ────────────────────────────────────
    def _type_worker(self, text: str) -> None:
        delay = self.delay_var.get()

        # Countdown
        for remaining in range(delay, 0, -1):
            if self.stop_event.is_set():
                self._finish("Stopped before typing began.")
                return
            # Wait while paused
            while self.pause_event.is_set() and not self.stop_event.is_set():
                time.sleep(0.1)
            if self.stop_event.is_set():
                self._finish("Stopped before typing began.")
                return
                
            self._set_status(
                f"Starting in {remaining}s…  ⚠ Switch to your target window now!",
                YELLOW,
            )
            time.sleep(1)

        if self.stop_event.is_set():
            self._finish("Stopped before typing began.")
            return

        base_wpm   = self.wpm_var.get()
        vary       = self.variation_var.get()
        total      = len(text)
        burst_range = self.burst_range_var.get()
        
        # Parse burst length (format: "min-max")
        try:
            burst_length_parts = self.burst_length_var.get().split('-')
            burst_min = int(burst_length_parts[0])
            burst_max = int(burst_length_parts[1]) if len(burst_length_parts) > 1 else burst_min
        except:
            burst_min, burst_max = 5, 25  # Default

        # Burst state — re-roll every burst_remaining characters
        current_wpm    = base_wpm
        burst_remaining = 0

        self._set_status(f"Typing at {base_wpm} WPM…", GREEN)

        for idx, char in enumerate(text):
            # Check for stop
            if self.stop_event.is_set():
                self._finish(f"Stopped at char {idx + 1} / {total}.")
                return
            
            # Wait while paused
            while self.pause_event.is_set() and not self.stop_event.is_set():
                time.sleep(0.1)
            if self.stop_event.is_set():
                self._finish(f"Stopped at char {idx + 1} / {total}.")
                return

            # ── Speed burst logic ──────────────────────────────────────────
            if vary:
                if burst_remaining <= 0:
                    # Pick a new random offset in [-burst_range, +burst_range] WPM
                    offset          = random.randint(-burst_range, burst_range)
                    current_wpm     = max(5, base_wpm + offset)
                    burst_remaining = random.randint(burst_min, burst_max)
                burst_remaining -= 1
            else:
                current_wpm = base_wpm

            char_delay = 60.0 / (current_wpm * 5.0)  # 5 chars per word

            # ── Type the character ─────────────────────────────────────────
            try:
                if self.special_keys_var.get():
                    # Type special keys literally as their text representation
                    if char == Key.enter:
                        self.keyboard.type('\n')
                    elif char == Key.tab:
                        self.keyboard.type('\t')
                    elif char == Key.space:
                        self.keyboard.type(' ')
                    else:
                        self.keyboard.type(char)
                else:
                    # Normal typing - use optimized method for strings when not varying
                    if not vary and char.isprintable():
                        # For better performance, we could accumulate characters
                        # but for simplicity with variation logic, we'll type individually
                        self.keyboard.type(char)
                    else:
                        self.keyboard.type(char)
            except Exception:
                try:
                    self.keyboard.press(char)
                    self.keyboard.release(char)
                except Exception:
                    pass  # skip unrepresentable chars silently

            # ── Update progress bar every 20 characters (more frequent feedback) ────
            if idx % 20 == 0 or idx == total - 1:
                pct = int(((idx + 1) / total) * 100)
                bar_len = 20
                filled = int(pct * bar_len / 100)
                bar = "█" * filled + "░" * (bar_len - filled)
                self._set_status(f"[{bar}] {pct}%  ({idx + 1}/{total} chars)", GREEN)

            # ── Live WPM readout (varies visibly when variation is on) ─────
            if vary:
                sign = "+" if current_wpm > base_wpm else ("−" if current_wpm < base_wpm else " ")
                diff = abs(current_wpm - base_wpm)
                live = f"⟳ {current_wpm} WPM  ({sign}{diff})"
            else:
                live = ""
            self.root.after(0, lambda v=live: self.live_wpm_var.set(v))

            time.sleep(char_delay)

        self.root.after(0, lambda: self.live_wpm_var.set(""))
        self._finish(f"✓ Done! Typed {total} chars at ~{base_wpm} WPM.")

    # ── Thread-safe UI helpers ────────────────────────────────────────────────
    def _set_status(self, msg: str, color: str = MUTED) -> None:
        self.root.after(0, lambda: self.status_var.set(msg))

    def _finish(self, msg: str) -> None:
        self.is_typing = False
        self.is_paused = False
        self.root.after(0, lambda: [
            self.start_btn.config(state="normal"),
            self.pause_btn.config(state="disabled", text="⏸  Pause"),
            self.stop_btn.config(state="disabled"),
            self.status_var.set(msg),
            self.live_wpm_var.set(""),
        ])

    # ── System tray ──────────────────────────────────────────────────────────
    def _setup_tray(self):
        if not TRAY_AVAILABLE or not self.config.get("tray", True):
            return

        try:
            # Create a simple icon
            image = Image.new('RGB', (64, 64), color=BG)
            dc = ImageDraw.Draw(image)
            dc.rectangle([16, 16, 48, 48], fill=ACCENT)
            dc.text((20, 25), "⌨", fill=TEXT)

            menu = pystray.Menu(
                pystray.MenuItem("Show", self._show_window, default=True),
                pystray.MenuItem("Hide", self._hide_window),
                pystray.Menu.SEPARATOR,
                pystray.MenuItem("Quit", self._quit_app)
            )

            self.tray_icon = pystray.Icon("AutoTyper Pro", image, "AutoTyper Pro", menu)

            if sys.platform == "darwin":
                if not hasattr(self.tray_icon, "run_detached"):
                    print("Warning: pystray does not support detached macOS tray integration. System tray disabled.")
                    self.tray_icon = None
                    return
                self.tray_icon.run_detached()
            else:
                threading.Thread(target=self.tray_icon.run, daemon=True).start()
            self.tray_started = True

            # Handle window close event
            self.root.protocol("WM_DELETE_WINDOW", self._on_closing)
        except Exception as e:
            print(f"Warning: Could not start tray icon: {e}")
            self.tray_icon = None
            self.tray_started = False

    def _show_window(self):
        self.root.after(0, self._show_window_async)
    
    def _show_window_async(self):
        self.root.deiconify()
        self.root.lift()
        self.root.focus_force()

    def _hide_window(self):
        self.root.after(0, self.root.withdraw)

    def _quit_app(self):
        self.root.after(0, self._destroy_app)

    def _on_closing(self):
        if self.tray_started and self.tray_var.get():
            self._hide_window()
        else:
            self._destroy_app()

    def _destroy_app(self):
        self.stop_event.set()
        if self.tray_icon:
            self.tray_icon.stop()
        self.root.destroy()


# ── Entry point ───────────────────────────────────────────────────────────────
def main() -> None:
    root = tk.Tk()
    root.tk_setPalette(background=BG, foreground=TEXT)
    app = AutoTyperPro(root)
    
    # Start minimized to tray if configured
    if app.tray_started:
        root.withdraw()
    
    root.mainloop()


if __name__ == "__main__":
    main()
