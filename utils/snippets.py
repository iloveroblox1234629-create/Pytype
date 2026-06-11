"""
snippets.py — Snippet management for AutoTyper Pro.
"""

import json
import os
import tempfile
from datetime import datetime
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
                return self._normalize_collection(json.load(f))
        except (FileNotFoundError, json.JSONDecodeError):
            return []

    def _normalize_collection(self, data):
        """Normalize supported snippet file shapes to record lists."""
        if isinstance(data, dict):
            data = data.get("snippets", [])
        if not isinstance(data, list):
            return []
        records = []
        for snippet in data:
            record = self._normalize_record(snippet)
            if record.get("text", "").strip():
                records.append(record)
        return records

    def _normalize_record(self, snippet):
        """Normalize legacy strings and partial records to snippet records."""
        if isinstance(snippet, str):
            text = snippet
            return self._build_record(text=text, title=self._default_title(text))
        if isinstance(snippet, dict):
            text = str(snippet.get("text", ""))
            return self._build_record(
                text=text,
                title=snippet.get("title") or self._default_title(text),
                trigger=snippet.get("trigger", ""),
                tags=snippet.get("tags", []),
                created_at=snippet.get("created_at"),
            )
        return self._build_record(text="", title="Untitled snippet")

    def _build_record(self, text, title=None, trigger="", tags=None, created_at=None):
        """Build a snippet record with consistent fields."""
        return {
            "title": str(title or self._default_title(text)).strip() or "Untitled snippet",
            "text": str(text),
            "trigger": str(trigger or "").strip(),
            "tags": self._normalize_tags(tags),
            "created_at": created_at or datetime.now().isoformat(timespec="seconds"),
        }

    def _normalize_tags(self, tags):
        """Normalize comma-delimited or list tags."""
        if isinstance(tags, str):
            values = tags.split(',')
        elif isinstance(tags, (list, tuple)):
            values = tags
        else:
            values = []
        return [str(tag).strip() for tag in values if str(tag).strip()]

    def _default_title(self, text):
        """Generate a readable title from snippet text."""
        first_line = str(text).strip().split('\n')[0]
        return first_line[:40] or "Untitled snippet"

    def save(self):
        """Save snippets to file."""
        return self._save_records(self.snippets)

    def _save_records(self, records):
        """Atomically write snippet records to disk."""
        directory = os.path.dirname(os.path.abspath(self.snippets_file))
        temp_path = None
        try:
            with tempfile.NamedTemporaryFile('w', dir=directory, delete=False) as f:
                temp_path = f.name
                json.dump(records, f, indent=2)
                f.write('\n')
            os.replace(temp_path, self.snippets_file)
            return True
        except Exception as e:
            if temp_path:
                try:
                    os.unlink(temp_path)
                except OSError:
                    pass
            print(f"Error saving snippets: {e}")
            return False

    def add(self, text, title=None, trigger="", tags=None):
        """Add a new snippet."""
        if not text or not text.strip():
            return False
        if trigger and self.trigger_exists(trigger):
            return False
        updated = self.snippets + [self._build_record(text=text, title=title, trigger=trigger, tags=tags)]
        if not self._save_records(updated):
            return False
        self.snippets = updated
        return True

    def get(self, index):
        """Get a snippet by index."""
        if 0 <= index < len(self.snippets):
            return self.snippets[index]["text"]
        return None

    def get_record(self, index):
        """Get a snippet record by index."""
        if 0 <= index < len(self.snippets):
            return self.snippets[index]
        return None

    def update(self, index, text, title=None, trigger="", tags=None):
        """Update a snippet by index."""
        if 0 <= index < len(self.snippets):
            if not text or not text.strip():
                return False
            if trigger and self.trigger_exists(trigger, exclude_index=index):
                return False
            current = self.snippets[index]
            updated = list(self.snippets)
            updated[index] = self._build_record(
                text=text,
                title=title or current.get("title"),
                trigger=trigger,
                tags=tags,
                created_at=current.get("created_at"),
            )
            if not self._save_records(updated):
                return False
            self.snippets = updated
            return True
        return False

    def delete(self, index):
        """Delete a snippet by index."""
        if 0 <= index < len(self.snippets):
            updated = list(self.snippets)
            del updated[index]
            if not self._save_records(updated):
                return False
            self.snippets = updated
            return True
        return False

    def get_all(self):
        """Get all snippets."""
        return self.snippets

    def search(self, query):
        """Search snippets by title, trigger, tags, or text."""
        needle = query.strip().lower()
        if not needle:
            return list(enumerate(self.snippets))
        results = []
        for index, record in enumerate(self.snippets):
            haystack = " ".join([
                record.get("title", ""),
                record.get("trigger", ""),
                " ".join(record.get("tags", [])),
                record.get("text", ""),
            ]).lower()
            if needle in haystack:
                results.append((index, record))
        return results

    def trigger_exists(self, trigger, exclude_index=None):
        """Return True when a trigger is already used."""
        normalized = str(trigger or "").strip()
        if not normalized:
            return False
        for index, record in enumerate(self.snippets):
            if index == exclude_index:
                continue
            if record.get("trigger") == normalized:
                return True
        return False

    def find_by_trigger(self, trigger):
        """Return the first snippet index matching an exact trigger."""
        normalized = str(trigger or "").strip()
        if not normalized:
            return None
        for index, record in enumerate(self.snippets):
            if record.get("trigger") == normalized:
                return index
        return None

    def import_file(self, path, replace=False):
        """Import snippets from a JSON file."""
        try:
            with open(path, 'r') as f:
                records = self._normalize_collection(json.load(f))
        except (OSError, json.JSONDecodeError):
            return False
        if not records:
            return False

        existing_triggers = set() if replace else {
            record.get("trigger") for record in self.snippets if record.get("trigger")
        }
        imported = []
        for record in records:
            trigger = record.get("trigger")
            if trigger and trigger in existing_triggers:
                record = {**record, "trigger": ""}
            imported.append(record)
            if record.get("trigger"):
                existing_triggers.add(record["trigger"])

        updated = imported if replace else self.snippets + imported
        if not self._save_records(updated):
            return False
        self.snippets = updated
        return True

    def export_file(self, path):
        """Export snippets to a JSON file."""
        try:
            with open(path, 'w') as f:
                json.dump(self.snippets, f, indent=2)
            return True
        except OSError:
            return False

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
