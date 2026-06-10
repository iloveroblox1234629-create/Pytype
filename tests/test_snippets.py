import json
import tempfile
import unittest
from datetime import datetime
from pathlib import Path
from unittest.mock import patch

from gui.snippets_tab import SnippetsTab
from utils.snippets import SnippetManager
from utils.templates import render_template, render_template_with_cursor


class SnippetManagerTest(unittest.TestCase):
    def test_loads_legacy_plain_text_snippets_as_records(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            snippets_file = Path(temp_dir) / "snippets.json"
            snippets_file.write_text(json.dumps(["Hello world"]), encoding="utf-8")

            manager = SnippetManager(str(snippets_file))

            self.assertEqual(manager.get(0), "Hello world")
            self.assertEqual(manager.get_record(0)["title"], "Hello world")
            self.assertEqual(manager.get_record(0)["trigger"], "")

    def test_adds_structured_snippet_metadata(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            snippets_file = Path(temp_dir) / "snippets.json"
            manager = SnippetManager(str(snippets_file))

            self.assertTrue(manager.add("Thanks for reaching out", title="Thanks", trigger=";thx", tags="support, email"))

            record = manager.get_record(0)
            self.assertEqual(record["text"], "Thanks for reaching out")
            self.assertEqual(record["title"], "Thanks")
            self.assertEqual(record["trigger"], ";thx")
            self.assertEqual(record["tags"], ["support", "email"])

    def test_rejects_duplicate_triggers(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            manager = SnippetManager(str(Path(temp_dir) / "snippets.json"))

            self.assertTrue(manager.add("First", trigger=";sig"))
            self.assertFalse(manager.add("Second", trigger=";sig"))

    def test_rejects_empty_text_on_update(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            manager = SnippetManager(str(Path(temp_dir) / "snippets.json"))
            manager.add("First", trigger=";one")

            self.assertFalse(manager.update(0, "  "))
            self.assertEqual(manager.get(0), "First")

    def test_searches_title_trigger_tags_and_text(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            manager = SnippetManager(str(Path(temp_dir) / "snippets.json"))
            manager.add("Kind regards", title="Signature", trigger=";sig", tags=["email"])
            manager.add("Bug reproduced", title="QA note", trigger=";qa", tags=["testing"])

            results = manager.search("email")

            self.assertEqual([index for index, _record in results], [0])

    def test_finds_exact_trigger(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            manager = SnippetManager(str(Path(temp_dir) / "snippets.json"))
            manager.add("Kind regards", title="Signature", trigger=";sig", tags=["email"])

            self.assertEqual(manager.find_by_trigger(";sig"), 0)
            self.assertIsNone(manager.find_by_trigger(";missing"))

    def test_import_and_export_round_trip_records(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            snippets_file = Path(temp_dir) / "snippets.json"
            export_file = Path(temp_dir) / "export.json"
            manager = SnippetManager(str(snippets_file))
            manager.add("Ship it", title="Approval", trigger=";ship", tags=["review"])

            self.assertTrue(manager.export_file(str(export_file)))


            imported = SnippetManager(str(Path(temp_dir) / "imported.json"))
            self.assertTrue(imported.import_file(str(export_file)))

            self.assertEqual(imported.get_record(0)["title"], "Approval")
            self.assertEqual(imported.get_record(0)["trigger"], ";ship")

    def test_imports_wrapped_snippet_list(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            import_file = Path(temp_dir) / "wrapped.json"
            import_file.write_text(
                json.dumps({"snippets": [{"text": "Wrapped", "title": "Wrapped title"}]}),
                encoding="utf-8",
            )
            manager = SnippetManager(str(Path(temp_dir) / "snippets.json"))

            self.assertTrue(manager.import_file(str(import_file)))

            self.assertEqual(manager.get_record(0)["title"], "Wrapped title")
            self.assertEqual(manager.get(0), "Wrapped")

    def test_import_clears_duplicate_triggers_within_file(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            import_file = Path(temp_dir) / "duplicates.json"
            import_file.write_text(
                json.dumps([
                    {"text": "First", "trigger": ";dup"},
                    {"text": "Second", "trigger": ";dup"},
                ]),
                encoding="utf-8",
            )
            manager = SnippetManager(str(Path(temp_dir) / "snippets.json"))

            self.assertTrue(manager.import_file(str(import_file), replace=True))

            self.assertEqual(manager.get_record(0)["trigger"], ";dup")
            self.assertEqual(manager.get_record(1)["trigger"], "")

    def test_import_skips_blank_records(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            import_file = Path(temp_dir) / "blank.json"
            import_file.write_text(
                json.dumps([{"text": ""}, "  ", {"title": "No text"}]),
                encoding="utf-8",
            )
            manager = SnippetManager(str(Path(temp_dir) / "snippets.json"))

            self.assertFalse(manager.import_file(str(import_file)))
            self.assertEqual(manager.count(), 0)

    def test_import_does_not_mutate_memory_when_save_fails(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            import_file = Path(temp_dir) / "import.json"
            import_file.write_text(json.dumps(["Imported"]), encoding="utf-8")
            manager = SnippetManager(str(Path(temp_dir) / "missing" / "snippets.json"))
            manager.snippets = [manager._build_record("Existing", trigger=";old")]

            with patch("builtins.print"):
                self.assertFalse(manager.import_file(str(import_file)))

            self.assertEqual(manager.count(), 1)
            self.assertEqual(manager.get(0), "Existing")


class TemplateRendererTest(unittest.TestCase):
    def test_renders_builtin_template_variables(self):
        now = datetime(2026, 6, 8, 14, 5, 6)

        result = render_template(
            "Today is {date} at {time}. Clipboard: {clipboard}. {cursor}",
            now=now,
            clipboard_getter=lambda: "copied text",
        )

        self.assertEqual(result, "Today is 2026-06-08 at 14:05. Clipboard: copied text. ")

    def test_does_not_read_clipboard_without_clipboard_placeholder(self):
        def fail_clipboard():
            raise AssertionError("clipboard should not be read")

        result = render_template("Today is {date}.", now=datetime(2026, 6, 8), clipboard_getter=fail_clipboard)

        self.assertEqual(result, "Today is 2026-06-08.")

    def test_calculates_cursor_offset_after_rendering(self):
        result = render_template_with_cursor(
            "Hello {cursor}{clipboard}",
            clipboard_getter=lambda: "world",
        )

        self.assertEqual(result.text, "Hello world")
        self.assertEqual(result.cursor_offset, 5)


class _FakeListbox:
    @staticmethod
    def curselection():
        return (0,)


class _FakeTypingTab:
    def __init__(self):
        self.text = None

    def set_text(self, text):
        self.text = text


class SnippetsTabTest(unittest.TestCase):
    def test_use_snippet_keeps_template_placeholders_unrendered(self):
        tab = SnippetsTab.__new__(SnippetsTab)
        tab.snippet_manager = SnippetManager.__new__(SnippetManager)
        tab.snippet_manager.snippets = [
            tab.snippet_manager._build_record("Clipboard: {clipboard}", trigger=";clip")
        ]
        tab.visible_indexes = [0]
        tab.snippets_listbox = _FakeListbox()
        tab.typing_tab = _FakeTypingTab()

        with patch("gui.snippets_tab.messagebox.showinfo"):
            tab._use_snippet()

        self.assertEqual(tab.typing_tab.text, "Clipboard: {clipboard}")


if __name__ == "__main__":
    unittest.main()
