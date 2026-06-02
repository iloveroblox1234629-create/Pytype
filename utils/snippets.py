"""
snippets.py — Snippet management for AutoTyper Pro.
"""

import json
import os
from config import SNIPPETS_FILE


class SnippetManager:
    """Manages text snippets for AutoTyper Pro."""

    def __init__(self, snippets_file=None):
        self.snippets_file = snippets_file or SNIPPETS_FILE
        self.snippets = self._load()

    def _load(self):
        """Load snippets from file."""
        try:
            with open(self.snippets_file, 'r') as f:
                return json.load(f)
        except (FileNotFoundError, json.JSONDecodeError):
            return []

    def save(self):
        """Save snippets to file."""
        try:
            with open(self.snippets_file, 'w') as f:
                json.dump(self.snippets, f, indent=2)
            return True
        except Exception as e:
            print(f"Error saving snippets: {e}")
            return False

    def add(self, text):
        """Add a new snippet."""
        if not text or not text.strip():
            return False
        self.snippets.append(text)
        return self.save()

    def get(self, index):
        """Get a snippet by index."""
        if 0 <= index < len(self.snippets):
            return self.snippets[index]
        return None

    def update(self, index, text):
        """Update a snippet by index."""
        if 0 <= index < len(self.snippets):
            self.snippets[index] = text
            return self.save()
        return False

    def delete(self, index):
        """Delete a snippet by index."""
        if 0 <= index < len(self.snippets):
            del self.snippets[index]
            return self.save()
        return False

    def get_all(self):
        """Get all snippets."""
        return self.snippets

    def count(self):
        """Get number of snippets."""
        return len(self.snippets)

    def get_preview(self, index, max_length=50):
        """Get a preview of a snippet."""
        snippet = self.get(index)
        if snippet is None:
            return ""
        preview = snippet.split('\n')[0][:max_length]
        if len(snippet) > max_length or '\n' in snippet:
            preview += "..."
        return preview
