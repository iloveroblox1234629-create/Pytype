"""
snippets_tab.py — Snippets tab UI for AutoTyper Pro.
"""

import tkinter as tk
from tkinter import ttk, messagebox
import sys
import os

# Add parent directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from config import *


class SnippetsTab:
    """Snippets tab for AutoTyper Pro."""

    def __init__(self, parent, snippet_manager, typing_tab):
        self.parent = parent
        self.snippet_manager = snippet_manager
        self.typing_tab = typing_tab

        self.frame = tk.Frame(parent, bg=BG)
        self._build_ui()

    def _build_ui(self):
        """Build the snippets tab UI."""
        list_frame = tk.Frame(self.frame, bg=BG)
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

    def _refresh_snippets_list(self):
        """Refresh the snippets listbox."""
        self.snippets_listbox.delete(0, tk.END)
        for i in range(self.snippet_manager.count()):
            preview = self.snippet_manager.get_preview(i)
            self.snippets_listbox.insert(tk.END, f"{i+1}. {preview}")

    def _new_snippet(self):
        """Create a new snippet from current text."""
        text = self.typing_tab._get_text()
        if not text.strip():
            messagebox.showwarning("No text", "Please enter some text to save as a snippet.")
            return

        if self.snippet_manager.add(text):
            self._refresh_snippets_list()
            messagebox.showinfo("Success", "Snippet saved!")
        else:
            messagebox.showerror("Error", "Failed to save snippet.")

    def _edit_snippet(self):
        """Edit selected snippet."""
        selection = self.snippets_listbox.curselection()
        if not selection:
            messagebox.showwarning("No selection", "Please select a snippet to edit.")
            return

        index = selection[0]
        current_text = self.snippet_manager.get(index)

        # Create edit dialog
        dialog = tk.Toplevel(self.frame)
        dialog.title("Edit Snippet")
        dialog.geometry("500x400")
        dialog.configure(bg=BG)
        dialog.transient(self.frame)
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
            if self.snippet_manager.update(index, new_text):
                self._refresh_snippets_list()
                dialog.destroy()
                messagebox.showinfo("Success", "Snippet updated!")
            else:
                messagebox.showerror("Error", "Failed to update snippet.")

        self._btn(btn_frame, "💾  Save", GREEN, save_edit, width=10).pack(side="left", padx=5)
        self._btn(btn_frame, "✕  Cancel", RED, dialog.destroy, width=10).pack(side="left", padx=5)

    def _delete_snippet(self):
        """Delete selected snippet."""
        selection = self.snippets_listbox.curselection()
        if not selection:
            messagebox.showwarning("No selection", "Please select a snippet to delete.")
            return

        if messagebox.askyesno("Confirm Delete", "Are you sure you want to delete this snippet?"):
            index = selection[0]
            if self.snippet_manager.delete(index):
                self._refresh_snippets_list()
                messagebox.showinfo("Success", "Snippet deleted!")
            else:
                messagebox.showerror("Error", "Failed to delete snippet.")

    def _use_snippet(self):
        """Load selected snippet into typing tab."""
        selection = self.snippets_listbox.curselection()
        if not selection:
            messagebox.showwarning("No selection", "Please select a snippet to use.")
            return

        index = selection[0]
        snippet_text = self.snippet_manager.get(index)
        self.typing_tab.set_text(snippet_text)
        messagebox.showinfo("Success", "Snippet loaded into text area!")
