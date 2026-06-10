"""
templates.py - Template variable rendering for AutoTyper Pro snippets.
"""

from datetime import datetime
from typing import NamedTuple


class RenderedTemplate(NamedTuple):
    """Rendered snippet text plus cursor movement metadata."""
    text: str
    cursor_offset: int


def render_template(text, now=None, clipboard_getter=None):
    """Render supported template variables in text."""
    return render_template_with_cursor(text, now=now, clipboard_getter=clipboard_getter).text


def render_template_with_cursor(text, now=None, clipboard_getter=None):
    """Render supported template variables and calculate cursor offset."""
    current_time = now or datetime.now()
    cursor_marker = "\0AUTOTYPER_CURSOR\0"
    rendered = str(text).replace("{cursor}", cursor_marker, 1)
    values = {
        "{date}": current_time.strftime("%Y-%m-%d"),
        "{time}": current_time.strftime("%H:%M"),
        "{datetime}": current_time.strftime("%Y-%m-%d %H:%M"),
    }
    if "{clipboard}" in rendered:
        values["{clipboard}"] = _get_clipboard_text(clipboard_getter)
    for placeholder, value in values.items():
        rendered = rendered.replace(placeholder, value)

    if cursor_marker not in rendered:
        return RenderedTemplate(rendered, 0)

    before, after = rendered.split(cursor_marker, 1)
    after = after.replace("{cursor}", "")
    return RenderedTemplate(before + after, len(after))


def _get_clipboard_text(clipboard_getter):
    """Return clipboard text or an empty string when unavailable."""
    if clipboard_getter is None:
        return ""
    try:
        return str(clipboard_getter())
    except Exception:
        return ""
