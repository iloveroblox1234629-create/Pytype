"""
typing_tab.py — Typing tab UI for AutoTyper Pro.
"""

import tkinter as tk
from tkinter import ttk, messagebox
import sys
import os

# Add parent directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from config import *
from utils.templates import render_template_with_cursor


class TypingTab:
    """Typing tab for AutoTyper Pro."""

    def __init__(self, parent, config_manager, typing_worker, live_wpm_var):
        self.parent = parent
        self.config_manager = config_manager
        self.typing_worker = typing_worker
        self.live_wpm_var = live_wpm_var
        self._save_defaults_after_id = None

        self.frame = tk.Frame(parent, bg=BG)
        self._build_ui()

    def _build_ui(self):
        """Build the typing tab UI."""
        # Text area
        text_card = self._card(self.frame)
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

        # Placeholder
        self._set_placeholder()
        self.text_area.bind("<FocusIn>", self._clear_placeholder)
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

        # Speed card
        speed_card = self._card(self.frame)
        speed_card.pack(fill="x", padx=20, pady=4)

        sc = tk.Frame(speed_card, bg=CARD)
        sc.pack(fill="x", padx=14, pady=10)

        # WPM row
        wpm_row = tk.Frame(sc, bg=CARD)
        wpm_row.pack(fill="x")
        tk.Label(wpm_row, text="Typing Speed",
                 font=("Segoe UI", 9), bg=CARD, fg=MUTED).pack(side="left")
        self.wpm_var = tk.IntVar(value=self.config_manager.get("wpm", DEFAULT_WPM))
        self.wpm_label = tk.Label(wpm_row, text="60 WPM  🚶 Normal",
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
        self._update_wpm_label(self.wpm_var.get())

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
        self.delay_var = tk.IntVar(value=self.config_manager.get("delay", DEFAULT_DELAY))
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

        self.variation_var = tk.BooleanVar(value=self.config_manager.get("variation", DEFAULT_VARIATION))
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

        # Live WPM readout
        self.live_wpm_label = tk.Label(
            var_row, textvariable=self.live_wpm_var,
            font=("Segoe UI", 9, "bold"),
            bg=CARD, fg=ACCENT,
        )
        self.live_wpm_label.pack(side="right")

        # Special keys handling
        special_row = tk.Frame(sc, bg=CARD)
        special_row.pack(fill="x", pady=(8, 0))

        self.special_keys_var = tk.BooleanVar(value=self.config_manager.get("special_keys", DEFAULT_SPECIAL_KEYS))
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

        # Buttons
        btn_row = tk.Frame(self.frame, bg=BG)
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

        self._btn(btn_row, "Preview", BLUE, self._preview_rendered,
                  width=8).pack(side="left", padx=5)

        self._btn(btn_row, "⎘  Copy back", CARD, self._copy_back,
                  fg=MUTED).pack(side="right")

        self._watch_typing_defaults()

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

    # ── Placeholder text ─────────────────────────────────────────────────────
    def _set_placeholder(self):
        """Set placeholder text."""
        self.text_area.insert("1.0", PLACEHOLDER)
        self.text_area.config(fg=MUTED)
        self._has_placeholder = True

    def _clear_placeholder(self, _event=None):
        """Clear placeholder text."""
        if getattr(self, "_has_placeholder", False):
            self.text_area.delete("1.0", "end")
            self.text_area.config(fg=TEXT)
            self._has_placeholder = False

    def _maybe_placeholder(self, _event=None):
        """Set placeholder if text is empty."""
        if not self.text_area.get("1.0", "end-1c").strip():
            self._set_placeholder()

    def _get_text(self):
        """Get the text from the text area."""
        if getattr(self, "_has_placeholder", False):
            return ""
        return self.text_area.get("1.0", "end-1c")

    def _update_char_count(self, _event=None):
        """Update character count and estimated time."""
        text = self._get_text()
        count = len(text)
        self.char_count_var.set(f"{count} {'character' if count == 1 else 'characters'}")

        # Calculate estimated time
        wpm = self.wpm_var.get()
        if wpm > 0:
            words = count / CHARS_PER_WORD
            minutes = words / wpm
            seconds = int(minutes * 60)
            mins = seconds // 60
            secs = seconds % 60
            self.eta_var.set(f"Est. time: {mins:02d}:{secs:02d}")
        else:
            self.eta_var.set("Est. time: --:--")

    # ── Slider callback ──────────────────────────────────────────────────────
    def _on_slider(self, val):
        """Handle slider change."""
        wpm = int(float(val))
        self.wpm_var.set(wpm)
        self._update_wpm_label(wpm)
        self._update_char_count()  # Update ETA when WPM changes

    def _update_wpm_label(self, wpm):
        """Update the speed label."""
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

    def _watch_typing_defaults(self):
        """Persist typing controls when the user changes them."""
        for variable in (
            self.wpm_var,
            self.delay_var,
            self.variation_var,
            self.special_keys_var,
        ):
            variable.trace_add("write", lambda *_args: self._queue_save_typing_defaults())

    def _queue_save_typing_defaults(self):
        """Debounce config writes while controls are changing."""
        if self._save_defaults_after_id is not None:
            self.frame.after_cancel(self._save_defaults_after_id)
        self._save_defaults_after_id = self.frame.after(300, self._save_typing_defaults)

    def _save_typing_defaults(self, _event=None):
        """Save current typing controls to config."""
        self._save_defaults_after_id = None
        self.config_manager.update({
            "wpm": self.wpm_var.get(),
            "delay": self.delay_var.get(),
            "variation": self.variation_var.get(),
            "special_keys": self.special_keys_var.get(),
        })
        self.config_manager.save()

    # ── Button actions ───────────────────────────────────────────────────────
    def _clear(self):
        """Clear the text area."""
        self.text_area.delete("1.0", "end")
        self._set_placeholder()
        self._update_char_count()

    def _copy_back(self):
        """Copy text to clipboard."""
        text = self._get_text()
        if text:
            self.frame.clipboard_clear()
            self.frame.clipboard_append(text)
        else:
            messagebox.showwarning("Nothing to copy", "No text to copy.")

    def _render_text(self):
        """Render template placeholders from the current text area."""
        return render_template_with_cursor(self._get_text(), clipboard_getter=self.frame.clipboard_get)

    def _preview_rendered(self):
        """Show rendered text without starting the typing worker."""
        rendered = self._render_text()
        if not rendered.text.strip():
            messagebox.showwarning("No text", "Please paste some text into the box first.")
            return

        preview = tk.Toplevel(self.frame)
        preview.title("Rendered Preview")
        preview.geometry("560x420")
        preview.configure(bg=BG)
        preview.transient(self.frame)

        tk.Label(preview, text="Rendered text",
                 font=("Segoe UI", 10, "bold"), bg=BG, fg=TEXT).pack(anchor="w", padx=20, pady=(14, 5))
        text_area = tk.Text(preview, font=("Consolas", 11),
                            bg=SURFACE, fg=TEXT,
                            insertbackground=ACCENT,
                            relief="flat", bd=0,
                            wrap="word",
                            padx=10, pady=8)
        text_area.pack(fill="both", expand=True, padx=20, pady=5)
        text_area.insert("1.0", rendered.text)
        text_area.config(state="disabled")

        self._btn(preview, "Close", CARD, preview.destroy,
                  fg=MUTED, width=8).pack(anchor="e", padx=20, pady=12)

    def _start(self):
        """Start typing."""
        self._save_typing_defaults()
        rendered = self._render_text()
        if not rendered.text.strip():
            messagebox.showwarning("No text", "Please paste some text into the box first.")
            return

        # Update button states
        self.start_btn.config(state="disabled")
        self.pause_btn.config(state="normal")
        self.stop_btn.config(state="normal")

        # Start typing worker
        self.typing_worker.start(
            text=rendered.text,
            wpm=self.wpm_var.get(),
            delay=self.delay_var.get(),
            variation=self.variation_var.get(),
            special_keys=self.special_keys_var.get(),
            burst_range=self.config_manager.get("burst_range", DEFAULT_BURST_RANGE),
            burst_length=self.config_manager.get("burst_length", DEFAULT_BURST_LENGTH),
            cursor_offset=rendered.cursor_offset,
        )

    def _pause(self):
        """Pause typing."""
        if self.typing_worker.is_typing and not self.typing_worker.is_paused:
            self.typing_worker.pause()
            self.pause_btn.config(text="▶  Resume")

    def _resume(self):
        """Resume typing."""
        if self.typing_worker.is_typing and self.typing_worker.is_paused:
            self.typing_worker.resume()
            self.pause_btn.config(text="⏸  Pause")

    def _stop(self):
        """Stop typing."""
        self.typing_worker.stop()

    def set_text(self, text):
        """Set text in the text area (for snippets)."""
        if getattr(self, "_has_placeholder", False):
            self._has_placeholder = False
            self.text_area.config(fg=TEXT)
        self.text_area.delete("1.0", "end")
        self.text_area.insert("1.0", text)
        self._update_char_count()
