# Pytype

Pytype is a local Tkinter desktop app for controlled automatic typing. It lets you paste text, choose a typing speed, add a start delay, pause or stop typing, and save snippets for reuse.

The current app is implemented as **AutoTyper Pro** in the codebase.

## Features

- Tkinter GUI with typing, snippets, and settings tabs
- Configurable WPM, start delay, and natural speed variation
- Pause, resume, and stop controls
- Optional global hotkeys with `keyboard`
- Optional system tray support with `pystray` and `pillow`
- Searchable snippets with titles, triggers, tags, and JSON import/export
- Snippet template placeholders: `{date}`, `{time}`, `{datetime}`, `{clipboard}`, `{cursor}`
- Rendered text preview and remembered typing defaults
- Local config and snippet storage in the user's home directory

## Requirements

- Python 3
- Tkinter, usually bundled with Python on macOS and Windows
- `pynput`
- Optional: `keyboard`, `pystray`, `pillow`

## Setup

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

## Run

```bash
python main.py
```

On macOS, typing into other apps may require granting Terminal or your Python launcher Accessibility permissions in System Settings.

## Project Layout

- `main.py` launches the app.
- `gui/` contains the Tkinter UI.
- `core/` contains typing and config logic.
- `utils/` contains snippets, hotkeys, and tray helpers.
- `auto_typer_improved.py` is an older monolithic version kept for reference.

## Local Data

Pytype stores runtime data outside the repository:

- `~/.autotyper_pro_config`
- `~/.autotyper_snippets`

## License

This project is licensed under the GNU General Public License v3.0. See `LICENSE`.
