"""
typer.py — Typing logic and worker thread for AutoTyper Pro.
"""

import threading
import time
import random
from pynput.keyboard import Controller, Key
from config import CHARS_PER_WORD


class TypingWorker:
    """Handles the typing logic in a background thread."""

    def __init__(self, status_callback=None, finish_callback=None):
        self.keyboard = Controller()
        self.stop_event = threading.Event()
        self.pause_event = threading.Event()
        self.is_typing = False
        self.is_paused = False
        self.status_callback = status_callback
        self.finish_callback = finish_callback

    def start(self, text, wpm, delay, variation, special_keys, burst_range, burst_length, cursor_offset=0):
        """Start typing the given text with the specified parameters."""
        if self.is_typing:
            return

        self.stop_event.clear()
        self.pause_event.clear()
        self.is_typing = True
        self.is_paused = False

        threading.Thread(
            target=self._type_worker,
            args=(text, wpm, delay, variation, special_keys, burst_range, burst_length, cursor_offset),
            daemon=True
        ).start()

    def pause(self):
        """Pause typing."""
        if not self.is_typing or self.is_paused:
            return
        self.pause_event.set()
        self.is_paused = True

    def resume(self):
        """Resume typing."""
        if not self.is_typing or not self.is_paused:
            return
        self.pause_event.clear()
        self.is_paused = False

    def stop(self):
        """Stop typing."""
        self.stop_event.set()
        self.pause_event.clear()  # Ensure not paused when stopping

    def _type_worker(self, text, wpm, delay, variation, special_keys, burst_range, burst_length, cursor_offset):
        """Worker thread that performs the typing."""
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
                "yellow"
            )
            time.sleep(1)

        if self.stop_event.is_set():
            self._finish("Stopped before typing began.")
            return

        base_wpm = wpm
        total = len(text)
        
        # Parse burst length (format: "min-max")
        try:
            burst_length_parts = burst_length.split('-')
            burst_min = int(burst_length_parts[0])
            burst_max = int(burst_length_parts[1]) if len(burst_length_parts) > 1 else burst_min
        except:
            burst_min, burst_max = 5, 25  # Default

        # Burst state — re-roll every burst_remaining characters
        current_wpm = base_wpm
        burst_remaining = 0

        self._set_status(f"Typing at {base_wpm} WPM…", "green")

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
            if variation:
                if burst_remaining <= 0:
                    # Pick a new random offset in [-burst_range, +burst_range] WPM
                    offset = random.randint(-burst_range, burst_range)
                    current_wpm = max(5, base_wpm + offset)
                    burst_remaining = random.randint(burst_min, burst_max)
                burst_remaining -= 1
            else:
                current_wpm = base_wpm

            char_delay = 60.0 / (current_wpm * CHARS_PER_WORD)

            # ── Type the character ─────────────────────────────────────────
            try:
                if special_keys:
                    # Type special keys literally as their text representation
                    if char == '\n':
                        self.keyboard.type('\n')
                    elif char == '\t':
                        self.keyboard.type('\t')
                    else:
                        self.keyboard.type(char)
                else:
                    self.keyboard.type(char)
            except Exception:
                try:
                    self.keyboard.press(char)
                    self.keyboard.release(char)
                except Exception:
                    pass  # skip unrepresentable chars silently

            # ── Update progress every 20 characters ───────────────────────
            if idx % 20 == 0 or idx == total - 1:
                pct = int(((idx + 1) / total) * 100)
                bar_len = 20
                filled = int(pct * bar_len / 100)
                bar = "█" * filled + "░" * (bar_len - filled)
                self._set_status(f"[{bar}] {pct}%  ({idx + 1}/{total} chars)", "green")

            # ── Live WPM readout ──────────────────────────────────────────
            if variation:
                sign = "+" if current_wpm > base_wpm else ("−" if current_wpm < base_wpm else " ")
                diff = abs(current_wpm - base_wpm)
                live = f"⟳ {current_wpm} WPM  ({sign}{diff})"
            else:
                live = ""
            # Note: The live WPM update would need to be handled by the GUI
            # We'll pass it via the status callback with a special prefix
            if live:
                self._set_status(f"LIVE_WPM:{live}", "accent")

            time.sleep(char_delay)

        for _ in range(max(0, cursor_offset)):
            try:
                self.keyboard.press(Key.left)
                self.keyboard.release(Key.left)
            except Exception:
                break

        self._finish(f"✓ Done! Typed {total} chars at ~{base_wpm} WPM.")

    def _set_status(self, msg, color="muted"):
        """Set status message via callback."""
        if self.status_callback:
            self.status_callback(msg, color)

    def _finish(self, msg):
        """Finish typing and reset state."""
        self.is_typing = False
        self.is_paused = False
        if self.finish_callback:
            self.finish_callback(msg)
