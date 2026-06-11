"""
snippets_tab.py — Snippets tab UI for AutoTyper Pro.
"""

import tkinter as tk
from tkinter import ttk, messagebox, filedialog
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
        self.visible_indexes = []

        self.frame = tk.Frame(parent, bg=BG)
        self._build_ui()

    def _build_ui(self):
        """Build the snippets tab UI."""
        list_frame = tk.Frame(self.frame, bg=BG)
        list_frame.pack(fill="both", expand=True, padx=20, pady=10)

        header = tk.Frame(list_frame, bg=BG)
        header.pack(fill="x", pady=(0, 5))

        tk.Label(header, text="Your Snippets",
                 font=("Segoe UI", 10, "bold"), bg=BG, fg=TEXT).pack(side="left")

        search_frame = tk.Frame(header, bg=BG)
        search_frame.pack(side="right")
        tk.Label(search_frame, text="Search:", font=("Segoe UI", 9), bg=BG, fg=MUTED).pack(side="left", padx=(0, 6))
        self.search_var = tk.StringVar()
        self.search_var.trace_add("write", lambda *_args: self._refresh_snippets_list())
        tk.Entry(search_frame, textvariable=self.search_var, font=("Segoe UI", 9),
                 bg=SURFACE, fg=TEXT, insertbackground=ACCENT,
                 relief="flat", bd=0, width=24).pack(side="left")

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
        self._btn(snippets_btn_frame, "⬇  Import", CARD, self._import_snippets,
                  fg=MUTED, width=10).pack(side="right", padx=2)
        self._btn(snippets_btn_frame, "⬆  Export", CARD, self._export_snippets,
                  fg=MUTED, width=10).pack(side="right", padx=2)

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
        self.visible_indexes = []
        for index, record in self.snippet_manager.search(self.search_var.get()):
            self.visible_indexes.append(index)
            preview = self._format_snippet_row(index, record)
            self.snippets_listbox.insert(tk.END, preview)

    def _format_snippet_row(self, index, record):
        """Format a snippet row for display."""
        title = record.get("title", "Untitled snippet")
        trigger = record.get("trigger")
        tags = record.get("tags", [])
        detail = trigger or self.snippet_manager.get_preview(index)
        if tags:
            detail += f"  [{', '.join(tags)}]"
        return f"{index+1}. {title} — {detail}"

    def _selected_index(self):
        """Return the selected manager index from the filtered list."""
        selection = self.snippets_listbox.curselection()
        if selection:
            return self.visible_indexes[selection[0]]
        trigger_index = self.snippet_manager.find_by_trigger(self.search_var.get())
        if trigger_index is not None:
            return trigger_index
        return None

    def _new_snippet(self):
        """Create a new snippet from current text."""
        text = self.typing_tab._get_text()
        if not text.strip():
            messagebox.showwarning("No text", "Please enter some text to save as a snippet.")
            return

        self._open_snippet_dialog("New Snippet", text)

    def _edit_snippet(self):
        """Edit selected snippet."""
        index = self._selected_index()
        if index is None:
            messagebox.showwarning("No selection", "Please select a snippet to edit.")
            return

        current = self.snippet_manager.get_record(index)
        self._open_snippet_dialog("Edit Snippet", current.get("text", ""), index=index, record=current)

    def _open_snippet_dialog(self, title, text, index=None, record=None):
        """Open a snippet metadata editor."""
        record = record or {}

        dialog = tk.Toplevel(self.frame)
        dialog.title(title)
        dialog.geometry("560x520")
        dialog.configure(bg=BG)
        dialog.transient(self.frame)
        dialog.grab_set()

        fields = tk.Frame(dialog, bg=BG)
        fields.pack(fill="x", padx=20, pady=(14, 6))

        title_var = tk.StringVar(value=record.get("title", ""))
        trigger_var = tk.StringVar(value=record.get("trigger", ""))
        tags_var = tk.StringVar(value=", ".join(record.get("tags", [])))

        self._field(fields, "Title", title_var, 0)
        self._field(fields, "Trigger", trigger_var, 1)
        self._field(fields, "Tags", tags_var, 2)

        tk.Label(dialog, text="Snippet text  ({date}, {time}, {datetime}, {clipboard}, {cursor})",
                 font=("Segoe UI", 10, "bold"), bg=BG, fg=TEXT).pack(anchor="w", padx=20, pady=(8, 5))

        text_area = tk.Text(dialog, font=("Consolas", 11),
                           bg=SURFACE, fg=TEXT,
                           insertbackground=ACCENT,
                           relief="flat", bd=0,
                           wrap="word",
                           padx=10, pady=8)
        text_area.pack(fill="both", expand=True, padx=20, pady=5)
        text_area.insert("1.0", text)

        btn_frame = tk.Frame(dialog, bg=BG)
        btn_frame.pack(fill="x", pady=10)

        def save_edit():
            new_text = text_area.get("1.0", "end-1c")
            if index is None:
                saved = self.snippet_manager.add(new_text, title=title_var.get(),
                                                 trigger=trigger_var.get(), tags=tags_var.get())
            else:
                saved = self.snippet_manager.update(index, new_text, title=title_var.get(),
                                                    trigger=trigger_var.get(), tags=tags_var.get())
            if saved:
                self._refresh_snippets_list()
                dialog.destroy()
                messagebox.showinfo("Success", "Snippet saved!")
            else:
                messagebox.showerror("Error", "Failed to save snippet. Check text and duplicate triggers.")

        self._btn(btn_frame, "💾  Save", GREEN, save_edit, width=10).pack(side="left", padx=5)
        self._btn(btn_frame, "✕  Cancel", RED, dialog.destroy, width=10).pack(side="left", padx=5)

    def _field(self, parent, label, variable, row):
        """Create a labeled dialog field."""
        tk.Label(parent, text=label, font=("Segoe UI", 9), bg=BG, fg=MUTED).grid(row=row, column=0, sticky="w", pady=4)
        tk.Entry(parent, textvariable=variable, font=("Segoe UI", 10), bg=SURFACE, fg=TEXT,
                 insertbackground=ACCENT, relief="flat", bd=0).grid(row=row, column=1, sticky="ew", padx=(10, 0), pady=4)
        parent.columnconfigure(1, weight=1)

    def _delete_snippet(self):
        """Delete selected snippet."""
        selection = self.snippets_listbox.curselection()
        if not selection:
            messagebox.showwarning("No selection", "Please select a snippet to delete.")
            return

        if messagebox.askyesno("Confirm Delete", "Are you sure you want to delete this snippet?"):
            index = self._selected_index()
            if self.snippet_manager.delete(index):
                self._refresh_snippets_list()
                messagebox.showinfo("Success", "Snippet deleted!")
            else:
                messagebox.showerror("Error", "Failed to delete snippet.")

    def _use_snippet(self):
        """Load selected snippet into typing tab."""
        index = self._selected_index()
        if index is None:
            messagebox.showwarning("No selection", "Please select a snippet to use.")
            return

        snippet_text = self.snippet_manager.get(index)
        self.typing_tab.set_text(snippet_text)
        messagebox.showinfo("Success", "Snippet loaded into text area!")

    def _import_snippets(self):
        """Import snippets from JSON."""
        path = filedialog.askopenfilename(
            title="Import Snippets",
            filetypes=[("JSON files", "*.json"), ("All files", "*.*")],
        )
        if not path:
            return
        if self.snippet_manager.import_file(path):
            self._refresh_snippets_list()
            messagebox.showinfo("Success", "Snippets imported!")
        else:
            messagebox.showerror("Error", "Failed to import snippets.")

    def _export_snippets(self):
        """Export snippets to JSON."""
        path = filedialog.asksaveasfilename(
            title="Export Snippets",
            defaultextension=".json",
            filetypes=[("JSON files", "*.json"), ("All files", "*.*")],
        )
        if not path:
            return
        if self.snippet_manager.export_file(path):
            messagebox.showinfo("Success", "Snippets exported!")
        else:
            messagebox.showerror("Error", "Failed to export snippets.")
